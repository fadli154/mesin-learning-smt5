"""Run real 10-model 5-fold CV, Dev-only repeated timing, OOF calibration, and 5x3 Nested-CV."""
from __future__ import annotations

import sys
import time
from pathlib import Path

import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from student_dropout_ml.config import CV_N_SPLITS, METRICS_DIR, SEED, TABLES_DIR
from student_dropout_ml.data import create_locked_split, load_raw_dataset
from student_dropout_ml.evaluation import (
    benchmark_repeated_timing_dev_only,
    compute_oof_calibration,
    evaluate_models_cv,
    extract_logreg_coefficients,
)
from student_dropout_ml.models import get_harmonized_nested_cv_models, get_primary_10_models
from student_dropout_ml.reporting import collect_environment_info, save_json
from student_dropout_ml.validation import validate_feature_columns, validate_raw_schema, validate_split_disjoint


def main() -> int:
    t0 = time.perf_counter()
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_raw_dataset(verify_hash=True)
    validate_raw_schema(df)
    split = create_locked_split(df, seed=SEED)
    validate_split_disjoint(split["idx_dev"], split["idx_test"])
    X_dev, y_dev = split["X_dev"], split["y_dev"]
    validate_feature_columns(X_dev)

    cv5 = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)
    primary_models = get_primary_10_models(seed=SEED)
    oof_set = {
        "LogisticRegression (C=0.3, P12)",
        "DecisionTree (tuned Nested-CV)",
        "RandomForest (tuned Nested-CV)",
        "GradientBoosting (tuned Nested-CV)",
        "MLPClassifier ((32,) ReLU, ES)",
    }

    print("[1/4] Running 10-model 5-fold Stratified CV + OOF predictions on Development Set (n=3,539)...")
    cv_folds, cv_summary, oof_probs = evaluate_models_cv(
        primary_models, X_dev, y_dev, cv=cv5, collect_oof_for=oof_set
    )
    cv_summary["random_state"] = SEED
    cv_summary["selected_metric"] = "average_precision"
    cv_summary["execution_status"] = "VERIFIED"
    cv_summary.to_csv(TABLES_DIR / "cv_model_comparison.csv", index=False)
    cv_folds.to_csv(TABLES_DIR / "cv_model_per_fold.csv", index=False)

    # Baseline comparison table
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
    pd.DataFrame(base_rows).to_csv(TABLES_DIR / "baseline_comparison.csv", index=False)

    # 2. OOF calibration & LogReg coefficients
    print("[2/4] Computing 4-metric OOF calibration and LogReg C=0.3 coefficients on Development Set...")
    oof_summary, oof_bins = compute_oof_calibration(y_dev, oof_probs, n_bins=10)
    oof_summary.to_csv(TABLES_DIR / "oof_calibration_summary.csv", index=False)
    oof_bins.to_csv(TABLES_DIR / "oof_calibration_bins.csv", index=False)

    oof_pred_df = pd.DataFrame({"y_true": y_dev})
    for mname, p in oof_probs.items():
        oof_pred_df[f"prob_{mname.split(' (')[0]}"] = p
    oof_pred_df.to_csv(TABLES_DIR / "oof_predictions_dev.csv", index=False)

    fitted_lr = clone(primary_models["LogisticRegression (C=0.3, P12)"]).fit(X_dev, y_dev)
    extract_logreg_coefficients(fitted_lr).to_csv(TABLES_DIR / "logreg_coefficients_dev.csv", index=False)

    # 3. Dev-only repeated timing benchmark
    print("[3/4] Running Dev-only repeated timing benchmark (5 repeats, n_fit=2,831, n_pred=708)...")
    timing_models = {
        "DummyClassifier (prior)": primary_models["DummyClassifier (prior)"],
        "LogisticRegression (C=0.3, P12)": primary_models["LogisticRegression (C=0.3, P12)"],
        "DecisionTree (default)": primary_models["DecisionTree (default)"],
        "RandomForest (default, n=200)": primary_models["RandomForest (default, n=200)"],
        "GradientBoosting (default)": primary_models["GradientBoosting (default)"],
        "MLPClassifier ((32,) ReLU, ES)": primary_models["MLPClassifier ((32,) ReLU, ES)"],
    }
    timing_df = benchmark_repeated_timing_dev_only(timing_models, X_dev, y_dev, seed=SEED)
    timing_df.to_csv(TABLES_DIR / "timing_benchmark_dev_only.csv", index=False)

    # 4. Harmonized 5x3 Nested-CV (captures MLP no-ES convergence warnings honestly)
    print("[4/4] Running Harmonized 5x3 Nested-CV on Development Set...")
    harm_models = get_harmonized_nested_cv_models(seed=SEED)
    harm_folds, harm_summary, _ = evaluate_models_cv(harm_models, X_dev, y_dev, cv=cv5)
    harm_summary.to_csv(TABLES_DIR / "harmonized_nested_cv_summary.csv", index=False)
    harm_folds.to_csv(TABLES_DIR / "harmonized_nested_cv_per_fold.csv", index=False)

    elapsed = time.perf_counter() - t0
    mlp_warn = int(harm_folds.loc[harm_folds["model"].str.contains("no-ES"), "convergence_warning_count"].sum())
    meta = {
        "status": "VERIFIED",
        "elapsed_sec": round(elapsed, 2),
        "n_dev": int(len(X_dev)),
        "n_test_historical": int(len(split["X_test"])),
        "environment": collect_environment_info(),
        "mlp_no_es_outer_convergence_warnings": mlp_warn,
    }
    save_json(meta, METRICS_DIR / "experiments_meta.json")
    print(f"RUN_EXPERIMENTS_COMPLETE in {elapsed:.2f}s | MLP no-ES outer warnings={mlp_warn}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
