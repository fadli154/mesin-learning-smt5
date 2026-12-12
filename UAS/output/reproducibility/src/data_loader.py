"""Pemuatan dataset UCI #697, verifikasi checksum SHA-256, dan pembagian partisi terkunci."""
from __future__ import annotations

import hashlib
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
)


def compute_lf_sha256(path: Path) -> str:
    """Menghitung SHA-256 setelah menormalkan CRLF ke LF agar konsisten lintas OS."""
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load_raw_dataset(path: Path | None = None, verify_hash: bool = True) -> pd.DataFrame:
    """Memuat dataset mentah secara read-only, memvalidasi hash, dan memetakan target biner."""
    data_path = (path or RAW_DATA_PATH).resolve()
    if not data_path.is_file():
        raise FileNotFoundError(
            f"Dataset mentah tidak ditemukan di {data_path}. Jalankan 'python scripts/download_data.py' lebih dahulu."
        )
    if verify_hash:
        actual = compute_lf_sha256(data_path)
        if actual != EXPECTED_LF_SHA256:
            raise ValueError(f"SHA-256 LF tidak cocok: terukur {actual}, seharusnya {EXPECTED_LF_SHA256}.")

    df = pd.read_csv(data_path, sep=";", encoding="utf-8-sig")
    df.columns = [col.strip() for col in df.columns]
    df[BINARY_TARGET_COL] = (df[TARGET_COL] == "Dropout").astype(int)
    return df


def audit_dataset_summary(df: pd.DataFrame) -> dict[str, Any]:
    """Menghitung ringkasan audit dataset secara programatis."""
    raw_cols = [c for c in df.columns if c != BINARY_TARGET_COL]
    target_counts = df[TARGET_COL].value_counts().to_dict()
    macro_combos = int(df.groupby(["Unemployment rate", "Inflation rate", "GDP"]).ngroups)
    return {
        "n_rows": int(df.shape[0]),
        "n_cols_raw": len(raw_cols),
        "missing_total": int(df[raw_cols].isna().sum().sum()),
        "exact_duplicate_rows": int(df[raw_cols].duplicated().sum()),
        "target_counts": {str(k): int(v) for k, v in target_counts.items()},
        "binary_dropout_count": int((df[BINARY_TARGET_COL] == 1).sum()),
        "binary_non_dropout_count": int((df[BINARY_TARGET_COL] == 0).sum()),
        "binary_dropout_rate": float(df[BINARY_TARGET_COL].mean()),
        "unique_macro_combinations": macro_combos,
    }


def create_locked_split(
    df: pd.DataFrame,
    test_size: float = TEST_SIZE,
    seed: int = SEED,
) -> dict[str, Any]:
    """Memisahkan Development Set (80%, n=3.539) dan Test Set historis terkunci (20%, n=885)."""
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
    """Menyaring Enrolled secara terpisah pada partisi terkunci Dev/Test untuk analisis sensitivitas."""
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
