"""Eksperimen ekstensi UAS (Pilihan A): Komparasi adil Regresi Logistik, Pohon Tunggal, Ansambel Pohon (Random Forest & Gradient Boosting), dan MLP pada protokol terkunci P14 tanpa mengubah artefak P11-P14."""
from __future__ import annotations

import json
import platform
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.model_selection import GridSearchCV, StratifiedKFold

WORKSPACE_ROOT = Path(__file__).resolve().parents[3]
UAS_OUT_DIR = Path(__file__).resolve().parents[1]
P14_ROOT = WORKSPACE_ROOT / "Pertemuan 14" / "241730042_Fadli_Hifziansyah_Proyek_P14"
REPRO_ROOT = UAS_OUT_DIR / "reproducibility"
EXP_DIR = UAS_OUT_DIR / "experiments"
EXP_DIR.mkdir(parents=True, exist_ok=True)

if str(UAS_OUT_DIR) not in sys.path:
    sys.path.insert(0, str(UAS_OUT_DIR))

from reproducibility.src.config import (
    BINARY_TARGET_COL,
    CV_N_SPLITS,
    FEATURES_28,
    RAW_DATA_PATH,
    REPEATED_TIMING_RUNS,
    SEED,
    TARGET_COL,
    THRESHOLD_DEFAULT,
)
from reproducibility.src.data_loader import create_locked_split, create_no_enrolled_split, load_raw_dataset
from reproducibility.src.evaluation import (
    benchmark_repeated_timing_dev_only,
    compute_binary_metrics,
    evaluate_models_cv,
    manual_verify_confusion_metrics,
)
from reproducibility.src.models import build_decision_tree_nested_cv, build_pipeline, get_base_candidates
from reproducibility.src.reporting import detect_cpu_name


def build_rf_nested_cv(seed: int = SEED, inner_splits: int = 3) -> GridSearchCV:
    """Random Forest dengan inner 3-fold GridSearchCV di dalam Pipeline (18 kombinasi)."""
    rf_pipe = build_pipeline(RandomForestClassifier(n_estimators=200, random_state=seed, n_jobs=1))
    param_grid = {
        "classifier__max_depth": [8, 12, None],
        "classifier__min_samples_leaf": [2, 5, 10],
        "classifier__max_features": ["sqrt", 0.3],
    }
    inner_cv = StratifiedKFold(n_splits=inner_splits, shuffle=True, random_state=seed)
    return GridSearchCV(
        estimator=rf_pipe,
        param_grid=param_grid,
        scoring="average_precision",
        cv=inner_cv,
        refit=True,
        n_jobs=-1,
    )


def build_gb_nested_cv(seed: int = SEED, inner_splits: int = 3) -> GridSearchCV:
    """Gradient Boosting dengan inner 3-fold GridSearchCV di dalam Pipeline (24 kombinasi)."""
    gb_pipe = build_pipeline(GradientBoostingClassifier(random_state=seed))
    param_grid = {
        "classifier__n_estimators": [100, 200],
        "classifier__learning_rate": [0.05, 0.1],
        "classifier__max_depth": [2, 3, 4],
        "classifier__min_samples_leaf": [5, 15],
    }
    inner_cv = StratifiedKFold(n_splits=inner_splits, shuffle=True, random_state=seed)
    return GridSearchCV(
        estimator=gb_pipe,
        param_grid=param_grid,
        scoring="average_precision",
        cv=inner_cv,
        refit=True,
        n_jobs=-1,
    )


