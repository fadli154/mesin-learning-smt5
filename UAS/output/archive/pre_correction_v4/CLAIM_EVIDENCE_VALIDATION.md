# Validasi Semantik Claim-Evidence Matrix (`CLAIM_EVIDENCE_VALIDATION.md`)

- **Berkas Matriks:** `UAS/output/04_CLAIM_EVIDENCE_MATRIX.csv` (17 klaim)
- **Berkas Manuskrip:** `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.md` (Tabel ditemukan: `[1, 2, 3, 4, 5, 6, 7]`; Gambar ditemukan: `[1, 2, 3, 4, 5]`; Subbagian: `['2.1', '2.2', '2.3', '2.4', '3.1', '3.2', '3.3', '3.4', '3.5']`)
- **Berkas Bukti Unik Valid:** 29 file
- **Path Invalid:** 0
- **Lokasi Artikel (`Article Section` / Tabel / Gambar) Invalid:** 0
- **CSV/JSON Tidak Terbaca:** 0
- **Klaim Memerlukan Review Manual:** 0
- **Status Keseluruhan:** **PASS**

## Rincian Validasi Semantik per Klaim
| Claim ID | Article Section | Path Bukti | Lokasi Artikel (`MD`) | Keterbacaan CSV/JSON | Verifikasi Numerik Programatis | Status |
|---|---|---|---|---|---|---|
| `CLM-01` | `Abstrak & 2.1` | VALID (3 file) | VALID | dataset-asli.csv:4424x37 | `NUMERIC_VERIFIED` (dataset-asli.csv shape=(4424,37), missing=0, dupes=0) | **`VALID`** |
| `CLM-02` | `2.1 & Tabel 1` | VALID (2 file) | VALID | Non-CSV | `NUMERIC_VERIFIED` (Target counts Graduate=2209, Dropout=1421, Enrolled=794) | **`VALID`** |
| `CLM-03` | `2.2 & Tabel 1` | VALID (3 file) | VALID | Non-CSV | `NUMERIC_VERIFIED` (tabel08 coefficients rows=228 verified) | **`VALID`** |
| `CLM-04` | `2.3` | VALID (3 file) | VALID | Non-CSV | `NUMERIC_VERIFIED` (Historical held-out n=885 exact sum tp+fp+tn+fn) | **`VALID`** |
| `CLM-05` | `3.1 & Tabel 2` | VALID (2 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; cv_10_models_summary.csv:10x19 | `NUMERIC_VERIFIED` (Dummy CV AP=0.3213, Brier=0.2181) | **`VALID`** |
| `CLM-06` | `3.1, Tabel 2 & 3` | VALID (3 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; cv_10_models_summary.csv:10x19 | `NUMERIC_VERIFIED` (LogReg C=0.3 AP=0.8219, gap=0.0256) | **`VALID`** |
| `CLM-07` | `3.1 & Tabel 2` | VALID (2 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; tabel02_selisih_berpasangan_per_fold_vs_logreg.csv:10x9 | `NUMERIC_VERIFIED` (DT def=0.5164, Nested-CV=0.7492) | **`VALID`** |
| `CLM-08` | `3.1 & Tabel 2` | VALID (2 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; tabel02_selisih_berpasangan_per_fold_vs_logreg.csv:10x9 | `NUMERIC_VERIFIED` (RF Nested-CV AP=0.8145, SD=0.0107) | **`VALID`** |
| `CLM-09` | `3.1, Tabel 2 & 3` | VALID (3 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; tabel02_selisih_berpasangan_per_fold_vs_logreg.csv:10x9; cv_10_models_per_fold.csv:50x22 | `NUMERIC_VERIFIED` (GB AP=0.8226, diff=0.0008) | **`VALID`** |
| `CLM-10` | `3.1, 3.5 & Tabel 2` | VALID (4 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; harmonized_cv_summary.csv:6x19; mlp_convergence_audit.csv:50x20; mlp_convergence_audit.json:JSON_OK | `NUMERIC_VERIFIED` (MLP ES=0.7939 (EARLY_STOPPING_TRIGGERED), no-ES=0.7898, warnings 120 inner + 5 outer = 125) | **`VALID`** |
| `CLM-11` | `3.1 & Tabel 3` | VALID (3 file) | VALID | tabel03_benchmark_waktu_komputasi_berulang.csv:10x11; timing_benchmark_dev_only.csv:10x11; timing_benchmark_meta.json:JSON_OK | `NUMERIC_VERIFIED` (Dev-only fit LR=0.1238s, GB=2.7504s) | **`VALID`** |
| `CLM-12` | `3.1 & Gambar 5` | VALID (4 file) | VALID | tabel09_kalibrasi_oof_development.csv:5x8; tabel08_interpretabilitas_koefisien_logreg.csv:228x9; oof_calibration_summary.csv:5x8 | `NUMERIC_VERIFIED` (OOF Slope LR=0.9817, GB ECE=0.0121, Top coef=-2.3337) | **`VALID`** |
| `CLM-13` | `2.3 & Model Selection` | VALID (4 file) | VALID | harmonized_cv_summary.csv:6x19; harmonized_cv_per_fold.csv:30x22 | `NUMERIC_VERIFIED` (Harmonized LogReg AP=0.8216) | **`VALID`** |
| `CLM-14` | `Abstrak, 3.2 & Tabel 4` | VALID (2 file) | VALID | tabel04_evaluasi_test_set_lintas_keluarga.csv:6x19 | `NUMERIC_VERIFIED` (Historic Test LogReg AP=0.8328, AUC=0.8938) | **`VALID`** |
| `CLM-15` | `3.3, Tabel 4 & 5` | VALID (2 file) | VALID | tabel04_evaluasi_test_set_lintas_keluarga.csv:6x19; tabel05_studi_kasus_kesalahan_lintas_keluarga.csv:4x16 | `NUMERIC_VERIFIED` (Case study rows=4 (#801, #535, #117, #38) verified) | **`VALID`** |
| `CLM-16` | `3.4, Tabel 6 & Gambar 4` | VALID (2 file) | VALID | tabel06_audit_subkelompok_wilson_95ci.csv:14x25 | `NUMERIC_VERIFIED` (Scholarship_1 Recall=0.3158 INSUFFICIENT_EVIDENCE verified) | **`VALID`** |
| `CLM-17` | `3.4 & Tabel 7` | VALID (1 file) | VALID | tabel07_sensitivitas_eksploratif_tanpa_enrolled.csv:6x25 | `NUMERIC_VERIFIED` (Sensitivity GB CV AP=0.9173) | **`VALID`** |

*(Catatan: Validasi ini memeriksa keberadaan path bukti, keterbacaan CSV/JSON, kesesuaian label Tabel/Gambar/Subbagian pada manuskrip Markdown aktual, dan konsistensi nilai numerik kunci terhadap keluaran aktual. Interpretasi kausal/akademik tetap menjadi tanggung jawab penulis manusia.)*