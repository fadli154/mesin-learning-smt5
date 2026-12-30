"""Pipeline prapemrosesan ColumnTransformer dan validasi anti-leakage 28 fitur Semester 1."""
from __future__ import annotations

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from .config import (
    BINARY_FEATURES,
    BINARY_TARGET_COL,
    EXCLUDED_PAYMENT_FEATURES,
    EXCLUDED_SEM2_FEATURES,
    FEATURES_28,
    NOMINAL_FEATURES,
    NUMERIC_FEATURES,
    TARGET_COL,
)


def validate_feature_columns(X: pd.DataFrame) -> None:
    """Memastikan matriks fitur tepat 28 kolom Semester 1 dan bebas target/fitur terlarang."""
    cols = set(X.columns)
    forbidden = {TARGET_COL, BINARY_TARGET_COL} | set(EXCLUDED_SEM2_FEATURES) | set(EXCLUDED_PAYMENT_FEATURES)
    leaked = sorted(cols.intersection(forbidden))
    if leaked:
        raise ValueError(f"Terdeteksi kolom terlarang/potensi leakage pada fitur: {leaked}")
    if list(X.columns) != FEATURES_28:
        raise ValueError("Daftar atau urutan kolom fitur tidak sesuai dengan skema 28 fitur Semester 1.")


def build_preprocessor() -> ColumnTransformer:
    """Membangun ColumnTransformer (13 numerik, 6 biner, 9 nominal) untuk dipasang di dalam Pipeline."""
    numeric_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
    ])
    binary_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
    ])
    nominal_pipe = Pipeline([
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
    ])
    return ColumnTransformer(
        transformers=[
            ("num", numeric_pipe, NUMERIC_FEATURES),
            ("bin", binary_pipe, BINARY_FEATURES),
            ("nom", nominal_pipe, NOMINAL_FEATURES),
        ],
        remainder="drop",
    )
