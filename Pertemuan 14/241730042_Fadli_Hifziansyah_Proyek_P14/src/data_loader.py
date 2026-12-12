"""Pemuatan dataset, verifikasi integritas SHA-256, audit data, kamus fitur, dan pembagian data."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from sklearn.model_selection import train_test_split

from .config import (
    BINARY_FEATURES,
    BINARY_TARGET_COL,
    DATA_DICTIONARY_PATH,
    EXCLUDED_PAYMENT_FEATURES,
    EXCLUDED_SEM2_FEATURES,
    EXPECTED_LF_SHA256,
    FEATURES_28,
    NOMINAL_FEATURES,
    NUMERIC_FEATURES,
    RAW_DATA_PATH,
    SEED,
    TARGET_COL,
    TEST_SIZE,
)


def compute_lf_sha256(path: Path) -> str:
    """Menghitung hash SHA-256 setelah menormalkan CRLF ke LF agar konsisten lintas OS."""
    raw_bytes = path.read_bytes()
    return hashlib.sha256(raw_bytes.replace(b"\r\n", b"\n")).hexdigest()


def load_raw_dataset(path: Path | None = None, verify_hash: bool = True) -> pd.DataFrame:
    """Memuat dataset UCI #697 mentah secara read-only dan memetakan target biner."""
    data_path = path or RAW_DATA_PATH
    if not data_path.is_file():
        raise FileNotFoundError(
            f"Dataset mentah tidak ditemukan di {data_path}. Jalankan 'python scripts/download_data.py' lebih dahulu."
        )
    if verify_hash:
        actual_hash = compute_lf_sha256(data_path)
        if actual_hash != EXPECTED_LF_SHA256:
            raise ValueError(
                f"Checksum SHA-256 LF dataset tidak cocok: terukur {actual_hash}, seharusnya {EXPECTED_LF_SHA256}."
            )

    df = pd.read_csv(data_path, sep=";", encoding="utf-8-sig")
    # Normalisasi nama kolom di memori (dataset resmi memiliki tab pada 'Daytime/evening attendance\t')
    df.columns = [col.strip() for col in df.columns]
    df[BINARY_TARGET_COL] = (df[TARGET_COL] == "Dropout").astype(int)
    return df


def audit_dataset_dataframe(df: pd.DataFrame) -> dict[str, Any]:
    """Menjalankan audit kualitas dan struktur unit analisis pada dataset UCI #697."""
    n_rows, n_cols_with_target = int(df.shape[0]), 37
    raw_cols = [c for c in df.columns if c != BINARY_TARGET_COL]
    target_counts = df[TARGET_COL].value_counts().to_dict()
    macro_combos = int(df.groupby(["Unemployment rate", "Inflation rate", "GDP"]).ngroups)

    return {
        "n_rows": n_rows,
        "n_cols_raw": len(raw_cols),
        "expected_cols_raw": n_cols_with_target,
        "missing_total": int(df[raw_cols].isna().sum().sum()),
        "exact_duplicate_rows": int(df[raw_cols].duplicated().sum()),
        "target_counts": {str(k): int(v) for k, v in target_counts.items()},
        "binary_dropout_count": int((df[BINARY_TARGET_COL] == 1).sum()),
        "binary_non_dropout_count": int((df[BINARY_TARGET_COL] == 0).sum()),
        "binary_dropout_rate": float(df[BINARY_TARGET_COL].mean()),
        "enrolled_count": int((df[TARGET_COL] == "Enrolled").sum()),
        "enrolled_rate": float((df[TARGET_COL] == "Enrolled").mean()),
        "unique_macro_cohorts": macro_combos,
        "sem1_enrolled_zero_count": int((df["Curricular units 1st sem (enrolled)"] == 0).sum()),
        "sem1_grade_zero_count": int((df["Curricular units 1st sem (grade)"] == 0).sum()),
        "sem1_approved_gt_enrolled": int((df["Curricular units 1st sem (approved)"] > df["Curricular units 1st sem (enrolled)"]).sum()),
        "application_order_zero_count": int((df["Application order"] == 0).sum()),
    }


