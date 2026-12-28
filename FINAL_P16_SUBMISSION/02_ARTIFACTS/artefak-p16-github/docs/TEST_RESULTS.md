# Hasil Pengujian Otomatis dan Eksekusi End-to-End (Pertemuan 16)

Tanggal eksekusi: `2026-12-28` (`UTC 2026-12-27T18:04Z`)  
Run ID eksperimen: `run-20261227T180413Z-f9394374`  
Lingkungan: Windows 11 (AMD64), Python `3.14.5`, `scikit-learn 1.9.1`, `numpy 2.4.4`, `pandas 3.0.6`, `pytest 9.2.0`

## 1. Unit & Integration Testing (`pytest -q`)

| Berkas Uji | Jumlah Test | Status | Cakupan |
|---|---:|---|---|
| `tests/test_config.py` | 10 | `PASS` | Load YAML `configs/default.yaml`, validasi skema & rentang, override konfigurasi, serta 7 skenario manifest ketat (`VERIFIED`, metadata hilang, hash salah, `run_id` tidak cocok, output hilang, config berubah, dataset berubah) |
| `tests/test_data.py` | 2 | `PASS` | Keberadaan dataset mentah, LF SHA-256 UCI `#697`, dimensi 4.424×37, 0 missing, 0 duplikasi |
| `tests/test_splits.py` | 2 | `PASS` | Disjoint split 80/20 (`3.539` / `885`), stratifikasi kelas, split tanpa `Enrolled` |
| `tests/test_pipeline.py` | 2 | `PASS` | Pencegahan kebocoran kolom terlarang & isolasi `ColumnTransformer` dalam `Pipeline` |
| `tests/test_evaluation.py` | 2 | `PASS` | Verifikasi manual matriks kebingungan & batas selang Wilson 95% CI |
| `tests/test_reproducibility.py` | 2 | `PASS` | Konsistensi `SEED = 42` & determinisme probabilitas `LogReg (C=0.3)` (`max_abs_diff = 0.0`) |
| **Total** | **20** | **`20 passed`** | **Seluruh 6 berkas uji lulus (lihat `reports/testing/pytest_report.txt`)** |

## 2. Eksekusi Pipeline Eksperimen & Laporan

| Tahap | Perintah | Durasi Aktual | Status |
|---|---|---:|---|
| 1. Unduh & checksum UCI `#697` | `python scripts/download_data.py` | `< 3 dtk` | `PASS` |
| 2. Eksperimen CV, OOF, Timing, Harmonized Nested-CV | `python scripts/run_experiments.py` | `468,02 dtk` | `PASS` (`experiment_manifest.json` dibuat, `MLP no-ES warnings = 5` outer) |
| 3. Evaluasi historical held-out, error, subgroup, sensitivitas | `python scripts/evaluate.py` | `136,96 dtk` | `PASS` (`run_id = run-20261227T180413Z-f9394374`, `evaluation_manifest.json` + `historical_test_predictions.csv` + `logreg_c03_pipeline.joblib`; catatan: run pra-manifest sebelumnya `116,40 dtk`) |
| 4. Kualitas data, 5 gambar artikel & validasi bukti ketat | `python scripts/generate_reports.py` | `~2 dtk` | `PASS` (`status = VERIFIED`, `14/14` cek manifest eksperimen + evaluasi, `18` CSV, `5` PNG `article_fig01..05.png`) |

## 3. Eksekusi *Fresh-Kernel* 4 Notebook (`nbclient`)

| Notebook | Code Cells | Durasi | Error | Fallback DataFrame |
|---|---:|---:|---:|---:|
| `notebooks/01_data_audit.ipynb` | 4 | `4,26 dtk` | 0 | 0 |
| `notebooks/02_experiment_reproduction.ipynb` | 4 | `2,62 dtk` | 0 | 0 |
| `notebooks/03_error_and_bias_analysis.ipynb` | 4 | `2,25 dtk` | 0 | 0 |
| `notebooks/04_p16_final_review.ipynb` | 4 | `2,25 dtk` | 0 | 0 |

## 4. Pemindaian Quality Gates A–F

- **Status:** `QUALITY_GATES: ALL PASS (A-F)`
- **Temuan:** `34` berkas wajib tersedia, `4/4` notebook lulus tanpa fallback, `5/5` gambar artikel tersedia dan diperiksa visual, `0` path absolut lokal pribadi, `0` API key/rahasia, `0` berkas `LICENSE` prematur, `.gitignore` valid.
