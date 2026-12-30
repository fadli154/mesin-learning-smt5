"""Audit terstruktur status penghentian pelatihan & ConvergenceWarning MLP pada Development Set (nol akses Test Set, tanpa penindasan warning)."""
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


def _extract_mlp_termination(fitted_pipe: Any, conv_warning_present: bool) -> dict[str, Any]:
    """Mengklasifikasikan penghentian MLP secara eksplisit tanpa menyamakan early stopping dengan konvergensi optimizer."""
    clf = fitted_pipe.named_steps["classifier"] if hasattr(fitted_pipe, "named_steps") else fitted_pipe
    n_iter = int(getattr(clf, "n_iter_", -1))
    max_iter = int(getattr(clf, "max_iter", -1))
    early_stopping_enabled = bool(getattr(clf, "early_stopping", False))
    max_iter_reached = bool(max_iter > 0 and n_iter >= max_iter)
    stopped_before_max_iter = bool(0 <= n_iter < max_iter)
    early_stopping_triggered = bool(early_stopping_enabled and stopped_before_max_iter)

    if early_stopping_enabled and stopped_before_max_iter and not conv_warning_present:
        termination_status = "EARLY_STOPPING_TRIGGERED"
    elif (not early_stopping_enabled) and max_iter_reached and conv_warning_present:
        termination_status = "MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING"
    elif (not early_stopping_enabled) and stopped_before_max_iter and not conv_warning_present:
        termination_status = "STOPPED_BEFORE_MAX_ITER_WITHOUT_WARNING"
    elif conv_warning_present:
        termination_status = "CONVERGENCE_WARNING_PRESENT"
    else:
        termination_status = "MAX_ITER_REACHED_WITHOUT_WARNING"

    return {
        "early_stopping_enabled": early_stopping_enabled,
        "early_stopping_triggered": early_stopping_triggered,
        "n_iter": n_iter,
        "max_iter": max_iter,
        "max_iter_reached": max_iter_reached,
        "stopped_before_max_iter": stopped_before_max_iter,
        "convergence_warning_present": bool(conv_warning_present),
        "termination_status": termination_status,
    }


