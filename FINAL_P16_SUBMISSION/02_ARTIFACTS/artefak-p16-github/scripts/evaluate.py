"""Run historical held-out descriptive evaluation, error analysis, subgroup Wilson CI, and sensitivity."""
from __future__ import annotations

import argparse
import sys
import time
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from student_dropout_ml.config import ARTIFACTS_DIR, CONFIG_PATH, METRICS_DIR, RAW_DATA_PATH, TABLES_DIR, load_config
from student_dropout_ml.data import compute_lf_sha256, create_locked_split, create_no_enrolled_split, load_raw_dataset
from student_dropout_ml.evaluation import (
    compute_binary_metrics,
    compute_subgroup_wilson_audit,
    evaluate_models_cv,
    manual_verify_confusion_metrics,
)
from student_dropout_ml.models import get_primary_10_models
from student_dropout_ml.reporting import build_evaluation_manifest, save_json
from student_dropout_ml.validation import validate_feature_columns


def main() -> int:
    parser = argparse.ArgumentParser(description="Run historical held-out evaluation and error/subgroup audit.")
    parser.add_argument("--config", type=Path, default=CONFIG_PATH, help="Path to YAML configuration file.")
    args = parser.parse_args()

    cfg = load_config(args.config)
    seed = cfg.project.seed
    threshold = cfg.split.threshold_default
    target_col = cfg.dataset.target_col

    t0 = time.perf_counter()
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    split = create_locked_split(df, seed=seed, test_size=cfg.split.test_size)
    X_dev, y_dev = split["X_dev"], split["y_dev"]
    X_test, y_test = split["X_test"], split["y_test"]
    df_test = split["df_test"]
    validate_feature_columns(X_dev)
    validate_feature_columns(X_test)

    models_all = get_primary_10_models(seed=seed)
    eval_models = {
        "DummyClassifier (prior)": models_all["DummyClassifier (prior)"],
        "LogisticRegression (C=0.3, P12)": models_all["LogisticRegression (C=0.3, P12)"],
        "DecisionTree (tuned Nested-CV)": models_all["DecisionTree (tuned Nested-CV)"],
        "RandomForest (tuned Nested-CV)": models_all["RandomForest (tuned Nested-CV)"],
        "GradientBoosting (tuned Nested-CV)": models_all["GradientBoosting (tuned Nested-CV)"],
        "MLPClassifier ((32,) ReLU, ES)": models_all["MLPClassifier ((32,) ReLU, ES)"],
    }

    hist_rows = []
    test_probs: dict[str, np.ndarray] = {}
    fitted_lr = None

    for name, est in eval_models.items():
        m = clone(est).fit(X_dev, y_dev)
        p = m.predict_proba(X_test)[:, 1]
        test_probs[name] = p
        if name == "LogisticRegression (C=0.3, P12)":
            fitted_lr = m
        met = compute_binary_metrics(y_test, p, threshold)
        chk = manual_verify_confusion_metrics(met["tp"], met["fp"], met["tn"], met["fn"])
        for k, v in chk.items():
            assert abs(met[k] - v) < 1e-12
        pred = (p >= threshold).astype(int)
        fp_mask = (y_test == 0) & (pred == 1)
        fp_enrolled = int((fp_mask & (df_test[target_col].to_numpy() == "Enrolled")).sum())
        fp_grad = int((fp_mask & (df_test[target_col].to_numpy() == "Graduate")).sum())
        hist_rows.append({
            "model": name,
            "partition": "Historical Held-Out (n=885, previously accessed in P11-P12)",
            **met,
            "fp_from_enrolled": fp_enrolled,
            "fp_from_graduate": fp_grad,
        })

    hist_df = pd.DataFrame(hist_rows)
    hist_df.to_csv(TABLES_DIR / "historical_test_evaluation.csv", index=False)

    # Save per-sample historical test probabilities strictly for traceable article_fig03.png PR/ROC curves
    pd.DataFrame({
        "y_true": y_test,
        "original_target": df_test[target_col].to_numpy(),
        "prob_logreg_c03": test_probs["LogisticRegression (C=0.3, P12)"],
        "prob_dt_tuned": test_probs["DecisionTree (tuned Nested-CV)"],
        "prob_rf_tuned": test_probs["RandomForest (tuned Nested-CV)"],
        "prob_gb_tuned": test_probs["GradientBoosting (tuned Nested-CV)"],
        "prob_mlp_es": test_probs["MLPClassifier ((32,) ReLU, ES)"],
    }).to_csv(TABLES_DIR / "historical_test_predictions.csv", index=False)

    assert fitted_lr is not None
    model_path = ARTIFACTS_DIR / "logreg_c03_pipeline.joblib"
    joblib.dump(fitted_lr, model_path)

    lr_prob = test_probs["LogisticRegression (C=0.3, P12)"]
    sub_df = compute_subgroup_wilson_audit(df_test, y_test, lr_prob, threshold=threshold)
    sub_df.to_csv(TABLES_DIR / "subgroup_evaluation.csv", index=False)

    case_specs = [
        (801, "False Negative (extreme)", "Passed all 8 first-semester units (grade 12.83) yet recorded Dropout; post-Sem 1 / non-academic causes and dropout timing are absent from UCI #697.", "Add longitudinal attendance/LMS signals in future local cohort studies."),
        (535, "False Positive (Enrolled right-censoring)", "0/6 first-semester units approved (grade 0.00) while still Enrolled at observation cutoff; right-censoring yields label 0 despite severe academic risk.", "Model Enrolled via survival / competing-risk analysis rather than static binary label."),
        (117, "False Positive (early struggle, eventual Graduate)", "0/5 first-semester units approved (grade 0.00) yet later graduated; recovery in subsequent semesters is intentionally excluded from Sem-1 input.", "Use scores strictly for voluntary outreach; human advisor verifies student trajectory."),
        (38, "False Negative (borderline probability)", "6/7 first-semester units approved (grade 11.67), Dropout; LogReg probability 0.4999 falls 0.0001 below rigid 0.50 cutoff while model families diverge (0.26–0.80).", "Replace rigid 0.50 cutoff with tiered priority bands calibrated to counseling capacity."),
    ]
    err_rows = []
    for idx, err_type, explanation, action in case_specs:
        row_t = df_test.iloc[idx]
        p_lr = float(lr_prob[idx])
        err_rows.append({
            "anonymous_id": f"#{idx}",
            "original_target": str(row_t[target_col]),
            "actual_label": int(y_test[idx]),
            "predicted_label_logreg": int(p_lr >= threshold),
            "prob_logreg_c03": round(p_lr, 6),
            "prob_gb_tuned": round(float(test_probs["GradientBoosting (tuned Nested-CV)"][idx]), 6),
            "prob_rf_tuned": round(float(test_probs["RandomForest (tuned Nested-CV)"][idx]), 6),
            "prob_mlp_es": round(float(test_probs["MLPClassifier ((32,) ReLU, ES)"][idx]), 6),
            "sem1_enrolled": int(row_t["Curricular units 1st sem (enrolled)"]),
            "sem1_approved": int(row_t["Curricular units 1st sem (approved)"]),
            "sem1_grade": round(float(row_t["Curricular units 1st sem (grade)"]), 4),
            "error_type": err_type,
            "explanation_and_possible_cause": explanation,
            "recommended_action": action,
        })
    pd.DataFrame(err_rows).to_csv(TABLES_DIR / "error_analysis.csv", index=False)

    no_enr = create_no_enrolled_split(df, seed=seed)
    sens_models = {
        "DummyClassifier (prior)": models_all["DummyClassifier (prior)"],
        "LogisticRegression (C=0.3, P12)": models_all["LogisticRegression (C=0.3, P12)"],
        "GradientBoosting (tuned Nested-CV)": models_all["GradientBoosting (tuned Nested-CV)"],
    }
    cv5_sens = StratifiedKFold(n_splits=cfg.split.cv_n_splits, shuffle=True, random_state=seed)
    _, sens_sum, _ = evaluate_models_cv(sens_models, no_enr["X_dev"], no_enr["y_dev"], cv=cv5_sens)
    sens_sum["n_dev_no_enrolled"] = int(len(no_enr["X_dev"]))
    sens_sum["positive_prevalence"] = float(no_enr["y_dev"].mean())
    sens_sum.to_csv(TABLES_DIR / "sensitivity_no_enrolled.csv", index=False)

    elapsed = time.perf_counter() - t0
    exp_manifest_path = METRICS_DIR / "experiment_manifest.json"
    run_id = "unlinked-eval-run"
    if exp_manifest_path.is_file():
        import json as _json
        run_id = _json.loads(exp_manifest_path.read_text(encoding="utf-8")).get("run_id", run_id)

    eval_outputs = [
        TABLES_DIR / "historical_test_evaluation.csv",
        TABLES_DIR / "historical_test_predictions.csv",
        TABLES_DIR / "subgroup_evaluation.csv",
        TABLES_DIR / "error_analysis.csv",
        TABLES_DIR / "sensitivity_no_enrolled.csv",
    ]
    eval_manifest = build_evaluation_manifest(
        run_id=run_id,
        config=cfg,
        dataset_sha256=compute_lf_sha256(RAW_DATA_PATH),
        output_files=eval_outputs,
        historical_test_note="n=885 partition previously accessed in P11-P12; reported descriptively as historical held-out evaluation, not as independent blind test.",
        execution_status="COMPLETED",
    )
    save_json(eval_manifest, METRICS_DIR / "evaluation_manifest.json")

    save_json({
        "run_id": run_id,
        "status": "COMPLETED",
        "elapsed_sec": round(elapsed, 2),
        "config_sha256": cfg.config_sha256,
        "historical_test_note": "n=885 partition previously accessed in P11-P12; reported descriptively as historical held-out evaluation, not as independent blind test.",
        "logreg_historical_ap": float(hist_df.loc[hist_df["model"].str.contains("C=0.3"), "ap"].iloc[0]),
        "logreg_fp_total": int(hist_df.loc[hist_df["model"].str.contains("C=0.3"), "fp"].iloc[0]),
        "logreg_fp_from_enrolled": int(hist_df.loc[hist_df["model"].str.contains("C=0.3"), "fp_from_enrolled"].iloc[0]),
    }, METRICS_DIR / "evaluation_meta.json")
    print(f"EVALUATE_COMPLETE in {elapsed:.2f}s | saved {model_path.relative_to(REPO_ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
