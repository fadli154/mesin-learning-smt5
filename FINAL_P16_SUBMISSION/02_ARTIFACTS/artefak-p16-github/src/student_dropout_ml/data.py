"""Dataset acquisition, SHA-256 verification, quality auditing, and locked stratified split."""
from __future__ import annotations

import hashlib
import io
import urllib.request
import zipfile
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from .config import (
    BINARY_TARGET_COL,
    EXPECTED_LF_SHA256,
    FEATURES_28,
    RAW_DATA_PATH,
    SEED,
    TARGET_COL,
    TEST_SIZE,
    UCI_ZIP_URL,
)


def compute_lf_sha256(path: Path) -> str:
    """Compute SHA-256 after normalizing CRLF -> LF for OS-independent verification."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def download_dataset(dest: Path | None = None, local_mirror: Path | None = None) -> Path:
    """Download official UCI #697 dataset (or verify local mirror) and validate LF SHA-256."""
    target = (dest or RAW_DATA_PATH).resolve()
    target.parent.mkdir(parents=True, exist_ok=True)

    if target.is_file() and compute_lf_sha256(target) == EXPECTED_LF_SHA256:
        return target

    if local_mirror and local_mirror.is_file() and compute_lf_sha256(local_mirror) == EXPECTED_LF_SHA256:
        target.write_bytes(local_mirror.read_bytes())
        return target

    with urllib.request.urlopen(UCI_ZIP_URL, timeout=60) as resp:
        zbytes = resp.read()
    with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
        csv_name = next(n for n in zf.namelist() if n.lower().endswith(".csv"))
        raw_bytes = zf.read(csv_name)

    actual = hashlib.sha256(raw_bytes.replace(b"\r\n", b"\n")).hexdigest()
    if actual != EXPECTED_LF_SHA256:
        raise ValueError(f"Downloaded dataset SHA-256 mismatch: {actual} != {EXPECTED_LF_SHA256}")
    target.write_bytes(raw_bytes)
    return target


def load_raw_dataset(path: Path | None = None, verify_hash: bool = True) -> pd.DataFrame:
    """Load raw UCI #697 CSV read-only, validate SHA-256, and attach binary dropout label."""
    data_path = (path or RAW_DATA_PATH).resolve()
    if not data_path.is_file():
        raise FileNotFoundError(
            f"Raw dataset not found at {data_path}. Run 'python scripts/download_data.py' first."
        )
    if verify_hash:
        actual = compute_lf_sha256(data_path)
        if actual != EXPECTED_LF_SHA256:
            raise ValueError(f"SHA-256 LF mismatch: {actual} != {EXPECTED_LF_SHA256}")

    df = pd.read_csv(data_path, sep=";", encoding="utf-8-sig")
    df.columns = [c.strip().replace("\t", "") for c in df.columns]
    if "Daytime/evening attendance" not in df.columns:
        df = df.rename(
            columns={c: "Daytime/evening attendance" for c in df.columns if c.startswith("Daytime/evening attendance")}
        )
    df[BINARY_TARGET_COL] = (df[TARGET_COL] == "Dropout").astype(int)
    return df


def audit_dataset_quality(df: pd.DataFrame) -> dict[str, Any]:
    """Programmatic data quality audit: dimensions, missing, duplicates, target distribution, outliers."""
    raw_cols = [c for c in df.columns if c != BINARY_TARGET_COL]
    target_counts = df[TARGET_COL].value_counts().to_dict()
    macro_combos = int(df.groupby(["Unemployment rate", "Inflation rate", "GDP"]).ngroups)
    num_df = df[raw_cols].select_dtypes(include=[np.number])
    iqr_outlier_cols = {}
    for col in num_df.columns:
        q1, q3 = num_df[col].quantile(0.25), num_df[col].quantile(0.75)
        iqr = q3 - q1
        if iqr > 0:
            n_out = int(((num_df[col] < q1 - 1.5 * iqr) | (num_df[col] > q3 + 1.5 * iqr)).sum())
            if n_out > 0:
                iqr_outlier_cols[col] = n_out
    return {
        "n_rows": int(df.shape[0]),
        "n_cols_raw": len(raw_cols),
        "missing_total": int(df[raw_cols].isna().sum().sum()),
        "exact_duplicate_rows": int(df[raw_cols].duplicated().sum()),
        "feature_28_duplicate_rows": int(df[FEATURES_28].duplicated().sum()),
        "target_counts": {str(k): int(v) for k, v in target_counts.items()},
        "binary_dropout_count": int((df[BINARY_TARGET_COL] == 1).sum()),
        "binary_non_dropout_count": int((df[BINARY_TARGET_COL] == 0).sum()),
        "binary_dropout_rate": float(df[BINARY_TARGET_COL].mean()),
        "unique_macro_combinations": macro_combos,
        "iqr_outlier_counts": iqr_outlier_cols,
    }


def create_locked_split(
    df: pd.DataFrame,
    test_size: float = TEST_SIZE,
    seed: int = SEED,
) -> dict[str, Any]:
    """Create locked 80/20 split stratified on original 3-class Target (Dev=3,539; Historical Test=885)."""
    idx_all = np.arange(len(df))
    idx_dev, idx_test = train_test_split(
        idx_all,
        test_size=test_size,
        stratify=df[TARGET_COL],
        random_state=seed,
    )
    df_dev = df.iloc[idx_dev].reset_index(drop=True)
    df_test = df.iloc[idx_test].reset_index(drop=True)
    return {
        "idx_dev": idx_dev,
        "idx_test": idx_test,
        "df_dev": df_dev,
        "df_test": df_test,
        "X_dev": df_dev[FEATURES_28].copy(),
        "y_dev": df_dev[BINARY_TARGET_COL].to_numpy(dtype=int),
        "X_test": df_test[FEATURES_28].copy(),
        "y_test": df_test[BINARY_TARGET_COL].to_numpy(dtype=int),
    }


def create_no_enrolled_split(
    df: pd.DataFrame,
    test_size: float = TEST_SIZE,
    seed: int = SEED,
) -> dict[str, Any]:
    """Filter out Enrolled separately within locked Dev/Test partitions for sensitivity analysis."""
    locked = create_locked_split(df, test_size=test_size, seed=seed)
    mask_dev = (locked["df_dev"][TARGET_COL] != "Enrolled").to_numpy()
    mask_test = (locked["df_test"][TARGET_COL] != "Enrolled").to_numpy()
    df_dev = locked["df_dev"].loc[mask_dev].reset_index(drop=True)
    df_test = locked["df_test"].loc[mask_test].reset_index(drop=True)
    return {
        "idx_dev": locked["idx_dev"][mask_dev],
        "idx_test": locked["idx_test"][mask_test],
        "df_dev": df_dev,
        "df_test": df_test,
        "X_dev": df_dev[FEATURES_28].copy(),
        "y_dev": df_dev[BINARY_TARGET_COL].to_numpy(dtype=int),
        "X_test": df_test[FEATURES_28].copy(),
        "y_test": df_test[BINARY_TARGET_COL].to_numpy(dtype=int),
    }
