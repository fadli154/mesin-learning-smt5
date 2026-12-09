"""Unit test pipeline model, Nested CV sensitivitas, Wilson CI subgroup, dan integritas notebook."""
import copy
import math
from pathlib import Path
import sys
import unittest

import nbformat
from nbclient import NotebookClient
import numpy as np
from sklearn.model_selection import StratifiedKFold

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import RAW_DATA_PATH, SEED
from src.data_loader import create_locked_split, create_no_enrolled_split, load_raw_dataset
from src.evaluation import (
    compute_binary_metrics,
    evaluate_models_cv,
    evaluate_subgroups,
    manual_verify_confusion_metrics,
    run_enrolled_exclusion_sensitivity,
    wilson_interval,
)
from src.models import build_decision_tree_nested_cv, get_base_candidates


class TestPipelineAndMetrics(unittest.TestCase):
    def setUp(self) -> None:
        self.df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
        self.split = create_locked_split(self.df, seed=SEED)

    def test_pipelines_fit_predict_and_reproducibility(self) -> None:
        X_dev, y_dev = self.split["X_dev"], self.split["y_dev"]
        cands = {
            "Dummy": get_base_candidates(SEED)["DummyClassifier (prior)"],
            "LogReg": get_base_candidates(SEED)["LogisticRegression (C=0.3, P12)"],
            "DT": get_base_candidates(SEED)["DecisionTree (default)"],
        }
        cv = StratifiedKFold(n_splits=3, shuffle=True, random_state=SEED)
        _, sum1 = evaluate_models_cv(cands, X_dev, y_dev, cv=cv)
        _, sum2 = evaluate_models_cv(cands, X_dev, y_dev, cv=cv)
        self.assertEqual(len(sum1), 3)
        self.assertTrue(np.allclose(sum1["mean_cv_ap"], sum2["mean_cv_ap"], atol=1e-12))

    def test_nested_cv_decision_tree_and_fold_config_column(self) -> None:
        X_dev, y_dev = self.split["X_dev"], self.split["y_dev"]
        cands = {
            "DT Nested": build_decision_tree_nested_cv(seed=SEED, inner_splits=2),
        }
        cv = StratifiedKFold(n_splits=2, shuffle=True, random_state=SEED)
        df_folds, df_sum = evaluate_models_cv(cands, X_dev, y_dev, cv=cv)
        for req_col in ["konfigurasi", "inner_cv_scheme", "inner_best_score_ap", "tuning_time_sec", "refit_time_sec"]:
            self.assertIn(req_col, df_folds.columns)
        self.assertEqual(len(df_folds), 2)
        self.assertTrue(df_folds["konfigurasi"].str.contains("NestedCV").all())
        self.assertTrue(df_folds["inner_best_score_ap"].notna().all())
        self.assertTrue((df_folds["tuning_time_sec"] >= 0.0).all())
        self.assertTrue((df_folds["refit_time_sec"] > 0.0).all())
        self.assertGreater(float(df_sum.iloc[0]["mean_cv_ap"]), 0.60)

    def test_manual_confusion_verification_matches_sklearn(self) -> None:
        y_true = np.array([1, 1, 1, 0, 0, 0, 1, 0])
        y_prob = np.array([0.9, 0.8, 0.2, 0.7, 0.1, 0.2, 0.6, 0.4])
        m = compute_binary_metrics(y_true, y_prob, threshold=0.50)
        man = manual_verify_confusion_metrics(m["tp"], m["fp"], m["tn"], m["fn"])
        for key in ["precision", "recall", "specificity", "accuracy", "f1"]:
            self.assertAlmostEqual(man["values"][key], m[key], places=12)

    def test_subgroup_records_wilson_ci_and_screening_status(self) -> None:
        lo_z, hi_z = wilson_interval(0, 0)
        self.assertTrue(math.isnan(lo_z) and math.isnan(hi_z))
        lo_ok, hi_ok = wilson_interval(6, 19)
        self.assertTrue(0.0 <= lo_ok <= 6 / 19 <= hi_ok <= 1.0)

        df_test, y_test = self.split["df_test"], self.split["y_test"]
        rng = np.random.default_rng(SEED)
        y_prob = rng.uniform(0.05, 0.95, size=len(y_test))
        sub = evaluate_subgroups(df_test, y_test, y_prob, threshold=0.50)
        req_cols = [
            "subgroup_name", "subgroup_value", "n_total", "n_positive", "n_negative",
            "TP", "FP", "TN", "FN", "recall", "recall_ci_lower", "recall_ci_upper",
            "fpr", "fpr_ci_lower", "fpr_ci_upper", "precision", "f1", "evidence_status",
        ]
        for col in req_cols:
            self.assertIn(col, sub.columns)
        schol = sub[(sub["subgroup_name"] == "Scholarship holder") & (sub["subgroup_value"].str.startswith("1"))].iloc[0]
        self.assertEqual(int(schol["n_positive"]) + int(schol["n_negative"]), int(schol["n_total"]))
        self.assertLess(int(schol["n_positive"]), 30)
        self.assertEqual(schol["evidence_status"], "INSUFFICIENT_EVIDENCE")
        self.assertTrue(0.0 <= float(schol["recall_ci_lower"]) <= float(schol["recall"]) <= float(schol["recall_ci_upper"]) <= 1.0)
        self.assertIn("SCREENING_OK", set(sub["evidence_status"]))

    def test_sensitivity_no_enrolled_uses_nested_cv_without_overlap(self) -> None:
        locked = create_locked_split(self.df, seed=SEED)
        no_enr = create_no_enrolled_split(self.df, seed=SEED)
        self.assertTrue(set(no_enr["idx_dev"]).issubset(set(locked["idx_dev"])))
        self.assertTrue(set(no_enr["idx_test"]).issubset(set(locked["idx_test"])))
        self.assertTrue(set(no_enr["idx_dev"]).isdisjoint(set(no_enr["idx_test"])))

        df_sens, df_sens_folds = run_enrolled_exclusion_sensitivity(self.df, seed=SEED, inner_splits=2)
        self.assertIn("jenis_analisis", df_sens.columns)
        self.assertTrue(df_sens["jenis_analisis"].str.contains("eksploratif", case=False).all())
        self.assertTrue(df_sens["tanpa_overlap_dev_test_utama"].all())
        self.assertIn("DecisionTree (tuned Nested-CV)", set(df_sens["model"]))
        dt_folds = df_sens_folds[df_sens_folds["model"] == "DecisionTree (tuned Nested-CV)"]
        self.assertEqual(len(dt_folds), 5)
        self.assertTrue(dt_folds["konfigurasi"].str.contains("NestedCV").all())

    def test_eda_notebook_executes_fresh_kernel_cleanly(self) -> None:
        eda_path = PROJECT_ROOT / "notebooks" / "01_exploratory_data_analysis.ipynb"
        nb_orig = nbformat.read(eda_path, as_version=4)
        nbformat.validate(nb_orig)
        nb_copy = copy.deepcopy(nb_orig)
        NotebookClient(nb_copy, timeout=180, kernel_name="python3").execute(cwd=str(eda_path.parent.resolve()))
        code_cells = [c for c in nb_copy.cells if c.cell_type == "code"]
        self.assertEqual([c.execution_count for c in code_cells], list(range(1, len(code_cells) + 1)))
        self.assertEqual([o for c in code_cells for o in c.outputs if o.output_type == "error"], [])


if __name__ == "__main__":
    unittest.main()
