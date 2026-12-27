"""Reproducibility tests: deterministic seed, config integrity, and identical rerun parity (Fase 7)."""
from __future__ import annotations

import numpy as np
import yaml
from sklearn.linear_model import LogisticRegression

from student_dropout_ml.config import CONFIG_PATH, SEED
from student_dropout_ml.data import create_locked_split, load_raw_dataset
from student_dropout_ml.models import build_pipeline


def test_default_yaml_config_matches_seed():
    cfg = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    assert cfg["project"]["seed"] == SEED
    assert cfg["dataset"]["uci_id"] == 697
    assert cfg["split"]["cv_n_splits"] == 5


def test_deterministic_split_and_logreg_predictions():
    df = load_raw_dataset(verify_hash=True)
    s1 = create_locked_split(df, seed=SEED)
    s2 = create_locked_split(df, seed=SEED)
    assert np.array_equal(s1["idx_dev"], s2["idx_dev"])
    assert np.array_equal(s1["idx_test"], s2["idx_test"])

    p1 = build_pipeline(LogisticRegression(C=0.3, solver="lbfgs", max_iter=2000)).fit(s1["X_dev"], s1["y_dev"]).predict_proba(s1["X_test"])[:, 1]
    p2 = build_pipeline(LogisticRegression(C=0.3, solver="lbfgs", max_iter=2000)).fit(s2["X_dev"], s2["y_dev"]).predict_proba(s2["X_test"])[:, 1]
    assert float(np.max(np.abs(p1 - p2))) == 0.0
