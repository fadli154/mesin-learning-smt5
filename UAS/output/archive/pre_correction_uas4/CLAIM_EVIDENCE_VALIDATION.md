# Validasi Path, Penempatan Seksi/Tabel Manuskrip, dan Asersi Numerik Terstruktur (`CLAIM_EVIDENCE_VALIDATION.md`)

- **Cakupan Pemeriksaan Otomatis:** Keberadaan berkas bukti relatif terhadap `UAS/`, keterbacaan `.csv`/`.json`, keberadaan blok seksi/tabel/gambar pada `Artikel_Ilmiah_UAS_Final.md`, penempatan token angka kunci klaim di dalam blok seksi/tabel yang dirujuk, serta asersi numerik terprogram terhadap seluruh angka klaim pada berkas sumber (`17/17` klaim).
- **Batas Kejujuran Metodologis:** Pemeriksaan ini **bukan** verifikasi semantik bahasa alami menyeluruh; ketepatan penalaran naratif dan kesimpulan ilmiah tetap memerlukan telaah manusia.
- **Berkas Matriks:** `UAS/output/04_CLAIM_EVIDENCE_MATRIX.csv` (17 klaim)
- **Blok Manuskrip Terurai:** `['2.1', '2.2', '2.3', '2.4', '3.1', '3.2', '3.3', '3.4', '3.5', 'Abstrak', 'Gambar 1', 'Gambar 2', 'Gambar 3', 'Gambar 4', 'Gambar 5', 'Tabel 1', 'Tabel 2', 'Tabel 3', 'Tabel 4', 'Tabel 5', 'Tabel 6', 'Tabel 7']`
- **Berkas Bukti Unik Valid:** 29 file (`Path Invalid = 0`)
- **Lokasi Seksi/Tabel Invalid:** 0
- **CSV/JSON Gagal Dibaca:** 0
- **Asersi Angka & Lokasi Gagal:** 0
- **Status Pemeriksaan Terprogram:** **PASS (Programmatic Path, Section Placement & Numeric Assertions)**

