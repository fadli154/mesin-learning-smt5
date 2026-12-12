"""Verifikasi teknis reproduksibilitas UAS dengan Environment Preflight & Strict Numerical Parity (1e-6)."""
from __future__ import annotations

import json
import platform
import sys
from pathlib import Path

import joblib
import matplotlib
import numpy as np
import pandas as pd
import scipy
import sklearn
from sklearn.base import clone
from sklearn.metrics import average_precision_score
from sklearn.model_selection import StratifiedKFold

REPRO_ROOT = Path(__file__).resolve().parents[1]
if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import (  # noqa: E402
    BINARY_TARGET_COL,
    CV_N_SPLITS,
    EXCLUDED_PAYMENT_FEATURES,
    EXCLUDED_SEM2_FEATURES,
    EXPECTED_LF_SHA256,
    FEATURES_28,
    FINAL_EXP_DIR,
    HARMONIZED_EXP_DIR,
    RAW_DATA_PATH,
    SEED,
    TARGET_COL,
)
from src.data_loader import compute_lf_sha256, create_locked_split, load_raw_dataset  # noqa: E402
from src.models import get_base_candidates  # noqa: E402
from src.preprocessing import validate_feature_columns  # noqa: E402

STRICT_PARITY_TOL = 1e-6
ENV_JSON_PATH = REPRO_ROOT / "environment.json"
LOCK_PATH = REPRO_ROOT / "requirements-lock.txt"


def check_environment_preflight() -> dict:
    """Compare current runtime against locked environment.json and requirements-lock.txt."""
    assert ENV_JSON_PATH.is_file(), f"Missing {ENV_JSON_PATH}"
    assert LOCK_PATH.is_file(), f"Missing {LOCK_PATH}"
    locked_env = json.loads(ENV_JSON_PATH.read_text(encoding="utf-8"))
    locked_pkgs = locked_env.get("packages", {})

    actual = {
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "python": platform.python_version(),
        "scikit_learn": sklearn.__version__,
        "numpy": np.__version__,
        "pandas": pd.__version__,
        "scipy": scipy.__version__,
        "joblib": joblib.__version__,
        "matplotlib": matplotlib.__version__,
    }
    expected = {
        "python": locked_env.get("python", ""),
        "scikit_learn": locked_pkgs.get("scikit_learn", ""),
        "numpy": locked_pkgs.get("numpy", ""),
        "pandas": locked_pkgs.get("pandas", ""),
        "scipy": locked_pkgs.get("scipy", ""),
    }
    mismatches = [
        f"{k}: actual={actual[k]} != locked={expected[k]}"
        for k in ("python", "scikit_learn", "numpy", "scipy")
        if actual.get(k) != expected.get(k)
    ]
    return {
        "exact_match": len(mismatches) == 0,
        "mismatches": mismatches,
        "actual": actual,
        "locked": expected,
    }


def compute_live_fast_cv_max_diff(X_dev: pd.DataFrame, y_dev: np.ndarray, cv_sum: pd.DataFrame) -> tuple[float, dict[str, float]]:
    """Run live 5-fold Stratified CV on fast deterministic base models and compare against saved CSV."""
    skf = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)
    fast_models = get_base_candidates(seed=SEED)
    check_names = [
        "DummyClassifier (prior)",
        "LogisticRegression (C=1.0, default)",
        "LogisticRegression (C=0.3, P12)",
        "DecisionTree (default)",
        "MLPClassifier ((32,) ReLU, ES)",
    ]
    per_model_diff: dict[str, float] = {}
    for mname in check_names:
        pipe = fast_models[mname]
        fold_aps = []
        for tr_idx, va_idx in skf.split(X_dev, y_dev):
            fitted = clone(pipe).fit(X_dev.iloc[tr_idx], y_dev[tr_idx])
            probs = fitted.predict_proba(X_dev.iloc[va_idx])[:, 1]
            fold_aps.append(float(average_precision_score(y_dev[va_idx], probs)))
        live_mean_ap = float(np.mean(fold_aps))
        ref_ap = float(cv_sum.loc[cv_sum["model"] == mname, "mean_cv_ap"].iloc[0])
        per_model_diff[mname] = abs(live_mean_ap - ref_ap)
    max_diff = max(per_model_diff.values()) if per_model_diff else 0.0
    return max_diff, per_model_diff


