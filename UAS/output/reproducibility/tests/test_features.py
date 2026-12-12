from pathlib import Path
import sys
import pytest

REPRO_ROOT = Path(__file__).resolve().parents[1]
if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import (
    BINARY_FEATURES,
    BINARY_TARGET_COL,
    EXCLUDED_PAYMENT_FEATURES,
    EXCLUDED_SEM2_FEATURES,
    FEATURES_28,
    NOMINAL_FEATURES,
    NUMERIC_FEATURES,
    RAW_DATA_PATH,
    SEED,
    TARGET_COL,
)
from src.data_loader import create_locked_split, load_raw_dataset
from src.preprocessing import validate_feature_columns


def test_feature_counts_and_disjoint_sets():
    assert len(NUMERIC_FEATURES) == 13
    assert len(BINARY_FEATURES) == 6
    assert len(NOMINAL_FEATURES) == 9
    assert len(FEATURES_28) == 28
    assert len(set(FEATURES_28)) == 28

    forbidden = set(EXCLUDED_SEM2_FEATURES) | set(EXCLUDED_PAYMENT_FEATURES) | {TARGET_COL, BINARY_TARGET_COL}
    assert forbidden.isdisjoint(set(FEATURES_28))


def test_validate_rejects_forbidden_columns():
    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    locked = create_locked_split(df, seed=SEED)
    validate_feature_columns(locked["X_dev"])

    bad_df = locked["X_dev"].copy()
    bad_df["Curricular units 2nd sem (grade)"] = 0.0
    with pytest.raises(ValueError, match="leakage"):
        validate_feature_columns(bad_df)

    bad_pay = locked["X_dev"].copy()
    bad_pay["Debtor"] = 0
    with pytest.raises(ValueError, match="leakage"):
        validate_feature_columns(bad_pay)
