"""Pipeline anti-leakage and fit/predict tests (Fase 7)."""
from __future__ import annotations

import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression

from student_dropout_ml.config import EXCLUDED_PAYMENT_FEATURES, EXCLUDED_SEM2_FEATURES, FEATURES_28, SEED
from student_dropout_ml.data import create_locked_split, load_raw_dataset
from student_dropout_ml.models import build_pipeline
from student_dropout_ml.validation import validate_feature_columns


def test_validate_feature_columns_rejects_leakage():
    df = load_raw_dataset(verify_hash=True)
    validate_feature_columns(df[FEATURES_28])
    for bad_col in ["Target", EXCLUDED_SEM2_FEATURES[0], EXCLUDED_PAYMENT_FEATURES[0]]:
        with pytest.raises(ValueError):
            validate_feature_columns(df[FEATURES_28 + [bad_col]])


def test_pipeline_fits_only_on_train_and_outputs_valid_probabilities():
    df = load_raw_dataset(verify_hash=True)
    split = create_locked_split(df, seed=SEED)
    pipe = build_pipeline(LogisticRegression(C=0.3, solver="lbfgs", max_iter=2000))
    pipe.fit(split["X_dev"], split["y_dev"])
    probs = pipe.predict_proba(split["X_test"])[:, 1]
    assert len(probs) == len(split["y_test"])
    assert np.all(np.isfinite(probs))
    assert np.all((probs >= 0.0) & (probs <= 1.0))
    # Verify transformed feature matrix on Development Set has 228 columns
    assert pipe.named_steps["preprocessor"].transform(split["X_dev"].iloc[:5]).shape[1] == 228
