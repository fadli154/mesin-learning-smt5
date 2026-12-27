"""Data validation tests (Fase 7)."""
from __future__ import annotations

import pytest

from student_dropout_ml.config import EXPECTED_LF_SHA256, RAW_DATA_PATH, TARGET_COL
from student_dropout_ml.data import audit_dataset_quality, compute_lf_sha256, load_raw_dataset
from student_dropout_ml.validation import validate_raw_schema


def test_raw_dataset_exists_and_checksum_matches():
    assert RAW_DATA_PATH.is_file(), f"Run scripts/download_data.py first: {RAW_DATA_PATH}"
    assert compute_lf_sha256(RAW_DATA_PATH) == EXPECTED_LF_SHA256


def test_raw_schema_dimensions_and_quality():
    df = load_raw_dataset(verify_hash=True)
    validate_raw_schema(df)
    audit = audit_dataset_quality(df)
    assert audit["n_rows"] == 4424
    assert audit["n_cols_raw"] == 37
    assert audit["missing_total"] == 0
    assert audit["exact_duplicate_rows"] == 0
    assert set(df[TARGET_COL].unique()) == {"Dropout", "Enrolled", "Graduate"}
    assert audit["binary_dropout_count"] == 1421