COLUMN_DESCRIPTIONS: dict[str, str] = {
    "Marital status": "Status pernikahan mahasiswa saat pendaftaran (kode kategori 1-6).",
    "Application mode": "Jalur atau mekanisme pendaftaran masuk perguruan tinggi (kode kategori).",
    "Application order": "Urutan pilihan program studi oleh pendaftar (0 = pilihan pertama atau khusus; 9 = pilihan terakhir).",
    "Course": "Kode program studi yang diambil mahasiswa.",
    "Daytime/evening attendance": "Waktu kelas kuliah (1 = kelas siang/reguler, 0 = kelas malam).",
    "Previous qualification": "Jenis pendidikan terakhir sebelum mendaftar (kode kategori).",
    "Previous qualification (grade)": "Nilai pendidikan sebelumnya pada skala 0-200.",
    "Nacionality": "Kode kewarganegaraan mahasiswa.",
    "Mother's qualification": "Kode tingkat pendidikan terakhir ibu.",
    "Father's qualification": "Kode tingkat pendidikan terakhir ayah.",
    "Mother's occupation": "Kode kategori pekerjaan ibu.",
    "Father's occupation": "Kode kategori pekerjaan ayah.",
    "Admission grade": "Nilai ujian masuk perguruan tinggi pada skala 0-200.",
    "Displaced": "Status mahasiswa perantau/tinggal jauh dari tempat asal (1 = Ya, 0 = Tidak).",
    "Educational special needs": "Status kebutuhan pendidikan khusus (1 = Ya, 0 = Tidak).",
    "Debtor": "Status mahasiswa memiliki tunggakan pembayaran (1 = Ya, 0 = Tidak).",
    "Tuition fees up to date": "Status pembayaran biaya kuliah tepat waktu (1 = Ya, 0 = Tidak).",
    "Gender": "Jenis kelamin mahasiswa (1 = Laki-laki, 0 = Perempuan).",
    "Scholarship holder": "Status penerima beasiswa (1 = Ya, 0 = Tidak).",
    "Age at enrollment": "Usia mahasiswa saat pendaftaran (tahun).",
    "International": "Status mahasiswa internasional/asing (1 = Ya, 0 = Tidak).",
    "Curricular units 1st sem (credited)": "Jumlah mata kuliah/SKS yang diakui (kredit) pada Semester 1.",
    "Curricular units 1st sem (enrolled)": "Jumlah mata kuliah yang diambil pada Semester 1.",
    "Curricular units 1st sem (evaluations)": "Jumlah sesi penilaian/ujian yang diikuti pada Semester 1.",
    "Curricular units 1st sem (approved)": "Jumlah mata kuliah yang lulus pada Semester 1.",
    "Curricular units 1st sem (grade)": "Nilai rata-rata Semester 1 (skala 0-20 Portugal).",
    "Curricular units 1st sem (without evaluations)": "Jumlah mata kuliah Semester 1 tanpa evaluasi.",
    "Curricular units 2nd sem (credited)": "Jumlah mata kuliah yang diakui pada Semester 2.",
    "Curricular units 2nd sem (enrolled)": "Jumlah mata kuliah yang diambil pada Semester 2.",
    "Curricular units 2nd sem (evaluations)": "Jumlah sesi penilaian/ujian yang diikuti pada Semester 2.",
    "Curricular units 2nd sem (approved)": "Jumlah mata kuliah yang lulus pada Semester 2.",
    "Curricular units 2nd sem (grade)": "Nilai rata-rata Semester 2 (skala 0-20 Portugal).",
    "Curricular units 2nd sem (without evaluations)": "Jumlah mata kuliah Semester 2 tanpa evaluasi.",
    "Unemployment rate": "Tingkat pengangguran makroekonomi (%) yang tercatat pada kombinasi indikator ekonomi baris data.",
    "Inflation rate": "Tingkat inflasi makroekonomi (%) yang tercatat pada kombinasi indikator ekonomi baris data.",
    "GDP": "Pertumbuhan produk domestik bruto / PDB (%) yang tercatat pada kombinasi indikator ekonomi baris data.",
    "Target": "Status akhir akademik mahasiswa (Graduate, Dropout, Enrolled).",
}


