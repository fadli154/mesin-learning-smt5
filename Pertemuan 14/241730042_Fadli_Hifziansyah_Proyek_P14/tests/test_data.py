"""Unit test pemuatan dataset, skema, pemetaan target, dan pembagian data terkunci."""
from pathlib import Path
import sys
import tempfile
import unittest

import numpy as np

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import (
    BINARY_FEATURES,
    BINARY_TARGET_COL,
    EXPECTED_LF_SHA256,
    FEATURES_28,
    NOMINAL_FEATURES,
    NUMERIC_FEATURES,
    RAW_DATA_PATH,
    SEED,
    TARGET_COL,
)
from src.data_loader import audit_dataset_dataframe, build_data_dictionary, compute_lf_sha256, create_locked_split, load_raw_dataset


class TestDataAndSplit(unittest.TestCase):
    def setUp(self) -> None:
        self.df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)

    def test_checksum_and_schema(self) -> None:
        self.assertEqual(compute_lf_sha256(RAW_DATA_PATH), EXPECTED_LF_SHA256)
        audit = audit_dataset_dataframe(self.df)
        self.assertEqual(audit["n_rows"], 4424)
        self.assertEqual(audit["n_cols_raw"], 37)
        self.assertEqual(audit["missing_total"], 0)
        self.assertEqual(audit["exact_duplicate_rows"], 0)
        self.assertIn("Daytime/evening attendance", self.df.columns)

    def test_data_dictionary_no_numeric_minmax_on_categoricals(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            dd = build_data_dictionary(self.df, save_path=Path(tmp_dir) / "data_dictionary.csv")
        self.assertEqual(len(dd), 37)
        for req_col in ["Feature", "Variable Type", "Data Type", "Description", "Role", "Used/Excluded", "Reason", "min_val", "max_val", "mean_val", "mode_val", "categories"]:
            self.assertIn(req_col, dd.columns)
        cat_rows = dd[dd["Feature"].isin(set(NOMINAL_FEATURES) | set(BINARY_FEATURES) | {TARGET_COL})]
        self.assertTrue((cat_rows["min_val"] == "NA").all())
        self.assertTrue((cat_rows["max_val"] == "NA").all())
        self.assertTrue((cat_rows["mean_val"] == "NA").all())
        self.assertTrue((cat_rows["categories"].str.len() > 0).all())
        num_rows = dd[dd["Feature"].isin(NUMERIC_FEATURES)]
        self.assertTrue((num_rows["min_val"] != "NA").all())
        self.assertTrue((num_rows["max_val"] != "NA").all())
        self.assertTrue((num_rows["mean_val"] != "NA").all())

    def test_target_mapping(self) -> None:
        self.assertEqual(set(self.df[BINARY_TARGET_COL].unique()), {0, 1})
        self.assertEqual(int(self.df[BINARY_TARGET_COL].sum()), 1421)
        dropout_mask = self.df[TARGET_COL] == "Dropout"
        self.assertTrue((self.df.loc[dropout_mask, BINARY_TARGET_COL] == 1).all())
        self.assertTrue((self.df.loc[~dropout_mask, BINARY_TARGET_COL] == 0).all())

    def test_locked_split_reproducible_and_disjoint(self) -> None:
        sp1 = create_locked_split(self.df, seed=SEED)
        sp2 = create_locked_split(self.df, seed=SEED)
        self.assertTrue(np.array_equal(sp1["idx_dev"], sp2["idx_dev"]))
        self.assertTrue(np.array_equal(sp1["idx_test"], sp2["idx_test"]))
        self.assertEqual(len(sp1["idx_dev"]), 3539)
        self.assertEqual(len(sp1["idx_test"]), 885)
        self.assertTrue(set(sp1["idx_dev"]).isdisjoint(set(sp1["idx_test"])))
        self.assertEqual(list(sp1["X_dev"].columns), FEATURES_28)


if __name__ == "__main__":
    unittest.main()