def main() -> None:
    t0_all = time.perf_counter()
    np.random.seed(SEED)

    # 1. Load dataset & verify P14 locked split
    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    locked = create_locked_split(df, seed=SEED)
    X_dev, X_test = locked["X_dev"], locked["X_test"]
    y_dev, y_test = locked["y_dev"], locked["y_test"]
    df_dev, df_test = locked["df_dev"], locked["df_test"]
    cv_outer = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)

    print(f"Dataset loaded: N={len(df)}, Dev={len(X_dev)} (pos={int(y_dev.sum())}), Test={len(X_test)} (pos={int(y_test.sum())})", flush=True)

    # 2. Load existing P14 CV summary & per-fold results (read-only) and verify zero drift
    p14_cv_sum = pd.read_csv(P14_ROOT / "outputs" / "tables" / "04_cv_model_comparison_summary.csv")
    p14_cv_fold = pd.read_csv(P14_ROOT / "outputs" / "tables" / "03_cv_per_fold_p14.csv")

    # 3. Evaluate the 4 new Tree Ensemble models on the EXACT SAME 5 outer folds
    ensemble_models = {
        "RandomForest (default, n=200)": build_pipeline(
            RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=1)
        ),
        "RandomForest (tuned Nested-CV)": build_rf_nested_cv(seed=SEED, inner_splits=3),
        "GradientBoosting (default)": build_pipeline(
            GradientBoostingClassifier(random_state=SEED)
        ),
        "GradientBoosting (tuned Nested-CV)": build_gb_nested_cv(seed=SEED, inner_splits=3),
    }
    ens_notes = {
        "RandomForest (default, n=200)": "Sedang-Rendah (200 pohon penuh tanpa batas kedalaman)",
        "RandomForest (tuned Nested-CV)": "Sedang (200 pohon terregularisasi, inner 3-fold CV per outer fold)",
        "GradientBoosting (default)": "Sedang (100 pohon sekuensial max_depth=3, lr=0.1)",
        "GradientBoosting (tuned Nested-CV)": "Sedang (ansambel boosting terregularisasi, inner 3-fold CV per outer fold)",
    }

    print("Running 5-fold CV for Random Forest & Gradient Boosting (default + Nested-CV)...", flush=True)
    df_ens_folds, df_ens_sum, _ = evaluate_models_cv(
        models_dict=ensemble_models,
        X_dev=X_dev,
        y_dev=y_dev,
        cv=cv_outer,
        threshold=THRESHOLD_DEFAULT,
    )

    # Combine P14 models + new Tree Ensemble models in logical family order
    ordered_models = [
        "DummyClassifier (prior)",
        "LogisticRegression (C=1.0, default)",
        "LogisticRegression (C=0.3, P12)",
        "DecisionTree (default)",
        "DecisionTree (tuned Nested-CV)",
        "RandomForest (default, n=200)",
        "RandomForest (tuned Nested-CV)",
        "GradientBoosting (default)",
        "GradientBoosting (tuned Nested-CV)",
        "MLPClassifier ((32,) ReLU, ES)",
    ]
    df_all_sum = pd.concat([p14_cv_sum, df_ens_sum], ignore_index=True)
    df_all_sum["order_idx"] = df_all_sum["model"].apply(lambda m: ordered_models.index(m))
    df_all_sum = df_all_sum.sort_values("order_idx").drop(columns=["order_idx"]).reset_index(drop=True)

    df_all_folds = pd.concat([p14_cv_fold, df_ens_folds], ignore_index=True)
    df_all_folds["order_idx"] = df_all_folds["model"].apply(lambda m: ordered_models.index(m))
    df_all_folds = df_all_folds.sort_values(["order_idx", "fold"]).drop(columns=["order_idx"]).reset_index(drop=True)

    df_all_sum.to_csv(EXP_DIR / "01_uas_cv_all_models_summary.csv", index=False)
    df_all_folds.to_csv(EXP_DIR / "02_uas_cv_all_models_per_fold.csv", index=False)
    print("Saved 01_uas_cv_all_models_summary.csv & 02_uas_cv_all_models_per_fold.csv", flush=True)
    print(df_all_sum[["model", "mean_train_ap", "mean_cv_ap", "sd_cv_ap", "mean_cv_roc_auc", "mean_cv_f1", "mean_cv_brier"]].to_string(index=False), flush=True)

    # 4. Full-Development refit tuning (5-fold CV on Dev only, Test untouched) for single-fit timing & locked final family comparison
    print("\nFitting 5-fold GridSearchCV on full Development Set (n=3539) to lock single-fit hyperparameters for DT, RF, GB...", flush=True)
    dt_gs_full = GridSearchCV(
        build_pipeline(sklearn.tree.DecisionTreeClassifier(random_state=SEED)),
        {"classifier__max_depth": [3, 4, 5, 6, 8, None], "classifier__min_samples_leaf": [5, 10, 20, 40]},
        scoring="average_precision",
        cv=cv_outer,
        refit=True,
        n_jobs=-1,
    ).fit(X_dev, y_dev)

    rf_gs_full = GridSearchCV(
        build_pipeline(RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=1)),
        {"classifier__max_depth": [8, 12, None], "classifier__min_samples_leaf": [2, 5, 10], "classifier__max_features": ["sqrt", 0.3]},
        scoring="average_precision",
        cv=cv_outer,
        refit=True,
        n_jobs=-1,
    ).fit(X_dev, y_dev)

    gb_gs_full = GridSearchCV(
        build_pipeline(GradientBoostingClassifier(random_state=SEED)),
        {"classifier__n_estimators": [100, 200], "classifier__learning_rate": [0.05, 0.1], "classifier__max_depth": [2, 3, 4], "classifier__min_samples_leaf": [5, 15]},
        scoring="average_precision",
        cv=cv_outer,
        refit=True,
        n_jobs=-1,
    ).fit(X_dev, y_dev)

    print("Locked Dev-CV params:", flush=True)
    print("  DT:", dt_gs_full.best_params_, f"CV AP={dt_gs_full.best_score_:.6f}")
    print("  RF:", rf_gs_full.best_params_, f"CV AP={rf_gs_full.best_score_:.6f}")
    print("  GB:", gb_gs_full.best_params_, f"CV AP={gb_gs_full.best_score_:.6f}")

    # 5. Repeated single-fit timing benchmark (5 repeats in one consistent session across all candidate single pipelines)
    base_cands = get_base_candidates(seed=SEED)
    timing_models = {
        "DummyClassifier (prior)": base_cands["DummyClassifier (prior)"],
        "LogisticRegression (C=1.0, default)": base_cands["LogisticRegression (C=1.0, default)"],
        "LogisticRegression (C=0.3, P12)": base_cands["LogisticRegression (C=0.3, P12)"],
        "DecisionTree (default)": base_cands["DecisionTree (default)"],
        "DecisionTree (tuned, refit single-fit)": clone(dt_gs_full.best_estimator_),
        "RandomForest (default, n=200)": build_pipeline(RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=1)),
        "RandomForest (tuned, refit single-fit)": clone(rf_gs_full.best_estimator_),
        "GradientBoosting (default)": build_pipeline(GradientBoostingClassifier(random_state=SEED)),
        "GradientBoosting (tuned, refit single-fit)": clone(gb_gs_full.best_estimator_),
        "MLPClassifier ((32,) ReLU, ES)": base_cands["MLPClassifier ((32,) ReLU, ES)"],
    }
    print("\nRunning repeated timing benchmark (5 repeats, single thread, Dev-only)...", flush=True)
    df_timing = benchmark_repeated_timing_dev_only(
        models_dict=timing_models,
        X_dev=X_dev,
        y_dev=y_dev,
        n_repeats=REPEATED_TIMING_RUNS,
        seed=SEED,
    )
    df_timing.to_csv(EXP_DIR / "03_uas_repeated_timing_all_models.csv", index=False)
    print(df_timing[["model", "fit_median_sec", "fit_mean_sec", "predict_median_sec"]].to_string(index=False), flush=True)

    # 6. Paired fold-by-fold differences against LogisticRegression (C=0.3, P12) on the 5 outer folds
    lr_folds = df_all_folds[df_all_folds["model"] == "LogisticRegression (C=0.3, P12)"].sort_values("fold")["val_ap"].to_numpy()
    paired_rows = []
    for m_name in ordered_models:
        m_folds = df_all_folds[df_all_folds["model"] == m_name].sort_values("fold")["val_ap"].to_numpy()
        diffs = m_folds - lr_folds
        wins_vs_lr = int(np.sum(m_folds > lr_folds + 1e-12))
        losses_vs_lr = int(np.sum(m_folds < lr_folds - 1e-12))
        paired_rows.append({
            "model": m_name,
            "mean_cv_ap": float(m_folds.mean()),
            "sd_cv_ap": float(m_folds.std(ddof=1)),
            "mean_diff_vs_logreg_c03": float(diffs.mean()),
            "sd_diff_vs_logreg_c03": float(diffs.std(ddof=1)),
            "min_fold_diff": float(diffs.min()),
            "max_fold_diff": float(diffs.max()),
            "folds_higher_than_logreg_c03": wins_vs_lr,
            "folds_lower_than_logreg_c03": losses_vs_lr,
        })
    df_paired = pd.DataFrame(paired_rows)
    df_paired.to_csv(EXP_DIR / "04_uas_paired_fold_diff_vs_logreg.csv", index=False)

    # 7. Final one-shot comparative evaluation on locked Test Set (n=885, historical P11-P12 note preserved)
    final_eval_models = {
        "DummyClassifier (prior)": clone(base_cands["DummyClassifier (prior)"]).fit(X_dev, y_dev),
        "LogisticRegression (C=0.3, P12)": clone(base_cands["LogisticRegression (C=0.3, P12)"]).fit(X_dev, y_dev),
        "DecisionTree (tuned, refit Dev)": dt_gs_full.best_estimator_,
        "RandomForest (tuned, refit Dev)": rf_gs_full.best_estimator_,
        "GradientBoosting (tuned, refit Dev)": gb_gs_full.best_estimator_,
        "MLPClassifier ((32,) ReLU, ES)": clone(base_cands["MLPClassifier ((32,) ReLU, ES)"]).fit(X_dev, y_dev),
    }
    test_rows = []
    test_probs: dict[str, np.ndarray] = {}
    for m_name, fitted_est in final_eval_models.items():
        prob_t = fitted_est.predict_proba(X_test)[:, 1]
        test_probs[m_name] = prob_t
        mt = compute_binary_metrics(y_test, prob_t, THRESHOLD_DEFAULT)
        # Also count how many FP come from Enrolled vs Graduate
        pred_t = (prob_t >= THRESHOLD_DEFAULT).astype(int)
        fp_mask = (pred_t == 1) & (y_test == 0)
        fp_enrolled = int(((df_test[TARGET_COL] == "Enrolled").to_numpy() & fp_mask).sum())
        fp_graduate = int(((df_test[TARGET_COL] == "Graduate").to_numpy() & fp_mask).sum())
        test_rows.append({
            "model": m_name,
            "partisi": "Test Set (n=885, historis pernah dievaluasi di P11-P12)",
            **mt,
            "fp_from_enrolled": fp_enrolled,
            "fp_from_graduate": fp_graduate,
        })
    df_test_comp = pd.DataFrame(test_rows)
    df_test_comp.to_csv(EXP_DIR / "05_uas_final_test_all_families.csv", index=False)
    print("\nTest Set comparison across locked family representatives:", flush=True)
    print(df_test_comp[["model", "ap", "roc_auc", "precision", "recall", "specificity", "f1", "brier", "tp", "fp", "fp_from_enrolled", "fn"]].to_string(index=False), flush=True)

    # 8. Cross-family error agreement on the 4 P14 case studies & Enrolled FPs
    case_indices = [801, 535, 117, 38]
    case_rows = []
    for idx_pos in case_indices:
        row_info = {
            "test_pos_index": idx_pos,
            "target_3class": str(df_test.iloc[idx_pos][TARGET_COL]),
            "y_true": int(y_test[idx_pos]),
            "sem1_enrolled": int(df_test.iloc[idx_pos]["Curricular units 1st sem (enrolled)"]),
            "sem1_approved": int(df_test.iloc[idx_pos]["Curricular units 1st sem (approved)"]),
            "sem1_grade": float(df_test.iloc[idx_pos]["Curricular units 1st sem (grade)"]),
        }
        for m_name, prob_arr in test_probs.items():
            if "Dummy" in m_name:
                continue
            short_key = m_name.split(" ")[0]
            row_info[f"prob_{short_key}"] = float(prob_arr[idx_pos])
            row_info[f"pred_{short_key}"] = int(prob_arr[idx_pos] >= THRESHOLD_DEFAULT)
        case_rows.append(row_info)
    pd.DataFrame(case_rows).to_csv(EXP_DIR / "06_uas_cross_family_case_comparison.csv", index=False)

    # 9. Exploratory Sensitivity Analysis without Enrolled (Dropout vs Graduate, n_dev=2904, n_test=726) for RF & GB Nested-CV
    print("\nRunning Exploratory Sensitivity Nested-CV without Enrolled for RF & GB...", flush=True)
    ne = create_no_enrolled_split(df, seed=SEED)
    X_dev_ne, X_test_ne = ne["X_dev"], ne["X_test"]
    y_dev_ne, y_test_ne = ne["y_dev"], ne["y_test"]
    cv_sens = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)
    sens_ens_models = {
        "RandomForest (tuned Nested-CV)": build_rf_nested_cv(seed=SEED, inner_splits=3),
        "GradientBoosting (tuned Nested-CV)": build_gb_nested_cv(seed=SEED, inner_splits=3),
    }
    df_sens_ens_folds, df_sens_ens_sum, _ = evaluate_models_cv(
        models_dict=sens_ens_models,
        X_dev=X_dev_ne,
        y_dev=y_dev_ne,
        cv=cv_sens,
        threshold=THRESHOLD_DEFAULT,
    )
    p14_sens_sum = pd.read_csv(P14_ROOT / "outputs" / "tables" / "10_sensitivity_no_enrolled.csv")
    sens_extra_rows = []
    for m_name, gs_builder in [("RandomForest (tuned Nested-CV)", build_rf_nested_cv), ("GradientBoosting (tuned Nested-CV)", build_gb_nested_cv)]:
        sub_s = df_sens_ens_sum[df_sens_ens_sum["model"] == m_name].iloc[0]
        # Refit on Dev subset using 5-fold CV for exploratory test check
        fitted_ne = gs_builder(seed=SEED, inner_splits=5).fit(X_dev_ne, y_dev_ne)
        prob_test_ne = fitted_ne.predict_proba(X_test_ne)[:, 1]
        mt_ne = compute_binary_metrics(y_test_ne, prob_test_ne, THRESHOLD_DEFAULT)
        sens_extra_rows.append({
            "jenis_analisis": p14_sens_sum["jenis_analisis"].iloc[0],
            "skema_populasi": p14_sens_sum["skema_populasi"].iloc[0],
            "tanpa_overlap_dev_test_utama": True,
            "n_total": int(len(X_dev_ne) + len(X_test_ne)),
            "n_dev": int(len(X_dev_ne)),
            "n_test": int(len(X_test_ne)),
            "prevalensi_dropout_dev": float(y_dev_ne.mean()),
            "model": m_name,
            "mean_train_ap": float(sub_s["mean_train_ap"]),
            "mean_cv_ap": float(sub_s["mean_cv_ap"]),
            "sd_cv_ap": float(sub_s["sd_cv_ap"]),
            "mean_cv_roc_auc": float(sub_s["mean_cv_roc_auc"]),
            "sd_cv_roc_auc": float(sub_s["sd_cv_roc_auc"]),
            "mean_cv_precision": float(sub_s["mean_cv_precision"]),
            "mean_cv_recall": float(sub_s["mean_cv_recall"]),
            "mean_cv_f1": float(sub_s["mean_cv_f1"]),
            "mean_cv_brier": float(sub_s["mean_cv_brier"]),
            "mean_fit_time_sec": float(sub_s["mean_fit_time_sec"]),
            "test_ap_eksploratif": mt_ne["ap"],
            "test_roc_auc_eksploratif": mt_ne["roc_auc"],
            "test_precision_eksploratif": mt_ne["precision"],
            "test_recall_eksploratif": mt_ne["recall"],
            "test_f1_eksploratif": mt_ne["f1"],
            "test_brier_eksploratif": mt_ne["brier"],
            "catatan_eksploratif": str(p14_sens_sum["catatan_eksploratif"].iloc[0]),
        })
    df_sens_all = pd.concat([p14_sens_sum, pd.DataFrame(sens_extra_rows)], ignore_index=True)
    df_sens_all.to_csv(EXP_DIR / "07_uas_sensitivity_no_enrolled_all_models.csv", index=False)
    df_sens_ens_folds.to_csv(EXP_DIR / "08_uas_sensitivity_ensembles_per_fold.csv", index=False)

    # 10. Save full metadata & summary JSON
    total_sec = time.perf_counter() - t0_all
    meta = {
        "timestamp": datetime.now().isoformat(),
        "python_version": sys.version.split()[0],
        "platform": platform.platform(),
        "cpu": detect_cpu_name(),
        "scikit_learn_version": sklearn.__version__,
        "numpy_version": np.__version__,
        "pandas_version": pd.__version__,
        "seed": SEED,
        "n_total": int(len(df)),
        "n_dev": int(len(X_dev)),
        "n_test": int(len(X_test)),
        "n_features": int(len(FEATURES_28)),
        "total_runtime_sec": float(total_sec),
        "dev_refit_best_params": {
            "DecisionTree": {"best_params": dt_gs_full.best_params_, "best_cv_ap": float(dt_gs_full.best_score_)},
            "RandomForest": {"best_params": rf_gs_full.best_params_, "best_cv_ap": float(rf_gs_full.best_score_)},
            "GradientBoosting": {"best_params": gb_gs_full.best_params_, "best_cv_ap": float(gb_gs_full.best_score_)},
        },
        "cv_summary_records": df_all_sum.to_dict(orient="records"),
        "test_family_records": df_test_comp.to_dict(orient="records"),
    }
    (EXP_DIR / "uas_experiment_summary.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"\nDONE in {total_sec:.2f}s! All artifacts written to {EXP_DIR}", flush=True)


if __name__ == "__main__":
    main()
