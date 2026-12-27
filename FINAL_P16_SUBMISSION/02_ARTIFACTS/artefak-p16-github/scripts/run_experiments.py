"""Run real 10-model 5-fold CV, Dev-only repeated timing, OOF calibration, and 5x3 Nested-CV."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from student_dropout_ml.config import CONFIG_PATH, METRICS_DIR, RAW_DATA_PATH, TABLES_DIR, load_config
from student_dropout_ml.data import compute_lf_sha256, create_locked_split, load_raw_dataset
from student_dropout_ml.evaluation import (
    benchmark_repeated_timing_dev_only,
    compute_oof_calibration,
    evaluate_models_cv,
    extract_logreg_coefficients,
)
from student_dropout_ml.models import get_harmonized_nested_cv_models, get_primary_10_models
from student_dropout_ml.reporting import build_experiment_manifest, collect_environment_info, save_json
from student_dropout_ml.validation import validate_feature_columns, validate_raw_schema, validate_split_disjoint


def main() -> int:
    parser = argparse.ArgumentParser(description="Run primary CV, timing, calibration, and Nested-CV experiments.")
    parser.add_argument("--config", type=Path, default=CONFIG_PATH, help="Path to YAML configuration file.")
    args = parser.parse_args()

    cfg = load_config(args.config)
    seed = cfg.project.seed
    cv_splits = cfg.split.cv_n_splits
    inner_splits = cfg.split.inner_n_splits

    t0 = time.perf_counter()
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    validate_raw_schema(df)
    dataset_sha = compute_lf_sha256(RAW_DATA_PATH)
    split = create_locked_split(df, seed=seed, test_size=cfg.split.test_size)
    validate_split_disjoint(split["idx_dev"], split["idx_test"])
    X_dev, y_dev = split["X_dev"], split["y_dev"]
    validate_feature_columns(X_dev)

    cv5 = StratifiedKFold(n_splits=cv_splits, shuffle=True, random_state=seed)
    primary_models = get_primary_10_models(seed=seed)
    oof_set = {
        "LogisticRegression (C=0.3, P12)",
        "DecisionTree (tuned Nested-CV)",
        "RandomForest (tuned Nested-CV)",
        "GradientBoosting (tuned Nested-CV)",
        "MLPClassifier ((32,) ReLU, ES)",
    }

    print(f"[1/4] Running 10-model {cv_splits}-fold Stratified CV + OOF on Dev (n={len(X_dev)}, seed={seed})...")
    cv_folds, cv_summary, oof_probs = evaluate_models_cv(
        primary_models, X_dev, y_dev, cv=cv5, collect_oof_for=oof_set
    )
    cv_summary["random_state"] = seed
    cv_summary["selected_metric"] = "average_precision"
    cv_summary["execution_status"] = "COMPLETED"
    p_cv_sum = TABLES_DIR / "cv_model_comparison.csv"
    p_cv_fold = TABLES_DIR / "cv_model_per_fold.csv"
    cv_summary.to_csv(p_cv_sum, index=False)
    cv_folds.to_csv(p_cv_fold, index=False)

    lr_folds = cv_folds[cv_folds["model"] == "LogisticRegression (C=0.3, P12)"].set_index("fold")["val_ap"]
    dummy_folds = cv_folds[cv_folds["model"] == "DummyClassifier (prior)"].set_index("fold")["val_ap"]
    base_rows = []
    for mname, grp in cv_folds.groupby("model", sort=False):
        s = grp.set_index("fold")["val_ap"]
        diff_dummy = s - dummy_folds
        diff_lr = s - lr_folds
        base_rows.append({
            "model": mname,
            "mean_cv_ap": float(s.mean()),
            "sd_cv_ap": float(s.std(ddof=1)),
            "gain_vs_dummy_ap": float(diff_dummy.mean()),
            "diff_vs_logreg_c03": float(diff_lr.mean()),
            "folds_higher_than_logreg": int((diff_lr > 0).sum()),
            "folds_lower_than_logreg": int((diff_lr < 0).sum()),
        })
    p_base = TABLES_DIR / "baseline_comparison.csv"
    pd.DataFrame(base_rows).to_csv(p_base, index=False)

    print("[2/4] Computing 4-metric OOF calibration and LogReg C=0.3 coefficients on Dev...")
    oof_summary, oof_bins = compute_oof_calibration(y_dev, oof_probs, n_bins=10)
    p_cal_sum = TABLES_DIR / "oof_calibration_summary.csv"
    p_cal_bins = TABLES_DIR / "oof_calibration_bins.csv"
    oof_summary.to_csv(p_cal_sum, index=False)
    oof_bins.to_csv(p_cal_bins, index=False)

    oof_pred_df = pd.DataFrame({"y_true": y_dev})
    for mname, p in oof_probs.items():
        oof_pred_df[f"prob_{mname.split(' (')[0]}"] = p
    p_oof_pred = TABLES_DIR / "oof_predictions_dev.csv"
    oof_pred_df.to_csv(p_oof_pred, index=False)

    fitted_lr = clone(primary_models["LogisticRegression (C=0.3, P12)"]).fit(X_dev, y_dev)
    p_coef = TABLES_DIR / "logreg_coefficients_dev.csv"
    extract_logreg_coefficients(fitted_lr).to_csv(p_coef, index=False)

    print(f"[3/4] Running Dev-only repeated timing benchmark ({cfg.split.repeated_timing_runs} repeats)...")
    timing_models = {
        "DummyClassifier (prior)": primary_models["DummyClassifier (prior)"],
        "LogisticRegression (C=0.3, P12)": primary_models["LogisticRegression (C=0.3, P12)"],
        "DecisionTree (default)": primary_models["DecisionTree (default)"],
        "RandomForest (default, n=200)": primary_models["RandomForest (default, n=200)"],
        "GradientBoosting (default)": primary_models["GradientBoosting (default)"],
        "MLPClassifier ((32,) ReLU, ES)": primary_models["MLPClassifier ((32,) ReLU, ES)"],
    }
    timing_df = benchmark_repeated_timing_dev_only(
        timing_models, X_dev, y_dev, n_repeats=cfg.split.repeated_timing_runs, seed=seed
    )
    p_timing = TABLES_DIR / "timing_benchmark_dev_only.csv"
    timing_df.to_csv(p_timing, index=False)

    print(f"[4/4] Running Harmonized {cv_splits}x{inner_splits} Nested-CV on Dev...")
    harm_models = get_harmonized_nested_cv_models(seed=seed, inner_splits=inner_splits)
    harm_folds, harm_summary, _ = evaluate_models_cv(harm_models, X_dev, y_dev, cv=cv5)
    p_harm_sum = TABLES_DIR / "harmonized_nested_cv_summary.csv"
    p_harm_fold = TABLES_DIR / "harmonized_nested_cv_per_fold.csv"
    harm_summary.to_csv(p_harm_sum, index=False)
    harm_folds.to_csv(p_harm_fold, index=False)

    elapsed = time.perf_counter() - t0
    mlp_warn = int(harm_folds.loc[harm_folds["model"].str.contains("no-ES"), "convergence_warning_count"].sum())

    produced = [p_cv_sum, p_cv_fold, p_base, p_cal_sum, p_cal_bins, p_oof_pred, p_coef, p_timing, p_harm_sum, p_harm_fold]
    manifest = build_experiment_manifest(
        config=cfg,
        dataset_sha256=dataset_sha,
        output_files=produced,
        model_name=cfg.selected_model.name,
        model_parameters={
            "C": cfg.selected_model.C,
            "solver": cfg.selected_model.solver,
            "max_iter": cfg.selected_model.max_iter,
            "harmonized_search_candidates": {
                "LogisticRegression": 6,
                "DecisionTree": 24,
                "RandomForest": 18,
                "GradientBoosting": 24,
                "MLP_no_ES": 8,
            },
        },
        validation_strategy=f"{cv_splits}-fold Stratified CV + Harmonized {cv_splits}x{inner_splits} Nested-CV (Dev n={len(X_dev)})",
        execution_status="COMPLETED",
    )
    save_json(manifest, METRICS_DIR / "experiment_manifest.json")

    meta = {
        "run_id": manifest["run_id"],
        "status": "COMPLETED",
        "elapsed_sec": round(elapsed, 2),
        "n_dev": int(len(X_dev)),
        "n_test_historical": int(len(split["X_test"])),
        "environment": collect_environment_info(cfg),
        "mlp_no_es_outer_convergence_warnings": mlp_warn,
    }
    save_json(meta, METRICS_DIR / "experiments_meta.json")
    print(f"RUN_EXPERIMENTS_COMPLETE in {elapsed:.2f}s | run_id={manifest['run_id']} | MLP warnings={mlp_warn}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
