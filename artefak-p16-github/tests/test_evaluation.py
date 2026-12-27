"""Evaluation metric consistency, Wilson CI, and subgroup audit tests (Fase 7)."""
from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression

from student_dropout_ml.config import SEED
from student_dropout_ml.data import create_locked_split, load_raw_dataset
from student_dropout_ml.evaluation import (
    compute_binary_metrics,
    compute_subgroup_wilson_audit,
    manual_verify_confusion_metrics,
    wilson_interval,
)
from student_dropout_ml.models import build_pipeline


def test_binary_metrics_and_manual_confusion_verification():
    y_true = np.array([1, 1, 1, 0, 0, 0, 0, 1])
    y_prob = np.array([0.9, 0.7, 0.4, 0.8, 0.2, 0.1, 0.3, 0.6])
    m = compute_binary_metrics(y_true, y_prob, threshold=0.50)
    chk = manual_verify_confusion_metrics(m["tp"], m["fp"], m["tn"], m["fn"])
    for k, v in chk.items():
        assert abs(m[k] - v) < 1e-12
    assert m["tp"] + m["fp"] + m["tn"] + m["fn"] == len(y_true)


def test_wilson_interval_and_subgroup_audit_bounds():
    lo, hi = wilson_interval(77, 139)
    assert 0.0 <= lo <= (77 / 139) <= hi <= 1.0

    df = load_raw_dataset(verify_hash=True)
    split = create_locked_split(df, seed=SEED)
    pipe = build_pipeline(LogisticRegression(C=0.3, solver="lbfgs", max_iter=2000)).fit(split["X_dev"], split["y_dev"])
    probs = pipe.predict_proba(split["X_test"])[:, 1]
    sub = compute_subgroup_wilson_audit(split["df_test"], split["y_test"], probs)
    assert len(sub) == 11
    assert "INSUFFICIENT_EVIDENCE" in set(sub["evidence_status"])
    assert (sub["recall_ci_lower"] <= sub["recall"]).all()
    assert (sub["recall"] <= sub["recall_ci_upper"]).all()
