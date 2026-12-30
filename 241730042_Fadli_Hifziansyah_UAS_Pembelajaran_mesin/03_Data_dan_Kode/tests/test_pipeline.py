from pathlib import Path
import sys
import numpy as np
from sklearn.base import clone

REPRO_ROOT = Path(__file__).resolve().parents[1]
if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import RAW_DATA_PATH, SEED
from src.data_loader import create_locked_split, load_raw_dataset
from src.evaluation import (
    benchmark_repeated_timing_dev_only,
    compute_binary_metrics,
    manual_verify_confusion_metrics,
    wilson_interval,
)
from src.models import get_base_candidates


def test_pipeline_fit_predict_and_metrics():
    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    locked = create_locked_split(df, seed=SEED)
    X_dev, y_dev = locked["X_dev"], locked["y_dev"]

    lr_pipe = clone(get_base_candidates(seed=SEED)["LogisticRegression (C=0.3, P12)"])
    lr_pipe.fit(X_dev.iloc[:800], y_dev[:800])
    Xt = lr_pipe.named_steps["preprocessor"].transform(X_dev.iloc[:10])
    assert Xt.shape[0] == 10 and Xt.shape[1] > 100

    prob = lr_pipe.predict_proba(X_dev.iloc[800:1000])[:, 1]
    assert np.all((prob >= 0.0) & (prob <= 1.0))

    m = compute_binary_metrics(y_dev[800:1000], prob)
    manual = manual_verify_confusion_metrics(m["tp"], m["fp"], m["tn"], m["fn"])
    for k in ("precision", "recall", "specificity", "accuracy", "f1"):
        assert np.isclose(m[k], manual[k], atol=1e-12)


def test_wilson_interval_and_dev_timing():
    lo, hi = wilson_interval(0, 0)
    assert np.isnan(lo) and np.isnan(hi)
    lo2, hi2 = wilson_interval(6, 19)
    assert 0.0 <= lo2 < hi2 <= 1.0

    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    locked = create_locked_split(df, seed=SEED)
    base = get_base_candidates(seed=SEED)
    tm = benchmark_repeated_timing_dev_only(
        {"Dummy": base["DummyClassifier (prior)"]},
        locked["X_dev"],
        locked["y_dev"],
        n_repeats=2,
        seed=SEED,
    )
    assert int(tm["n_fit_dev"].iloc[0]) + int(tm["n_pred_dev"].iloc[0]) == len(locked["X_dev"])
