"""Audit terstruktur ConvergenceWarning & n_iter_ MLP pada Development Set (nol akses Test Set, tanpa menyembunyikan warning)."""
from __future__ import annotations

import json
import sys
import warnings
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import average_precision_score, brier_score_loss
from sklearn.model_selection import ParameterGrid, StratifiedKFold
from sklearn.neural_network import MLPClassifier

REPRO_ROOT = Path(__file__).resolve().parents[1]
if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import (
    CV_N_SPLITS,
    FINAL_EXP_DIR,
    HARMONIZED_EXP_DIR,
    INNER_N_SPLITS,
    RAW_DATA_PATH,
    SEED,
)
from src.data_loader import create_locked_split, load_raw_dataset
from src.models import build_pipeline, get_base_candidates


def _extract_mlp_stats(fitted_pipe: Any) -> tuple[bool, int, int]:
    clf = fitted_pipe.named_steps["classifier"] if hasattr(fitted_pipe, "named_steps") else fitted_pipe
    n_iter = int(getattr(clf, "n_iter_", -1))
    max_iter = int(getattr(clf, "max_iter", -1))
    converged = bool(n_iter < max_iter and n_iter >= 0)
    return converged, n_iter, max_iter


def main() -> None:
    np.random.seed(SEED)
    HARMONIZED_EXP_DIR.mkdir(parents=True, exist_ok=True)

    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    locked = create_locked_split(df, seed=SEED)
    X_dev, y_dev = locked["X_dev"], locked["y_dev"]

    cv_outer = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)
    outer_splits = list(cv_outer.split(X_dev, y_dev))
    inner_cv = StratifiedKFold(n_splits=INNER_N_SPLITS, shuffle=True, random_state=SEED)

    rows: list[dict[str, Any]] = []

    # 1. Protokol utama: MLPClassifier ((32,) ReLU, early_stopping=True) persis dari src.models.get_base_candidates
    mlp_es_base = get_base_candidates(seed=SEED)["MLPClassifier ((32,) ReLU, ES)"]
    es_vals: list[float] = []
    for fold_idx, (tr_idx, va_idx) in enumerate(outer_splits, start=1):
        est = clone(mlp_es_base)
        X_tr, y_tr = X_dev.iloc[tr_idx], y_dev[tr_idx]
        X_va, y_va = X_dev.iloc[va_idx], y_dev[va_idx]
        with warnings.catch_warnings(record=True) as caught:
            warnings.simplefilter("always", ConvergenceWarning)
            est.fit(X_tr, y_tr)
        conv_w = [w for w in caught if issubclass(w.category, ConvergenceWarning)]
        all_types = sorted({w.category.__name__ for w in caught})
        converged, n_iter, max_iter = _extract_mlp_stats(est)
        tr_ap = float(average_precision_score(y_tr, est.predict_proba(X_tr)[:, 1]))
        va_ap = float(average_precision_score(y_va, est.predict_proba(X_va)[:, 1]))
        va_brier = float(brier_score_loss(y_va, est.predict_proba(X_va)[:, 1]))
        es_vals.append(va_ap)
        rows.append({
            "eval_level": "outer_fold",
            "model": "MLPClassifier ((32,) ReLU, ES)",
            "fold": fold_idx,
            "candidate_params": json.dumps({"hidden_layer_sizes": [32], "alpha": 0.0001, "early_stopping": True, "n_iter_no_change": 15, "max_iter": 500}),
            "warning_count": len(conv_w),
            "warning_types": "; ".join(all_types) if all_types else "None",
            "sample_message": str(conv_w[0].message) if conv_w else "",
            "best_estimator_converged": converged,
            "best_estimator_n_iter": n_iter,
            "best_estimator_max_iter": max_iter,
            "train_ap": tr_ap,
            "val_ap": va_ap,
            "val_brier": va_brier,
        })

    # 2. Protokol penyetaraan: Harmonized 5x3 Nested-CV MLPClassifier (no-ES, max_iter=300) dengan ParameterGrid + refit n_jobs=1 agar seluruh warning inner & refit tertangkap tanpa fit ganda
    mlp_noes_pipe = build_pipeline(
        MLPClassifier(
            activation="relu",
            solver="adam",
            batch_size=200,
            learning_rate_init=0.001,
            max_iter=300,
            shuffle=True,
            early_stopping=False,
            tol=1e-4,
            random_state=SEED,
        )
    )
    param_grid = {"classifier__hidden_layer_sizes": [(32,), (64,)], "classifier__alpha": [0.0001, 0.001, 0.01, 0.1]}
    noes_vals: list[float] = []

    for fold_idx, (tr_idx, va_idx) in enumerate(outer_splits, start=1):
        X_tr, y_tr = X_dev.iloc[tr_idx], y_dev[tr_idx]
        X_va, y_va = X_dev.iloc[va_idx], y_dev[va_idx]

        inner_splits = list(inner_cv.split(X_tr, y_tr))
        best_cand: dict[str, Any] | None = None
        best_inner_score = -1.0
        fold_all_warnings: list[warnings.WarningMessage] = []

        for cand in ParameterGrid(param_grid):
            cand_w: list[warnings.WarningMessage] = []
            cand_iters: list[int] = []
            cand_val_aps: list[float] = []
            cand_train_aps: list[float] = []
            cand_briers: list[float] = []
            for in_tr, in_va in inner_splits:
                c_est = clone(mlp_noes_pipe).set_params(**cand)
                X_itr, y_itr = X_tr.iloc[in_tr], y_tr[in_tr]
                X_iva, y_iva = X_tr.iloc[in_va], y_tr[in_va]
                with warnings.catch_warnings(record=True) as caught_in:
                    warnings.simplefilter("always", ConvergenceWarning)
                    c_est.fit(X_itr, y_itr)
                conv_in = [w for w in caught_in if issubclass(w.category, ConvergenceWarning)]
                cand_w.extend(conv_in)
                fold_all_warnings.extend(conv_in)
                _, c_iter, _ = _extract_mlp_stats(c_est)
                cand_iters.append(c_iter)
                cand_train_aps.append(float(average_precision_score(y_itr, c_est.predict_proba(X_itr)[:, 1])))
                prob_iva = c_est.predict_proba(X_iva)[:, 1]
                cand_val_aps.append(float(average_precision_score(y_iva, prob_iva)))
                cand_briers.append(float(brier_score_loss(y_iva, prob_iva)))
            mean_in_ap = float(np.mean(cand_val_aps))
            if mean_in_ap > best_inner_score:
                best_inner_score = mean_in_ap
                best_cand = cand
            all_converged = all(it < 300 for it in cand_iters)
            rows.append({
                "eval_level": "inner_candidate_3fold",
                "model": "MLPClassifier (Harmonized Nested-CV, no-ES)",
                "fold": fold_idx,
                "candidate_params": json.dumps({k.replace("classifier__", ""): list(v) if isinstance(v, tuple) else v for k, v in cand.items()}),
                "warning_count": len(cand_w),
                "warning_types": "ConvergenceWarning" if cand_w else "None",
                "sample_message": str(cand_w[0].message) if cand_w else "",
                "best_estimator_converged": all_converged,
                "best_estimator_n_iter": int(max(cand_iters)),
                "best_estimator_max_iter": 300,
                "train_ap": float(np.mean(cand_train_aps)),
                "val_ap": mean_in_ap,
                "val_brier": float(np.mean(cand_briers)),
            })

        assert best_cand is not None
        best_est = clone(mlp_noes_pipe).set_params(**best_cand)
        with warnings.catch_warnings(record=True) as caught_refit:
            warnings.simplefilter("always", ConvergenceWarning)
            best_est.fit(X_tr, y_tr)
        refit_conv = [w for w in caught_refit if issubclass(w.category, ConvergenceWarning)]
        fold_all_warnings.extend(refit_conv)
        gs_types = sorted({w.category.__name__ for w in fold_all_warnings})
        converged, n_iter, max_iter = _extract_mlp_stats(best_est)
        tr_ap = float(average_precision_score(y_tr, best_est.predict_proba(X_tr)[:, 1]))
        prob_va = best_est.predict_proba(X_va)[:, 1]
        va_ap = float(average_precision_score(y_va, prob_va))
        va_brier = float(brier_score_loss(y_va, prob_va))
        noes_vals.append(va_ap)
        rows.append({
            "eval_level": "outer_fold",
            "model": "MLPClassifier (Harmonized Nested-CV, no-ES)",
            "fold": fold_idx,
            "candidate_params": json.dumps({k.replace("classifier__", ""): list(v) if isinstance(v, tuple) else v for k, v in best_cand.items()}),
            "warning_count": len(fold_all_warnings),
            "warning_types": "; ".join(gs_types) if gs_types else "None",
            "sample_message": str(fold_all_warnings[0].message) if fold_all_warnings else "",
            "best_estimator_converged": converged,
            "best_estimator_n_iter": n_iter,
            "best_estimator_max_iter": max_iter,
            "train_ap": tr_ap,
            "val_ap": va_ap,
            "val_brier": va_brier,
        })
        print(f"Fold {fold_idx}/5 done: ES val_ap={es_vals[-1]:.4f}, no-ES val_ap={va_ap:.4f} (warnings={len(fold_all_warnings)}, refit_n_iter={n_iter})", flush=True)

    df_audit = pd.DataFrame(rows)
    out_csv = HARMONIZED_EXP_DIR / "mlp_convergence_audit.csv"
    df_audit.to_csv(out_csv, index=False)

    # Verifikasi silang terhadap ringkasan CV utama & Harmonized CV
    cv_sum = pd.read_csv(FINAL_EXP_DIR / "cv_10_models_summary.csv")
    harm_sum = pd.read_csv(HARMONIZED_EXP_DIR / "harmonized_cv_summary.csv")
    ref_es = float(cv_sum.loc[cv_sum["model"] == "MLPClassifier ((32,) ReLU, ES)", "mean_cv_ap"].iloc[0])
    ref_noes = float(harm_sum.loc[harm_sum["model"] == "MLPClassifier (Harmonized Nested-CV, no-ES)", "mean_cv_ap"].iloc[0])

    mean_es = float(np.mean(es_vals))
    mean_noes = float(np.mean(noes_vals))
    diff_es = abs(mean_es - ref_es)
    diff_noes = abs(mean_noes - ref_noes)
    assert diff_es < 1e-6, f"MLP ES drift: {diff_es}"
    assert diff_noes < 1e-6, f"MLP no-ES drift: {diff_noes}"

    outer_df = df_audit[df_audit["eval_level"] == "outer_fold"]
    inner_df = df_audit[df_audit["eval_level"] == "inner_candidate_3fold"]
    summary = {
        "dev_only": True,
        "x_test_accessed": False,
        "mlp_es_mean_cv_ap": mean_es,
        "mlp_es_ref_diff": diff_es,
        "mlp_es_total_convergence_warnings": int(outer_df.loc[outer_df["model"] == "MLPClassifier ((32,) ReLU, ES)", "warning_count"].sum()),
        "mlp_es_n_iters_per_fold": outer_df.loc[outer_df["model"] == "MLPClassifier ((32,) ReLU, ES)", "best_estimator_n_iter"].tolist(),
        "mlp_noes_mean_cv_ap": mean_noes,
        "mlp_noes_ref_diff": diff_noes,
        "mlp_noes_total_gridsearch_convergence_warnings": int(outer_df.loc[outer_df["model"] == "MLPClassifier (Harmonized Nested-CV, no-ES)", "warning_count"].sum()),
        "mlp_noes_inner_candidate_rows": int(len(inner_df)),
        "mlp_noes_inner_candidate_warnings_total": int(inner_df["warning_count"].sum()),
        "mlp_noes_best_estimator_converged_per_fold": outer_df.loc[outer_df["model"] == "MLPClassifier (Harmonized Nested-CV, no-ES)", "best_estimator_converged"].tolist(),
        "mlp_noes_best_estimator_n_iter_per_fold": outer_df.loc[outer_df["model"] == "MLPClassifier (Harmonized Nested-CV, no-ES)", "best_estimator_n_iter"].tolist(),
    }
    (HARMONIZED_EXP_DIR / "mlp_convergence_audit.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("MLP CONVERGENCE AUDIT SUMMARY:")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
