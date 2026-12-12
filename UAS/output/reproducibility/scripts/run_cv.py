"""Menjalankan 5-Fold CV utama (10 model), kalibrasi OOF Development Set, dan ekstraksi koefisien LogReg (C=0.3)."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold

REPRO_ROOT = Path(__file__).resolve().parents[1]
if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import (
    CV_N_SPLITS,
    FINAL_EXP_DIR,
    ORIGINAL_EXP_DIR,
    RAW_DATA_PATH,
    SEED,
    TABLES_DIR,
    THRESHOLD_DEFAULT,
)
from src.data_loader import create_locked_split, load_raw_dataset
from src.evaluation import (
    compute_oof_calibration,
    evaluate_models_cv,
    extract_logreg_coefficients,
)
from src.models import get_base_candidates, get_primary_10_models
from src.reporting import collect_runtime_environment


def main() -> None:
    t0 = time.perf_counter()
    np.random.seed(SEED)
    FINAL_EXP_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    env = collect_runtime_environment()
    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    locked = create_locked_split(df, seed=SEED)
    X_dev, y_dev = locked["X_dev"], locked["y_dev"]
    cv_outer = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)

    models_10 = get_primary_10_models(seed=SEED)
    oof_targets = {
        "LogisticRegression (C=0.3, P12)",
        "DecisionTree (tuned Nested-CV)",
        "RandomForest (tuned Nested-CV)",
        "GradientBoosting (tuned Nested-CV)",
        "MLPClassifier ((32,) ReLU, ES)",
    }

    print(f"Menjalankan 5-fold CV pada Development Set (n={len(X_dev)}, pos={int(y_dev.sum())}) untuk 10 model...", flush=True)
    df_folds, df_sum, oof_probs = evaluate_models_cv(
        models_dict=models_10,
        X_dev=X_dev,
        y_dev=y_dev,
        cv=cv_outer,
        threshold=THRESHOLD_DEFAULT,
        collect_oof_for=oof_targets,
    )

    df_sum.to_csv(FINAL_EXP_DIR / "cv_10_models_summary.csv", index=False)
    df_folds.to_csv(FINAL_EXP_DIR / "cv_10_models_per_fold.csv", index=False)

    # Verifikasi konsistensi terhadap eksperimen original (toleransi numerik < 1e-6)
    orig_cv_path = ORIGINAL_EXP_DIR / "01_uas_cv_all_models_summary.csv"
    max_ap_diff = None
    if orig_cv_path.is_file():
        orig_df = pd.read_csv(orig_cv_path).set_index("model")
        cur_df = df_sum.set_index("model")
        diffs = np.abs(orig_df["mean_cv_ap"] - cur_df.loc[orig_df.index, "mean_cv_ap"])
        max_ap_diff = float(diffs.max())
        print(f"Rekonsiliasi vs experiments/original CV AP max diff = {max_ap_diff:.3e}", flush=True)
        if max_ap_diff > 1e-6:
            raise AssertionError(f"Terdeteksi pergeseran CV AP > 1e-6: {max_ap_diff}")

    # Kalibrasi OOF Development Set
    oof_sum, oof_bins = compute_oof_calibration(y_dev=y_dev, oof_probs_dict=oof_probs, n_bins=10)
    oof_sum.to_csv(FINAL_EXP_DIR / "oof_calibration_summary.csv", index=False)
    oof_bins.to_csv(FINAL_EXP_DIR / "oof_calibration_bins.csv", index=False)
    oof_sum.to_csv(TABLES_DIR / "tabel09_kalibrasi_oof_development.csv", index=False)
    print("\nOOF Calibration Summary (Development Set n=3.539):", flush=True)
    print(oof_sum.to_string(index=False), flush=True)

    # Interpretabilitas koefisien LogisticRegression (C=0.3) di-fit pada Development Set
    lr_pipe = clone(get_base_candidates(seed=SEED)["LogisticRegression (C=0.3, P12)"]).fit(X_dev, y_dev)
    df_coef = extract_logreg_coefficients(lr_pipe)
    df_coef.to_csv(FINAL_EXP_DIR / "logreg_coefficients_dev.csv", index=False)
    df_coef.to_csv(TABLES_DIR / "tabel08_interpretabilitas_koefisien_logreg.csv", index=False)
    print("\nTop 10 LogisticRegression (C=0.3) Non-Zero Numeric/Binary Coefficients on Dev:", flush=True)
    sub_nb = df_coef[df_coef["scale_group"] != "nominal_onehot_indicator"].head(10)
    print(sub_nb[["feature_clean", "scale_group", "beta_log_odds", "odds_ratio_exp_beta"]].to_string(index=False), flush=True)

    meta = {
        "timestamp": env["timestamp_iso"],
        "python": env["python"],
        "scikit_learn": env["packages"]["scikit_learn"],
        "seed": SEED,
        "n_dev": int(len(X_dev)),
        "max_ap_diff_vs_original": max_ap_diff,
        "runtime_sec": float(time.perf_counter() - t0),
    }
    (FINAL_EXP_DIR / "run_cv_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"\nSelesai run_cv.py dalam {meta['runtime_sec']:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
