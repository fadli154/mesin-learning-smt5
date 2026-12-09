"""Definisi baseline, kandidat model di dalam Pipeline, dan tuning Decision Tree terkendali."""
from __future__ import annotations

import time
from typing import Any

import pandas as pd
from sklearn.dummy import DummyClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from .config import LOGREG_SELECTED_C, SEED
from .preprocessing import build_preprocessor


def build_pipeline(estimator: Any) -> Pipeline:
    """Membungkus preprocessor dan estimator dalam satu scikit-learn Pipeline."""
    return Pipeline([
        ("preprocessor", build_preprocessor()),
        ("classifier", estimator),
    ])


def get_base_candidates(seed: int = SEED) -> dict[str, Pipeline]:
    """Mengembalikan baseline dan model kandidat di dalam Pipeline untuk perbandingan CV."""
    return {
        "DummyClassifier (prior)": build_pipeline(
            DummyClassifier(strategy="prior", random_state=seed)
        ),
        "LogisticRegression (C=1.0, default)": build_pipeline(
            LogisticRegression(C=1.0, solver="lbfgs", max_iter=2000)
        ),
        f"LogisticRegression (C={LOGREG_SELECTED_C}, P12)": build_pipeline(
            LogisticRegression(C=LOGREG_SELECTED_C, solver="lbfgs", max_iter=2000)
        ),
        "DecisionTree (default)": build_pipeline(
            DecisionTreeClassifier(random_state=seed)
        ),
        "MLPClassifier ((32,) ReLU, ES)": build_pipeline(
            MLPClassifier(
                hidden_layer_sizes=(32,),
                activation="relu",
                solver="adam",
                alpha=0.0001,
                batch_size=200,
                learning_rate_init=0.001,
                max_iter=500,
                shuffle=True,
                early_stopping=True,
                validation_fraction=0.10,
                n_iter_no_change=15,
                tol=1e-4,
                random_state=seed,
            )
        ),
    }


def tune_decision_tree_cv(
    X_dev: pd.DataFrame,
    y_dev: Any,
    cv: StratifiedKFold,
    seed: int = SEED,
) -> tuple[Pipeline, dict[str, Any], pd.DataFrame, float]:
    """Menjalankan GridSearchCV kecil dan terkendali untuk Decision Tree hanya pada Development Set."""
    dt_pipe = build_pipeline(DecisionTreeClassifier(random_state=seed))
    param_grid = {
        "classifier__max_depth": [3, 4, 5, 6, 8, None],
        "classifier__min_samples_leaf": [5, 10, 20, 40],
    }
    search = GridSearchCV(
        estimator=dt_pipe,
        param_grid=param_grid,
        scoring="average_precision",
        cv=cv,
        return_train_score=True,
        n_jobs=1,
    )
    t0 = time.perf_counter()
    search.fit(X_dev, y_dev)
    tuning_sec = time.perf_counter() - t0

    df_cv = pd.DataFrame(search.cv_results_).sort_values("rank_test_score").reset_index(drop=True)
    return search.best_estimator_, dict(search.best_params_), df_cv, float(tuning_sec)


def build_decision_tree_nested_cv(
    seed: int = SEED,
    inner_splits: int = 3,
) -> GridSearchCV:
    """Membangun DecisionTree dengan inner GridSearchCV untuk Nested CV di tiap outer fold."""
    dt_pipe = build_pipeline(DecisionTreeClassifier(random_state=seed))
    param_grid = {
        "classifier__max_depth": [3, 4, 5, 6, 8, None],
        "classifier__min_samples_leaf": [5, 10, 20, 40],
    }
    inner_cv = StratifiedKFold(n_splits=inner_splits, shuffle=True, random_state=seed)
    return GridSearchCV(
        estimator=dt_pipe,
        param_grid=param_grid,
        scoring="average_precision",
        cv=inner_cv,
        refit=True,
        n_jobs=1,
    )
