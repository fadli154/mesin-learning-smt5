"""Eksperimen harmonisasi 5x3 Nested Cross-Validation di Development Set untuk seluruh 5 keluarga algoritma."""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
from sklearn.model_selection import StratifiedKFold

REPRO_ROOT = Path(__file__).resolve().parents[1]
if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import (
    CV_N_SPLITS,
    HARMONIZED_EXP_DIR,
    INNER_N_SPLITS,
    RAW_DATA_PATH,
    SEED,
    THRESHOLD_DEFAULT,
)
from src.data_loader import create_locked_split, load_raw_dataset
from src.evaluation import evaluate_models_cv
from src.models import get_harmonized_nested_cv_models
from src.reporting import collect_runtime_environment


def main() -> None:
    t0 = time.perf_counter()
    np.random.seed(SEED)
    HARMONIZED_EXP_DIR.mkdir(parents=True, exist_ok=True)

    env = collect_runtime_environment()
    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    locked = create_locked_split(df, seed=SEED)
    X_dev, y_dev = locked["X_dev"], locked["y_dev"]

    cv_outer = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)
    models = get_harmonized_nested_cv_models(seed=SEED, inner_splits=INNER_N_SPLITS)

    print(f"Menjalankan Harmonized 5x3 Nested-CV pada Development Set (n={len(X_dev)})...", flush=True)
    df_folds, df_sum, _ = evaluate_models_cv(
        models_dict=models,
        X_dev=X_dev,
        y_dev=y_dev,
        cv=cv_outer,
        threshold=THRESHOLD_DEFAULT,
    )

    df_sum.to_csv(HARMONIZED_EXP_DIR / "harmonized_cv_summary.csv", index=False)
    df_folds.to_csv(HARMONIZED_EXP_DIR / "harmonized_cv_per_fold.csv", index=False)

    runtime_sec = float(time.perf_counter() - t0)
    meta = {
        "timestamp": env["timestamp_iso"],
        "python": env["python"],
        "scikit_learn": env["packages"]["scikit_learn"],
        "seed": SEED,
        "outer_cv": f"StratifiedKFold(n_splits={CV_N_SPLITS}, shuffle=True, random_state={SEED})",
        "inner_cv": f"StratifiedKFold(n_splits={INNER_N_SPLITS}, shuffle=True, random_state={SEED})",
        "scoring": "average_precision",
        "mlp_early_stopping": False,
        "search_configs_per_model": {
            "DummyClassifier (prior)": 1,
            "LogisticRegression (Harmonized Nested-CV)": 6,
            "DecisionTree (Harmonized Nested-CV)": 24,
            "RandomForest (Harmonized Nested-CV)": 18,
            "GradientBoosting (Harmonized Nested-CV)": 24,
            "MLPClassifier (Harmonized Nested-CV, no-ES)": 8,
        },
        "total_runtime_sec": runtime_sec,
    }
    (HARMONIZED_EXP_DIR / "harmonized_nested_cv_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(df_sum[["model", "mean_train_ap", "mean_cv_ap", "sd_cv_ap", "mean_cv_roc_auc", "mean_cv_brier"]].to_string(index=False), flush=True)
    print(f"\nSelesai run_harmonized_nested_cv.py dalam {runtime_sec:.2f}s.", flush=True)


if __name__ == "__main__":
    main()
