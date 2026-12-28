# Panduan dan Catatan Reproduksibilitas

Dokumen ini mencatat lingkungan eksekusi acuan, waktu jalan aktual, kontrol determinisme, serta batasan reproduksibilitas lintas lingkungan untuk repositori `artefak-p16-github`.

## 1. Lingkungan Eksekusi Terverifikasi

Data berikut dicatat otomatis ke `reports/metrics/reproducibility_summary.json` pada `2026-12-27T17:08:52Z`:

| Komponen | Nilai Aktual |
|---|---|
| Sistem operasi | Windows 11 (AMD64) |
| CPU | 16 logical cores |
| Python | `3.14.5` |
| `numpy` | `2.4.4` |
| `pandas` | `3.0.6` |
| `scipy` | `1.17.1` |
| `scikit-learn` | `1.9.1` |
| `matplotlib` | `3.10.9` |
| `joblib` | `1.6.0` |
| `pytest` | `9.2.0` |
| `SEED` global | `42` (`configs/default.yaml` & `src/student_dropout_ml/config.py`) |
| Dataset LF SHA-256 | `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71` |

## 2. Alur Eksekusi End-to-End dan Durasi Aktual

Seluruh artefak tabel (`17` CSV), grafik (`5` PNG), ringkasan JSON, dan 4 notebook dijalankan dari nol dengan perintah berikut:

| Tahap | Perintah | Durasi Aktual | Status |
|---|---|---:|---|
| 1. Unduh & verifikasi dataset | `python scripts/download_data.py` | `< 3 dtk` | `PASS` (LF SHA-256 cocok) |
| 2. Eksperimen CV, OOF, Timing, Harmonized Nested-CV | `python scripts/run_experiments.py` | `468,02 dtk` (~7,8 mnt) | `PASS` (`run_id = run-20261227T180413Z-f9394374`; run awal 2026-12-27: `477,36 dtk`) |
| 3. Evaluasi historis, error, subgroup Wilson CI, sensitivitas | `python scripts/evaluate.py` | `136,96 dtk` (~2,3 mnt) | `PASS` (`run_id = run-20261227T180413Z-f9394374`, `evaluation_manifest.json`; run awal 2026-12-27: `122,30 dtk`) |
| 4. Ringkasan kualitas data, 5 grafik 300 DPI, JSON | `python scripts/generate_reports.py` | `~2 dtk` | `PASS` |
| 5. Pengujian otomatis (`tests/`) | `pytest -q` | `< 12 dtk` | `PASS` (`20/20`, 6 berkas uji; `reports/testing/pytest_report.txt`) |
| 6. Eksekusi *fresh-kernel* 4 notebook | `nbclient` pada `notebooks/01..04*.ipynb` | `< 20 dtk` | `PASS` (`0` error) |

## 3. Prinsip Tanpa State Tersembunyi dan Tanpa Fallback Manual

- Seluruh parameter eksperimen (`seed=42`, `cv_n_splits=5`, `inner_n_splits=3`, `test_size=0.20`, `threshold_default=0.50`, `C=0.3`) dimuat dan divalidasi langsung dari `configs/default.yaml` oleh `src/student_dropout_ml/config.py::load_config`.
- Setiap eksekusi `scripts/run_experiments.py` menulis `reports/metrics/experiment_manifest.json` (`run_id`, `created_at`, `seed`, `dataset_sha256`, `config_sha256`, `package_versions`, `model_parameters`, dan SHA-256 setiap CSV keluaran). `scripts/generate_reports.py` hanya menulis status `VERIFIED` setelah `validate_evidence_status()` meluluskan 10 pemeriksaan manifest; jika metadata hilang, status otomatis menjadi `NOT VERIFIED` atau `FAILED`.
- Seluruh transformasi data (`SimpleImputer`, `StandardScaler`, `OneHotEncoder`) berada di dalam `sklearn.pipeline.Pipeline`.
- Keempat notebook di `notebooks/` tidak memiliki tabel *fallback* manual; jika CSV hasil eksperimen belum tersedia, notebook melempar `FileNotFoundError` dengan petunjuk perintah skrip yang harus dijalankan.
- Pengujian `tests/test_reproducibility.py` memastikan bahwa dua eksekusi berturut-turut untuk `create_locked_split(df, seed=42)` dan `LogisticRegression(C=0.3)` menghasilkan probabilitas prediksi identik (`max_abs_diff == 0.0`).

## 4. Batasan Reproduksibilitas Lintas Lingkungan

- Pada lingkungan dengan versi `scikit-learn`, `numpy`, BLAS/LAPACK, atau sistem operasi berbeda (misalnya Linux/Google Colab dengan Python 3.11–3.12 dan `scikit-learn 1.5–1.8`), hasil optimasi iteratif (`MLPClassifier` dan `lbfgs`) serta waktu pelatihan absolut (*timing benchmark*) dapat sedikit berbeda.
- Oleh karena itu, angka waktu pelatihan hanya berlaku relatif pada perangkat uji, dan verifikasi lintas lingkungan tidak mengunci angka float hingga toleransi `1e-12`.
- Uji *clean virtual environment* (`.venv` terpisah dari Python global) direkomendasikan dijalankan oleh pemeriksa melalui perintah di `README.md` Bagian 7–10; pada mesin ini seluruh skrip, 4 notebook, dan 10 unit test telah dijalankan dan diverifikasi pada Python `3.14.5` dengan dependensi yang tercantum di `requirements.txt`.
