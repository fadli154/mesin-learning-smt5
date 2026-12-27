"""Schema validation, anti-leakage guards, and split integrity checks."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .config import (
    BINARY_TARGET_COL,
    EXCLUDED_PAYMENT_FEATURES,
    EXCLUDED_SEM2_FEATURES,
    FEATURES_28,
    TARGET_COL,
)


def validate_feature_columns(X: pd.DataFrame) -> None:
    """Assert feature matrix contains exactly the 28 first-semester columns with zero leakage columns."""
    cols = set(X.columns)
    forbidden = {TARGET_COL, BINARY_TARGET_COL} | set(EXCLUDED_SEM2_FEATURES) | set(EXCLUDED_PAYMENT_FEATURES)
    leaked = sorted(cols.intersection(forbidden))
    if leaked:
        raise ValueError(f"Forbidden/leakage columns detected in feature matrix: {leaked}")
    if list(X.columns) != FEATURES_28:
        raise ValueError("Feature column list or order does not match FEATURES_28 schema.")


def validate_raw_schema(df: pd.DataFrame) -> None:
    """Validate raw dataframe contains all required columns and valid target labels."""
    expected_raw = set(FEATURES_28) | set(EXCLUDED_SEM2_FEATURES) | set(EXCLUDED_PAYMENT_FEATURES) | {TARGET_COL}
    missing = sorted(expected_raw - set(df.columns))
    if missing:
        raise ValueError(f"Missing required columns in raw dataset: {missing}")
    valid_targets = {"Dropout", "Enrolled", "Graduate"}
    actual_targets = set(df[TARGET_COL].dropna().unique())
    if not actual_targets.issubset(valid_targets):
        raise ValueError(f"Unexpected target labels: {actual_targets - valid_targets}")


def validate_split_disjoint(idx_a: np.ndarray, idx_b: np.ndarray) -> None:
    """Verify two index arrays have zero overlapping observations."""
    overlap = np.intersect1d(idx_a, idx_b)
    if len(overlap) > 0:
        raise ValueError(f"Split overlap detected: {len(overlap)} shared indices.")
