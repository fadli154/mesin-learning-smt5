"""Unit test daftar 28 fitur, pencegahan leakage, dan ketangguhan ColumnTransformer."""
from pathlib import Path
import sys
import unittest

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import EXCLUDED_PAYMENT_FEATURES, EXCLUDED_SEM2_FEATURES, FEATURES_28, RAW_DATA_PATH, TARGET_COL
from src.data_loader import create_locked_split, load_raw_dataset
from src.preprocessing import build_preprocessor, validate_feature_columns


class TestPreprocessing(unittest.TestCase):
    def setUp(self) -> None:
        df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
        self.split = create_locked_split(df)

    def test_feature_guard_rejects_leakage_columns(self) -> None:
        self.assertEqual(len(FEATURES_28), 28)
        self.assertTrue(set(FEATURES_28).isdisjoint(set(EXCLUDED_SEM2_FEATURES)))
        self.assertTrue(set(FEATURES_28).isdisjoint(set(EXCLUDED_PAYMENT_FEATURES)))
        self.assertNotIn(TARGET_COL, FEATURES_28)

        bad_df = self.split["X_dev"].copy()
        bad_df["Target"] = "Dropout"
        with self.assertRaises(ValueError):
            validate_feature_columns(bad_df)

        bad_df2 = self.split["X_dev"].copy()
        bad_df2["Curricular units 2nd sem (grade)"] = 12.0
        with self.assertRaises(ValueError):
            validate_feature_columns(bad_df2)

    def test_preprocessor_handles_missing_and_unseen_categories(self) -> None:
        prep = build_preprocessor()
        X_tr = self.split["X_dev"]
        X_va = self.split["X_test"].iloc[:10].copy()

        prep.fit(X_tr)
        X_va.iloc[0, 0] = np.nan  # numeric missing
        X_va.loc[X_va.index[1], "Course"] = 999999  # unseen nominal category

        mat = prep.transform(X_va)
        self.assertEqual(mat.shape[0], 10)
        self.assertFalse(np.isnan(mat).any())


if __name__ == "__main__":
    unittest.main()
