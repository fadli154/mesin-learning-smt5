from pathlib import Path
import sys

REPRO_ROOT = Path(__file__).resolve().parents[1]
if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import EXPECTED_LF_SHA256, RAW_DATA_PATH, SEED, TARGET_COL
from src.data_loader import compute_lf_sha256, create_locked_split, load_raw_dataset


def test_raw_checksum_and_dimensions():
    assert RAW_DATA_PATH.is_file()
    assert compute_lf_sha256(RAW_DATA_PATH) == EXPECTED_LF_SHA256
    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    assert df.shape == (4424, 38)
    assert int(df.isna().sum().sum()) == 0
    assert df[TARGET_COL].value_counts().to_dict() == {"Graduate": 2209, "Dropout": 1421, "Enrolled": 794}


def test_target_mapping_and_locked_split():
    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    assert set(df.loc[df[TARGET_COL] == "Dropout", "label_dropout"].unique()) == {1}
    assert set(df.loc[df[TARGET_COL] == "Graduate", "label_dropout"].unique()) == {0}
    assert set(df.loc[df[TARGET_COL] == "Enrolled", "label_dropout"].unique()) == {0}

    locked = create_locked_split(df, seed=SEED)
    assert len(locked["X_dev"]) == 3539
    assert len(locked["X_test"]) == 885
    assert int(locked["y_dev"].sum()) == 1137
    assert int(locked["y_test"].sum()) == 284
    assert set(locked["idx_dev"]).isdisjoint(set(locked["idx_test"]))