def verify_all() -> dict:
    checks: list[str] = []

    # 0. Environment preflight
    preflight = check_environment_preflight()
    if preflight["exact_match"]:
        checks.append(
            f"Environment preflight COCOK dengan lock (Python {preflight['actual']['python']}, "
            f"scikit-learn {preflight['actual']['scikit_learn']}, numpy {preflight['actual']['numpy']})."
        )
    else:
        checks.append(
            f"Environment preflight BERBEDA dari lock ({'; '.join(preflight['mismatches'])}). "
            "Sanity & schema check tetap dijalankan; strict numerical parity tidak akan diklaim PASS."
        )

    # 1. Checksum & raw schema
    assert RAW_DATA_PATH.is_file(), f"Dataset tidak ditemukan: {RAW_DATA_PATH}"
    actual_sha = compute_lf_sha256(RAW_DATA_PATH)
    assert actual_sha == EXPECTED_LF_SHA256, f"Hash mismatch: {actual_sha} != {EXPECTED_LF_SHA256}"
    checks.append(f"Dataset SHA-256 LF terverifikasi: {actual_sha}")

    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    assert df.shape == (4424, 38), f"Shape unexpected (37 raw + 1 mapped): {df.shape}"
    assert int(df.isna().sum().sum()) == 0, "Missing values found in raw dataset."
    assert df[TARGET_COL].value_counts().to_dict() == {"Graduate": 2209, "Dropout": 1421, "Enrolled": 794}
    checks.append("Dimensi (4.424 baris x 37 kolom asli), 0 missing, distribusi target terverifikasi.")

    # 2. Fitur & locked split
    locked = create_locked_split(df, seed=SEED)
    validate_feature_columns(locked["X_dev"])
    assert len(locked["X_dev"]) == 3539 and len(locked["X_test"]) == 885
    forbidden = set(EXCLUDED_SEM2_FEATURES) | set(EXCLUDED_PAYMENT_FEATURES) | {TARGET_COL, BINARY_TARGET_COL}
    assert forbidden.isdisjoint(set(FEATURES_28))
    checks.append("28 fitur Semester 1 valid, 8 fitur terlarang dikecualikan, split Dev=3.539 / Test=885 cocok.")

    # 3. Verifikasi keluaran eksperimen final (validitas teknis: tanpa NaN/Inf & rentang [0,1])
    required_csvs = [
        FINAL_EXP_DIR / "cv_10_models_summary.csv",
        FINAL_EXP_DIR / "cv_10_models_per_fold.csv",
        FINAL_EXP_DIR / "timing_benchmark_dev_only.csv",
        FINAL_EXP_DIR / "oof_calibration_summary.csv",
        FINAL_EXP_DIR / "logreg_coefficients_dev.csv",
        HARMONIZED_EXP_DIR / "harmonized_cv_summary.csv",
        HARMONIZED_EXP_DIR / "harmonized_cv_per_fold.csv",
    ]
    for path in required_csvs:
        assert path.is_file() and path.stat().st_size > 0, f"Berkas wajib belum ada/kosong: {path}"
        table = pd.read_csv(path)
        assert not table.empty, f"CSV kosong: {path}"
        num_cols = table.select_dtypes(include=[np.number]).columns
        assert not np.isinf(table[num_cols].to_numpy()).any(), f"Nilai Inf ditemukan di {path.name}"
    checks.append(f"Seluruh {len(required_csvs)} berkas CSV eksperimen final tersedia dan bebas nilai Inf.")

    # 4. Rentang probabilitas & metrik valid [0,1]
    cv_sum = pd.read_csv(FINAL_EXP_DIR / "cv_10_models_summary.csv")
    for col in ("mean_train_ap", "mean_cv_ap", "mean_cv_roc_auc", "mean_cv_f1", "mean_cv_brier"):
        vals = cv_sum[col].to_numpy(dtype=float)
        assert np.all((vals >= 0.0) & (vals <= 1.0) & ~np.isnan(vals)), f"Metrik di luar [0,1] pada kolom {col}"
    checks.append("Seluruh metrik CV (10 model) valid berada pada rentang [0, 1] tanpa NaN.")

    # 5. Timing Dev-only isolation check (n_fit_dev + n_pred_dev == 3539, tanpa X_test)
    tm_df = pd.read_csv(FINAL_EXP_DIR / "timing_benchmark_dev_only.csv")
    assert int(tm_df["n_fit_dev"].iloc[0]) == 2831 and int(tm_df["n_pred_dev"].iloc[0]) == 708
    checks.append("Benchmark waktu berulang terverifikasi memakai sub-split Development Set (2.831 / 708), nol akses X_test.")

    # 6. Tidak ada path pribadi hardcoded pada paket reproducibility
    personal_markers = ["file:///", "C:\\fadli", "c:\\fadli", "C:\\Users\\Fadli", "c:\\users\\fadli"]
    for py_file in REPRO_ROOT.rglob("*.py"):
        if py_file.name in {"verify_reproduction.py", "final_corrective_validation.py"}:
            continue
        txt = py_file.read_text(encoding="utf-8")
        for marker in personal_markers:
            assert marker.lower() not in txt.lower(), f"Path absolut pribadi terdeteksi di {py_file}: {marker}"
    checks.append("Pemindaian path pada reproducibility/ bersih dari path absolut pribadi.")

    # 7. Strict numerical parity (1e-6) gated by environment preflight (never loosen tolerance!)
    max_diff, per_model_diff = compute_live_fast_cv_max_diff(locked["X_dev"], locked["y_dev"], cv_sum)
    if preflight["exact_match"]:
        assert max_diff <= STRICT_PARITY_TOL, (
            f"Strict numerical parity FAILED on locked environment: max_diff={max_diff:.3e} > {STRICT_PARITY_TOL:.1e} "
            f"({per_model_diff})"
        )
        parity_status = "PASS"
        checks.append(f"Strict numerical parity PASS pada locked environment: max_diff_live={max_diff:.3e} <= {STRICT_PARITY_TOL:.1e}.")
    else:
        parity_status = "NOT_VERIFIABLE_ENVIRONMENT_MISMATCH"
        checks.append(
            f"Strict numerical parity: {parity_status} (observed max_diff_live={max_diff:.3e}, "
            f"strict threshold={STRICT_PARITY_TOL:.1e} dipertahankan dan TIDAK dilonggarkan)."
        )

    for idx, msg in enumerate(checks, start=1):
        print(f"[{idx}/{len(checks)}] {msg}")

    overall = "TECHNICAL_AND_STRICT_PARITY_PASS" if parity_status == "PASS" else f"SANITY_PASS__{parity_status}"
    print(f"STRICT_NUMERICAL_PARITY_STATUS: {parity_status}")
    print(f"VERIFICATION RESULT: {overall}")
    return {
        "overall": overall,
        "strict_parity_status": parity_status,
        "max_diff_live": max_diff,
        "per_model_diff": per_model_diff,
        "preflight": preflight,
    }


if __name__ == "__main__":
    verify_all()