def build_data_dictionary(df: pd.DataFrame, save_path: Path | None = None) -> pd.DataFrame:
    """Menyusun kamus data dan audit waktu ketersediaan seluruh 37 kolom asli UCI #697 tanpa urutan palsu pada kolom nominal."""
    rows = []
    for col in [c for c in df.columns if c != BINARY_TARGET_COL]:
        series = df[col]
        raw_note = "Ujung header asli memiliki karakter tab (\\t)" if col == "Daytime/evening attendance" else "Normal"
        mode_vals = series.mode(dropna=True)
        mode_str = str(mode_vals.iloc[0]) if not mode_vals.empty else "NA"

        if col == TARGET_COL:
            avail = "Akhir durasi normal studi"
            var_type = "Target kategorikal nominal (3 kelas)"
            role = "Target asli (dipetakan ke label_dropout)"
            used_status = "Target (bukan fitur)"
            reason = "Kolom target (Dropout=1, Graduate/Enrolled=0); dilarang menjadi fitur."
        elif col in EXCLUDED_SEM2_FEATURES:
            avail = "Akhir Semester 2 (masa depan)"
            var_type = "Numerik (dikeluarkan)"
            role = "Dikeluarkan (temporal leakage)"
            used_status = "Excluded"
            reason = "Belum tersedia pada akhir Semester 1 saat prediksi dini dibuat."
        elif col in EXCLUDED_PAYMENT_FEATURES:
            avail = "Waktu pembaruan administratif tidak terdokumentasi rinci"
            var_type = "Biner kategorikal (dikeluarkan)"
            role = "Dikeluarkan (konservatif leakage)"
            used_status = "Excluded"
            reason = "Mengikuti kebijakan P11-P13 karena waktu status pembayaran tidak tercatat per semester."
        elif col in NUMERIC_FEATURES:
            avail = "Saat pendaftaran atau akhir Semester 1"
            var_type = "Numerik (kontinu/diskrit)"
            role = "Fitur numerik (13 kolom)"
            used_status = "Used"
            reason = "Tersedia hingga akhir Semester 1; diproses dengan SimpleImputer(median) dan StandardScaler dalam Pipeline."
        elif col in BINARY_FEATURES:
            avail = "Saat pendaftaran"
            var_type = "Biner kategorikal {0, 1}"
            role = "Fitur biner (6 kolom)"
            used_status = "Used"
            reason = "Tersedia saat pendaftaran dengan nilai biner {0, 1}; diproses dengan SimpleImputer(most_frequent) tanpa scaling."
        elif col in NOMINAL_FEATURES:
            avail = "Saat pendaftaran"
            var_type = "Kategorikal nominal (kode integer tak berurutan)"
            role = "Fitur kategorikal nominal (9 kolom)"
            used_status = "Used"
            reason = "Kode kategori nominal tanpa makna urutan numerik; diproses dengan SimpleImputer + OneHotEncoder dalam Pipeline."
        else:
            avail = "Tidak dikenal"
            var_type = "Tidak dikenal"
            role = "Audit diperlukan"
            used_status = "Excluded"
            reason = "Kolom di luar skema 28 fitur."

        is_numeric_var = (col in NUMERIC_FEATURES) or (col in EXCLUDED_SEM2_FEATURES)
        if is_numeric_var and pd.api.types.is_numeric_dtype(series):
            min_str = str(series.min())
            max_str = str(series.max())
            mean_str = f"{float(series.mean()):.6f}"
            cats_str = "NA (variabel numerik)"
        else:
            min_str = "NA"
            max_str = "NA"
            mean_str = "NA"
            uniq_sorted = sorted(series.dropna().unique().tolist(), key=lambda v: str(v))
            cats_str = " | ".join(str(v) for v in uniq_sorted)

        rows.append({
            "Feature": col,
            "Variable Type": var_type,
            "Data Type": str(series.dtype),
            "Description": COLUMN_DESCRIPTIONS.get(col, "Kolom dataset UCI #697."),
            "Role": role,
            "Used/Excluded": used_status,
            "Reason": reason,
            "availability_time": avail,
            "raw_header_note": raw_note,
            "n_unique": int(series.nunique(dropna=False)),
            "missing_count": int(series.isna().sum()),
            "min_val": min_str,
            "max_val": max_str,
            "mean_val": mean_str,
            "mode_val": mode_str,
            "categories": cats_str,
        })

    dd_df = pd.DataFrame(rows)
    target = save_path or DATA_DICTIONARY_PATH
    csv_text = dd_df.to_csv(index=False, lineterminator="\n")
    if not target.exists() or target.read_text(encoding="utf-8").replace("\r\n", "\n") != csv_text:
        target.write_text(csv_text, encoding="utf-8")
    return dd_df


def create_locked_split(
    df: pd.DataFrame,
    test_size: float = TEST_SIZE,
    seed: int = SEED,
) -> dict[str, Any]:
    """Membagi dataset menjadi Development (80%, n=3.539) dan Test (20%, n=885) secara konsisten dengan P11-P13."""
    idx_all = np.arange(len(df))
    idx_dev, idx_test = train_test_split(
        idx_all,
        test_size=test_size,
        stratify=df[TARGET_COL],
        random_state=seed,
    )
    df_dev = df.iloc[idx_dev].reset_index(drop=True)
    df_test = df.iloc[idx_test].reset_index(drop=True)

    return {
        "idx_dev": idx_dev,
        "idx_test": idx_test,
        "df_dev": df_dev,
        "df_test": df_test,
        "X_dev": df_dev[FEATURES_28].copy(),
        "y_dev": df_dev[BINARY_TARGET_COL].to_numpy(dtype=int),
        "X_test": df_test[FEATURES_28].copy(),
        "y_test": df_test[BINARY_TARGET_COL].to_numpy(dtype=int),
    }


def create_no_enrolled_split(
    df: pd.DataFrame,
    test_size: float = TEST_SIZE,
    seed: int = SEED,
) -> dict[str, Any]:
    """Menyaring Enrolled secara terpisah di dalam partisi terkunci Dev dan Test agar tidak ada overlap silang."""
    locked = create_locked_split(df, test_size=test_size, seed=seed)
    mask_dev = (locked["df_dev"][TARGET_COL] != "Enrolled").to_numpy()
    mask_test = (locked["df_test"][TARGET_COL] != "Enrolled").to_numpy()

    idx_dev_sub = locked["idx_dev"][mask_dev]
    idx_test_sub = locked["idx_test"][mask_test]
    df_dev = locked["df_dev"].loc[mask_dev].reset_index(drop=True)
    df_test = locked["df_test"].loc[mask_test].reset_index(drop=True)

    return {
        "idx_dev": idx_dev_sub,
        "idx_test": idx_test_sub,
        "df_dev": df_dev,
        "df_test": df_test,
        "X_dev": df_dev[FEATURES_28].copy(),
        "y_dev": df_dev[BINARY_TARGET_COL].to_numpy(dtype=int),
        "X_test": df_test[FEATURES_28].copy(),
        "y_test": df_test[BINARY_TARGET_COL].to_numpy(dtype=int),
    }