def _reemit_other_warnings(caught: list[warnings.WarningMessage]) -> list[str]:
    """Menyimpan daftar tipe warning sekaligus meneruskan warning non-ConvergenceWarning (mis. RuntimeWarning)."""
    types = sorted({w.category.__name__ for w in caught})
    for w in caught:
        if not issubclass(w.category, ConvergenceWarning):
            warnings.warn(w.message, w.category)
    return types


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
            warnings.simplefilter("always", RuntimeWarning)
            est.fit(X_tr, y_tr)
        all_types = _reemit_other_warnings(caught)
        conv_w = [w for w in caught if issubclass(w.category, ConvergenceWarning)]
        term = _extract_mlp_termination(est, conv_warning_present=bool(conv_w))
        tr_ap = float(average_precision_score(y_tr, est.predict_proba(X_tr)[:, 1]))
        va_ap = float(average_precision_score(y_va, est.predict_proba(X_va)[:, 1]))
        va_brier = float(brier_score_loss(y_va, est.predict_proba(X_va)[:, 1]))
        es_vals.append(va_ap)
        rows.append({
            "eval_level": "outer_fold",
            "model": "MLPClassifier ((32,) ReLU, ES)",
            "fold": fold_idx,
            "candidate_params": json.dumps({"hidden_layer_sizes": [32], "alpha": 0.0001, "early_stopping": True, "n_iter_no_change": 15, "max_iter": 500}),
            "inner_warning_count": 0,
            "outer_refit_warning_count": len(conv_w),
            "total_warning_count": len(conv_w),
            "warning_types": "; ".join(all_types) if all_types else "None",
            "sample_message": str(conv_w[0].message) if conv_w else "",
            **term,
            "train_ap": tr_ap,
            "val_ap": va_ap,
            "val_brier": va_brier,
        })

    # 2. Protokol penyetaraan: Harmonized 5x3 Nested-CV MLPClassifier (no-ES, max_iter=300) dengan ParameterGrid + refit n_jobs=1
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
        fold_inner_warnings: list[warnings.WarningMessage] = []
        fold_all_types: set[str] = set()

        for cand in ParameterGrid(param_grid):
            cand_w: list[warnings.WarningMessage] = []
            cand_iters: list[int] = []
            cand_val_aps: list[float] = []
            cand_train_aps: list[float] = []
            cand_briers: list[float] = []
            cand_types: set[str] = set()
            for in_tr, in_va in inner_splits:
                c_est = clone(mlp_noes_pipe).set_params(**cand)
                X_itr, y_itr = X_tr.iloc[in_tr], y_tr[in_tr]
                X_iva, y_iva = X_tr.iloc[in_va], y_tr[in_va]
                with warnings.catch_warnings(record=True) as caught_in:
                    warnings.simplefilter("always", ConvergenceWarning)
                    warnings.simplefilter("always", RuntimeWarning)
                    c_est.fit(X_itr, y_itr)
                t_in = _reemit_other_warnings(caught_in)
                cand_types.update(t_in)
                fold_all_types.update(t_in)
                conv_in = [w for w in caught_in if issubclass(w.category, ConvergenceWarning)]
                cand_w.extend(conv_in)
                fold_inner_warnings.extend(conv_in)
                c_term = _extract_mlp_termination(c_est, conv_warning_present=bool(conv_in))
                cand_iters.append(int(c_term["n_iter"]))
                cand_train_aps.append(float(average_precision_score(y_itr, c_est.predict_proba(X_itr)[:, 1])))
                prob_iva = c_est.predict_proba(X_iva)[:, 1]
                cand_val_aps.append(float(average_precision_score(y_iva, prob_iva)))
                cand_briers.append(float(brier_score_loss(y_iva, prob_iva)))
            mean_in_ap = float(np.mean(cand_val_aps))
            if mean_in_ap > best_inner_score:
                best_inner_score = mean_in_ap
                best_cand = cand
            cand_max_iter_reached = all(it >= 300 for it in cand_iters)
            cand_stopped_before = all(0 <= it < 300 for it in cand_iters)
            if cand_max_iter_reached and bool(cand_w):
                cand_status = "MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING"
            elif bool(cand_w):
                cand_status = "CONVERGENCE_WARNING_PRESENT"
            elif cand_stopped_before:
                cand_status = "STOPPED_BEFORE_MAX_ITER_WITHOUT_WARNING"
            else:
                cand_status = "MAX_ITER_REACHED_WITHOUT_WARNING"
            rows.append({
                "eval_level": "inner_candidate_3fold",
                "model": "MLPClassifier (Harmonized Nested-CV, no-ES)",
                "fold": fold_idx,
                "candidate_params": json.dumps({k.replace("classifier__", ""): list(v) if isinstance(v, tuple) else v for k, v in cand.items()}),
                "inner_warning_count": len(cand_w),
                "outer_refit_warning_count": 0,
                "total_warning_count": len(cand_w),
                "warning_types": "; ".join(sorted(cand_types)) if cand_types else "None",
                "sample_message": str(cand_w[0].message) if cand_w else "",
                "early_stopping_enabled": False,
                "early_stopping_triggered": False,
                "n_iter": int(max(cand_iters)),
                "max_iter": 300,
                "max_iter_reached": cand_max_iter_reached,
                "stopped_before_max_iter": cand_stopped_before,
                "convergence_warning_present": bool(cand_w),
                "termination_status": cand_status,
                "train_ap": float(np.mean(cand_train_aps)),
                "val_ap": mean_in_ap,
                "val_brier": float(np.mean(cand_briers)),
            })

        assert best_cand is not None
        best_est = clone(mlp_noes_pipe).set_params(**best_cand)
        with warnings.catch_warnings(record=True) as caught_refit:
            warnings.simplefilter("always", ConvergenceWarning)
            warnings.simplefilter("always", RuntimeWarning)
            best_est.fit(X_tr, y_tr)
        t_refit = _reemit_other_warnings(caught_refit)
        fold_all_types.update(t_refit)
        refit_conv = [w for w in caught_refit if issubclass(w.category, ConvergenceWarning)]
        term = _extract_mlp_termination(best_est, conv_warning_present=bool(refit_conv))
        tr_ap = float(average_precision_score(y_tr, best_est.predict_proba(X_tr)[:, 1]))
        prob_va = best_est.predict_proba(X_va)[:, 1]
        va_ap = float(average_precision_score(y_va, prob_va))
        va_brier = float(brier_score_loss(y_va, prob_va))
        noes_vals.append(va_ap)
        sample_w = refit_conv or fold_inner_warnings
        rows.append({
            "eval_level": "outer_fold",
            "model": "MLPClassifier (Harmonized Nested-CV, no-ES)",
            "fold": fold_idx,
            "candidate_params": json.dumps({k.replace("classifier__", ""): list(v) if isinstance(v, tuple) else v for k, v in best_cand.items()}),
            "inner_warning_count": len(fold_inner_warnings),
            "outer_refit_warning_count": len(refit_conv),
            "total_warning_count": len(fold_inner_warnings) + len(refit_conv),
            "warning_types": "; ".join(sorted(fold_all_types)) if fold_all_types else "None",
            "sample_message": str(sample_w[0].message) if sample_w else "",
            **term,
            "train_ap": tr_ap,
            "val_ap": va_ap,
            "val_brier": va_brier,
        })
        print(
            f"Fold {fold_idx}/5: ES={es_vals[-1]:.4f} [{rows[-10]['termination_status'] if False else 'ES'}], "
            f"no-ES={va_ap:.4f} [inner_w={len(fold_inner_warnings)}, refit_w={len(refit_conv)}, status={term['termination_status']}]",
            flush=True,
        )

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

    outer_es = df_audit[(df_audit["eval_level"] == "outer_fold") & (df_audit["model"] == "MLPClassifier ((32,) ReLU, ES)")]
    outer_noes = df_audit[(df_audit["eval_level"] == "outer_fold") & (df_audit["model"] == "MLPClassifier (Harmonized Nested-CV, no-ES)")]
    inner_noes = df_audit[(df_audit["eval_level"] == "inner_candidate_3fold") & (df_audit["model"] == "MLPClassifier (Harmonized Nested-CV, no-ES)")]

    summary = {
        "dev_only": True,
        "x_test_accessed": False,
        "terminology_note": "early_stopping_triggered dipisahkan tegas dari konvergensi optimizer; total warning dipisah antara inner_candidate_fits dan outer_refit.",
        "mlp_es": {
            "early_stopping_enabled": True,
            "max_iter": 500,
            "mean_cv_ap": mean_es,
            "ref_diff": diff_es,
            "outer_refit_warning_count_total": int(outer_es["outer_refit_warning_count"].sum()),
            "total_warning_count": int(outer_es["total_warning_count"].sum()),
            "n_iter_per_fold": [int(x) for x in outer_es["n_iter"].tolist()],
            "early_stopping_triggered_per_fold": [bool(x) for x in outer_es["early_stopping_triggered"].tolist()],
            "max_iter_reached_per_fold": [bool(x) for x in outer_es["max_iter_reached"].tolist()],
            "termination_status_per_fold": outer_es["termination_status"].tolist(),
        },
        "mlp_noes": {
            "early_stopping_enabled": False,
            "max_iter": 300,
            "mean_train_ap": float(outer_noes["train_ap"].mean()),
            "mean_cv_ap": mean_noes,
            "mean_cv_brier": float(outer_noes["val_brier"].mean()),
            "ref_diff": diff_noes,
            "inner_candidate_rows": int(len(inner_noes)),
            "inner_warning_count_total": int(outer_noes["inner_warning_count"].sum()),
            "outer_refit_warning_count_total": int(outer_noes["outer_refit_warning_count"].sum()),
            "total_warning_count": int(outer_noes["total_warning_count"].sum()),
            "n_iter_per_fold": [int(x) for x in outer_noes["n_iter"].tolist()],
            "max_iter_reached_per_fold": [bool(x) for x in outer_noes["max_iter_reached"].tolist()],
            "convergence_warning_present_per_fold": [bool(x) for x in outer_noes["convergence_warning_present"].tolist()],
            "termination_status_per_fold": outer_noes["termination_status"].tolist(),
        },
    }
    (HARMONIZED_EXP_DIR / "mlp_convergence_audit.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print("MLP TERMINATION & CONVERGENCE AUDIT SUMMARY:")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