## Rincian Pemeriksaan per Klaim
| Claim ID | Article Section | Path Bukti | Blok Lokasi (`MD`) | Struktur Sumber | Asersi Angka & Penempatan Blok | Status |
|---|---|---|---|---|---|---|
| `CLM-01` | `Abstrak & 2.1` | VALID (3 file) | VALID | dataset-asli.csv:4424x37 | `VERIFIED_DATA_AND_LOCATION` (shape=(4424,37), missing=0, dupes=0, LF_SHA256 matched & placed in Abstrak/2.1) | **`PASS`** |
| `CLM-02` | `2.1 & Tabel 1` | VALID (2 file) | VALID | Code/Notebook | `VERIFIED_DATA_AND_LOCATION` (Graduate=2209 (49,93%), Dropout=1421 (32,12%), Enrolled=794 (17,95%) verified in 2.1/Tabel 1) | **`PASS`** |
| `CLM-03` | `2.2 & Tabel 1` | VALID (3 file) | VALID | Code/Notebook | `VERIFIED_DATA_AND_LOCATION` (13 num + 6 bin + 9 nom = 28 -> 228 Dev cols (209 OHE); 6 Sem-2 + 2 payment excluded) | **`PASS`** |
| `CLM-04` | `2.3` | VALID (3 file) | VALID | Code/Notebook | `VERIFIED_DATA_AND_LOCATION` (Dev=3539 (pos=1137, 32,13%), Test=885 (pos=284, 32,09%) verified in 2.3) | **`PASS`** |
| `CLM-05` | `3.1 & Tabel 2` | VALID (2 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; cv_10_models_summary.csv:10x19 | `VERIFIED_DATA_AND_LOCATION` (All 5 Dummy metrics (AP, SD, AUC, F1, Brier) verified in 3.1/Tabel 2) | **`PASS`** |
| `CLM-06` | `3.1, Tabel 2 & 3` | VALID (3 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; cv_10_models_summary.csv:10x19 | `VERIFIED_DATA_AND_LOCATION` (All 9 LogReg C=0,3 metrics + lowest non-dummy gap (+0,0256) verified in 3.1/Tabel 2) | **`PASS`** |
| `CLM-07` | `3.1 & Tabel 2` | VALID (2 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; tabel02_selisih_berpasangan_per_fold_vs_logreg.csv:10x9 | `VERIFIED_DATA_AND_LOCATION` (DT default & Nested-CV metrics + 0/5 wins vs LogReg verified in 3.1/Tabel 2) | **`PASS`** |
| `CLM-08` | `3.1 & Tabel 2` | VALID (2 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; tabel02_selisih_berpasangan_per_fold_vs_logreg.csv:10x9 | `VERIFIED_DATA_AND_LOCATION` (RF Nested-CV AP/SD/AUC/Brier/gap + 1/5 fold wins verified in 3.1/Tabel 2) | **`PASS`** |
| `CLM-09` | `3.1, Tabel 2 & 3` | VALID (3 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; tabel02_selisih_berpasangan_per_fold_vs_logreg.csv:10x9; cv_10_models_per_fold.csv:50x22 | `VERIFIED_DATA_AND_LOCATION` (All 8 GB Nested-CV & paired-fold metrics (2 wins, 3 losses) verified in 3.1/Tabel 2-3) | **`PASS`** |
| `CLM-10` | `3.1, 3.5 & Tabel 2` | VALID (4 file) | VALID | tabel01_perbandingan_5fold_cv_10_model.csv:10x19; harmonized_cv_summary.csv:6x19; mlp_convergence_audit.csv:50x20; mlp_convergence_audit.json:JSON_OK | `VERIFIED_DATA_AND_LOCATION` (MLP ES (24-35 iters, 0 warn) & no-ES (300 iters, 120+5=125 warn) verified in 3.1/3.5/Tabel 2) | **`PASS`** |
| `CLM-11` | `3.1 & Tabel 3` | VALID (3 file) | VALID | tabel03_benchmark_waktu_komputasi_berulang.csv:10x11; timing_benchmark_dev_only.csv:10x11; timing_benchmark_meta.json:JSON_OK | `VERIFIED_DATA_AND_LOCATION` (Dev-only single-fit times & 5,4x / 11,0x / 22,2x ratios verified in 3.1/Tabel 3) | **`PASS`** |
| `CLM-12` | `3.1 & Gambar 5` | VALID (4 file) | VALID | tabel09_kalibrasi_oof_development.csv:5x8; tabel08_interpretabilitas_koefisien_logreg.csv:228x9; oof_calibration_summary.csv:5x8 | `VERIFIED_DATA_AND_LOCATION` (All 8 OOF calibration figures + top log-odds (-2,3337) verified in 3.1/Gambar 5) | **`PASS`** |
| `CLM-13` | `2.3 & Model Selection` | VALID (4 file) | VALID | harmonized_cv_summary.csv:6x19; harmonized_cv_per_fold.csv:30x22 | `VERIFIED_DATA_AND_LOCATION` (Harmonized Nested-CV budgets (6/24/18/24/8) & 4/5 C=0,3 selection verified in 2.3) | **`PASS`** |
| `CLM-14` | `Abstrak, 3.2 & Tabel 4` | VALID (2 file) | VALID | tabel04_evaluasi_test_set_lintas_keluarga.csv:6x19 | `VERIFIED_DATA_AND_LOCATION` (All 11 historical partition metrics & CM counts verified in Abstrak/3.2/Tabel 4) | **`PASS`** |
| `CLM-15` | `3.3, Tabel 4 & 5` | VALID (2 file) | VALID | tabel04_evaluasi_test_set_lintas_keluarga.csv:6x19; tabel05_studi_kasus_kesalahan_lintas_keluarga.csv:4x16 | `VERIFIED_DATA_AND_LOCATION` (All 5 Enrolled FP ratios + all 4 case profiles/probabilities (#801/#535/#117/#38) verified in 3.3/Tabel 4-5) | **`PASS`** |
| `CLM-16` | `3.4, Tabel 6 & Gambar 4` | VALID (2 file) | VALID | tabel06_audit_subkelompok_wilson_95ci.csv:14x25 | `VERIFIED_DATA_AND_LOCATION` (Subgroup counts, Wilson 95% CIs, & INSUFFICIENT_EVIDENCE flags verified in 3.4/Tabel 6) | **`PASS`** |
| `CLM-17` | `3.4 & Tabel 7` | VALID (1 file) | VALID | tabel07_sensitivitas_eksploratif_tanpa_enrolled.csv:6x25 | `VERIFIED_DATA_AND_LOCATION` (Sensitivity n=2904/726, prevalence=39,15%, Dummy=0,3915, & all 5 model APs verified in 3.4/Tabel 7) | **`PASS`** |
