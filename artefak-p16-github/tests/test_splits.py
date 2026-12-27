"""Split disjointness, stratification, and sensitivity split tests (Fase 7)."""
from __future__ import annotations

import numpy as np

from student_dropout_ml.config import SEED, TARGET_COL
from student_dropout_ml.data import create_locked_split, create_no_enrolled_split, load_raw_dataset
from student_dropout_ml.validation import validate_split_disjoint


def test_locked_split_disjoint_and_stratified():
    df = load_raw_dataset(verify_hash=True)
    split = create_locked_split(df, seed=SEED)
    validate_split_disjoint(split["idx_dev"], split["idx_test"])
    assert len(split["X_dev"]) == 3539
    assert len(split["X_test"]) == 885
    assert len(split["X_dev"]) + len(split["X_test"]) == len(df)
    # Stratified dropout prevalence should match within 0.5%
    assert abs(split["y_dev"].mean() - split["y_test"].mean()) < 0.005


def test_no_enrolled_split_excludes_enrolled_cleanly():
    df = load_raw_dataset(verify_hash=True)
    s = create_no_enrolled_split(df, seed=SEED)
    validate_split_disjoint(s["idx_dev"], s["idx_test"])
    assert "Enrolled" not in set(s["df_dev"][TARGET_COL].unique())
    assert "Enrolled" not in set(s["df_test"][TARGET_COL].unique())
    assert len(s["X_dev"]) == 2904
    assert len(s["X_test"]) == 726
