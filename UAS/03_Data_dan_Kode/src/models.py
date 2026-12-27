"""Definisi baseline dan seluruh keluarga model dalam Pipeline (protokol utama & harmonized Nested-CV)."""
from __future__ import annotations

from typing import Any

from sklearn.dummy import DummyClassifier
from sklearn.ensemble import GradientBoostingClassifier, RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import GridSearchCV, StratifiedKFold
from sklearn.neural_network import MLPClassifier
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier

from .config import INNER_N_SPLITS, LOGREG_SELECTED_C, SEED
from .preprocessing import build_preprocessor


def build_pipeline(estimator: Any) -> Pipeline:
    """Membungkus preprocessor ColumnTransformer dan estimator ke dalam satu Pipeline."""
    return Pipeline([
        ("preprocessor", build_preprocessor()),
        ("classifier", estimator),
    ])


def get_base_candidates(seed: int = SEED) -> dict[str, Pipeline]:
    """Mengembalikan model non-tuning pada protokol utama."""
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
        "RandomForest (default, n=200)": build_pipeline(
            RandomForestClassifier(n_estimators=200, random_state=seed, n_jobs=1)
        ),
        "GradientBoosting (default)": build_pipeline(
            GradientBoostingClassifier(random_state=seed)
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


def _nested_cv(estimator: Any, param_grid: dict[str, Any], seed: int, inner_splits: int, n_jobs: int = -1) -> GridSearchCV:
    inner_cv = StratifiedKFold(n_splits=inner_splits, shuffle=True, random_state=seed)
    return GridSearchCV(
        estimator=build_pipeline(estimator),
        param_grid=param_grid,
        scoring="average_precision",
        cv=inner_cv,
        refit=True,
        n_jobs=n_jobs,
    )


def build_decision_tree_nested_cv(seed: int = SEED, inner_splits: int = INNER_N_SPLITS) -> GridSearchCV:
    return _nested_cv(
        DecisionTreeClassifier(random_state=seed),
        {"classifier__max_depth": [3, 4, 5, 6, 8, None], "classifier__min_samples_leaf": [5, 10, 20, 40]},
        seed=seed,
        inner_splits=inner_splits,
        n_jobs=1,
    )


def build_random_forest_nested_cv(seed: int = SEED, inner_splits: int = INNER_N_SPLITS, n_jobs: int = -1) -> GridSearchCV:
    return _nested_cv(
        RandomForestClassifier(n_estimators=200, random_state=seed, n_jobs=1),
        {"classifier__max_depth": [8, 12, None], "classifier__min_samples_leaf": [2, 5, 10], "classifier__max_features": ["sqrt", 0.3]},
        seed=seed,
        inner_splits=inner_splits,
        n_jobs=n_jobs,
    )


def build_gradient_boosting_nested_cv(seed: int = SEED, inner_splits: int = INNER_N_SPLITS, n_jobs: int = -1) -> GridSearchCV:
    return _nested_cv(
        GradientBoostingClassifier(random_state=seed),
        {"classifier__n_estimators": [100, 200], "classifier__learning_rate": [0.05, 0.1], "classifier__max_depth": [2, 3, 4], "classifier__min_samples_leaf": [5, 15]},
        seed=seed,
        inner_splits=inner_splits,
        n_jobs=n_jobs,
    )


def get_primary_10_models(seed: int = SEED) -> dict[str, Any]:
    """Mengembalikan tepat 10 konfigurasi model pada eksperimen utama."""
    base = get_base_candidates(seed=seed)
    return {
        "DummyClassifier (prior)": base["DummyClassifier (prior)"],
        "LogisticRegression (C=1.0, default)": base["LogisticRegression (C=1.0, default)"],
        "LogisticRegression (C=0.3, P12)": base["LogisticRegression (C=0.3, P12)"],
        "DecisionTree (default)": base["DecisionTree (default)"],
        "DecisionTree (tuned Nested-CV)": build_decision_tree_nested_cv(seed=seed),
        "RandomForest (default, n=200)": base["RandomForest (default, n=200)"],
        "RandomForest (tuned Nested-CV)": build_random_forest_nested_cv(seed=seed),
        "GradientBoosting (default)": base["GradientBoosting (default)"],
        "GradientBoosting (tuned Nested-CV)": build_gradient_boosting_nested_cv(seed=seed),
        "MLPClassifier ((32,) ReLU, ES)": base["MLPClassifier ((32,) ReLU, ES)"],
    }


def get_harmonized_nested_cv_models(seed: int = SEED, inner_splits: int = INNER_N_SPLITS) -> dict[str, Any]:
    """Seluruh keluarga pembelajar disetarakan melalui 5x3 Nested-CV (tanpa early_stopping internal-val leakage pada MLP)."""
    base = get_base_candidates(seed=seed)
    lr_nested = _nested_cv(
        LogisticRegression(solver="lbfgs", max_iter=2000),
        {"classifier__C": [0.03, 0.1, 0.3, 1.0, 3.0, 10.0]},
        seed=seed,
        inner_splits=inner_splits,
        n_jobs=-1,
    )
    mlp_nested = _nested_cv(
        MLPClassifier(
            activation="relu",
            solver="adam",
            batch_size=200,
            learning_rate_init=0.001,
            max_iter=300,
            shuffle=True,
            early_stopping=False,
            tol=1e-4,
            random_state=seed,
        ),
        {"classifier__hidden_layer_sizes": [(32,), (64,)], "classifier__alpha": [0.0001, 0.001, 0.01, 0.1]},
        seed=seed,
        inner_splits=inner_splits,
        n_jobs=-1,
    )
    return {
        "DummyClassifier (prior)": base["DummyClassifier (prior)"],
        "LogisticRegression (Harmonized Nested-CV)": lr_nested,
        "DecisionTree (Harmonized Nested-CV)": build_decision_tree_nested_cv(seed=seed, inner_splits=inner_splits),
        "RandomForest (Harmonized Nested-CV)": build_random_forest_nested_cv(seed=seed, inner_splits=inner_splits),
        "GradientBoosting (Harmonized Nested-CV)": build_gradient_boosting_nested_cv(seed=seed, inner_splits=inner_splits),
        "MLPClassifier (Harmonized Nested-CV, no-ES)": mlp_nested,
    }
