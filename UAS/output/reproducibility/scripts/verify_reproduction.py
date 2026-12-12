"""Verifikasi teknis reproduksibilitas UAS (tanpa assertion palsu yang memaksa model mengalahkan baseline)."""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPRO_ROOT = Path(__file__).resolve().parents[1]
if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import (
    BINARY_TARGET_COL,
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
from src.data_loader import compute_lf_sha256, create_locked_split, load_raw_dataset
from src.preprocessing import validate_feature_columns


def verify_all() -> None:
    checks: list[str] = []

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
    personal_markers = ["C:\\fadli", "c:\\fadli", "C:\\Users\\Fadli"]
    for py_file in REPRO_ROOT.rglob("*.py"):
        txt = py_file.read_text(encoding="utf-8")
        for marker in personal_markers:
            assert marker.lower() not in txt.lower(), f"Path absolut pribadi terdeteksi di {py_file}: {marker}"
    checks.append("Pemindaian path pada reproducibility/ bersih dari path absolut pribadi.")

    for idx, msg in enumerate(checks, start=1):
        print(f"[{idx}/{len(checks)}] PASS: {msg}")
    print("VERIFICATION RESULT: TECHNICAL_PASS")


if __name__ == "__main__":
    verify_all()
