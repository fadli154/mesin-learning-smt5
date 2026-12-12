"""Mengukur waktu fit dan prediksi secara berulang murni pada Development Set (NOL akses ke Test Set)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
from sklearn.base import clone
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.tree import DecisionTreeClassifier

REPRO_ROOT = Path(__file__).resolve().parents[1]
if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import (
    CV_N_SPLITS,
    FINAL_EXP_DIR,
    RAW_DATA_PATH,
    REPEATED_TIMING_RUNS,
    SEED,
    TABLES_DIR,
)
from src.data_loader import create_locked_split, load_raw_dataset
from src.evaluation import benchmark_repeated_timing_dev_only
from src.models import build_pipeline, get_base_candidates
from src.reporting import collect_runtime_environment


def main() -> None:
    np.random.seed(SEED)
    FINAL_EXP_DIR.mkdir(parents=True, exist_ok=True)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)

    env = collect_runtime_environment()
    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    locked = create_locked_split(df, seed=SEED)
    X_dev, y_dev = locked["X_dev"], locked["y_dev"]
    cv_outer = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)

    # Tentukan hyperparameter refit Dev untuk single-fit DT, RF, GB murni dari Development Set
    dt_best = GridSearchCV(
        build_pipeline(DecisionTreeClassifier(random_state=SEED)),
        {"classifier__max_depth": [3, 4, 5, 6, 8, None], "classifier__min_samples_leaf": [5, 10, 20, 40]},
        scoring="average_precision", cv=cv_outer, refit=True, n_jobs=-1,
    ).fit(X_dev, y_dev).best_estimator_

    rf_best = GridSearchCV(
        build_pipeline(RandomForestClassifier(n_estimators=200, random_state=SEED, n_jobs=1)),
        {"classifier__max_depth": [8, 12, None], "classifier__min_samples_leaf": [2, 5, 10], "classifier__max_features": ["sqrt", 0.3]},
        scoring="average_precision", cv=cv_outer, refit=True, n_jobs=-1,
    ).fit(X_dev, y_dev).best_estimator_

    gb_best = GridSearchCV(
        build_pipeline(GradientBoostingClassifier(random_state=SEED)),
        {"classifier__n_estimators": [100, 200], "classifier__learning_rate": [0.05, 0.1], "classifier__max_depth": [2, 3, 4], "classifier__min_samples_leaf": [5, 15]},
        scoring="average_precision", cv=cv_outer, refit=True, n_jobs=-1,
    ).fit(X_dev, y_dev).best_estimator_

    base = get_base_candidates(seed=SEED)
    timing_models = {
        "DummyClassifier (prior)": base["DummyClassifier (prior)"],
        "LogisticRegression (C=1.0, default)": base["LogisticRegression (C=1.0, default)"],
        "LogisticRegression (C=0.3, P12)": base["LogisticRegression (C=0.3, P12)"],
        "DecisionTree (default)": base["DecisionTree (default)"],
        "DecisionTree (tuned, refit single-fit)": clone(dt_best),
        "RandomForest (default, n=200)": base["RandomForest (default, n=200)"],
        "RandomForest (tuned, refit single-fit)": clone(rf_best),
        "GradientBoosting (default)": base["GradientBoosting (default)"],
        "GradientBoosting (tuned, refit single-fit)": clone(gb_best),
        "MLPClassifier ((32,) ReLU, ES)": base["MLPClassifier ((32,) ReLU, ES)"],
    }

    print(f"Menjalankan Dev-only repeated timing benchmark ({REPEATED_TIMING_RUNS} ulangan, n_jobs=1, NOL X_test)...", flush=True)
    df_timing = benchmark_repeated_timing_dev_only(
        models_dict=timing_models,
        X_dev=X_dev,
        y_dev=y_dev,
        n_repeats=REPEATED_TIMING_RUNS,
        seed=SEED,
    )
    df_timing.to_csv(FINAL_EXP_DIR / "timing_benchmark_dev_only.csv", index=False)
    df_timing.to_csv(TABLES_DIR / "tabel03_benchmark_waktu_komputasi_berulang.csv", index=False)

    meta = {
        "timestamp": env["timestamp_iso"],
        "cpu": env["cpu"],
        "python": env["python"],
        "scikit_learn": env["packages"]["scikit_learn"],
        "protocol": "Stratified 80/20 sub-split INSIDE Development Set (n_fit=2831, n_pred=708, random_state=42), ZERO X_test access",
    }
    (FINAL_EXP_DIR / "timing_benchmark_meta.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(df_timing[["model", "n_fit_dev", "n_pred_dev", "fit_median_sec", "predict_median_sec"]].to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
