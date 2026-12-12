# Ringkasan Pengujian Reproduksibilitas (`reproducibility_summary.md`)

**Tanggal Uji:** 2026-12-09  
**Lingkungan Terverifikasi:** Windows 11 (`AMD Ryzen 7 7435HS`), `Python 3.14.5`, `numpy==2.4.4`, `pandas==3.0.6`, `scikit-learn==1.9.1`, `scipy==1.17.1`, `matplotlib==3.10.9`, `seaborn==0.13.2`, `joblib==1.6.0`, `nbformat==5.11.1`, `nbclient==0.11.0`, `ipykernel==7.4.0`.  
**Catatan:** Versi Python atau sistem operasi lain belum diuji pada lingkungan ini.

---

## Ringkasan Eksekusi Berkas Log Reproduksibilitas

| Pengujian | Berkas Log | Lokasi Uji | Exit Code | Durasi | Status | Ringkasan Bukti |
|---|---|---|---:|---:|:---:|---|
| **Unit Tests (`18` tes)** | `reports/reproducibility/unit_tests.log` | `<PROJECT_ROOT>` | `0` | `30,06s` | **PASS** | `18/18` tes OK (`test_data`, `test_preprocessing`, `test_pipeline`, `test_verifier_and_downloader`). |
| **CLI (`run_experiments.py`)** | `reports/reproducibility/cli_execution.log` | `<PROJECT_ROOT>` | `0` | `81,00s` | **PASS** | Menghasilkan 11 tabel CSV, 4 grafik PNG, model `.joblib` + metadata SHA-256, `experiment_log.csv`, & `run_summary.json` (`69,25s` runtime internal). |
| **Notebook *Fresh Kernel*** | `reports/reproducibility/notebook_p14_execution.log` | `<PROJECT_ROOT>/notebooks` | `0` | `66,95s` (P14) / `3,92s` (EDA) | **PASS** | EDA `execs=[1..3]`, P14 `execs=[1..10]`, `0` error; Audit Kesimpulan Bagian 14 LULUS (`299` kata cocok JSON runtime). |
| **Clean-Room ZIP + Venv (`8` tahap)** | `reports/reproducibility/clean_room_test.log` & `clean_room_artifact_comparison.csv` | `<TEMP_DIR>/p14_cleanroom_final` + `<TEMP_DIR>/p14_cleanroom_final_venv` | `0` | `525,26s` (total 8 tahap) | **PASS** | Arsip `60` berkas diekstrak ke direktori terpisah; venv bersih dari `requirements-lock.txt` (`52` paket); `unittest` `48,08s`, `run_experiments.py` `113,61s`, `verify_project.py --strict-reports` `48,41s`, `nbclient` P14 `103,14s`; **`476` metrik dibandingkan (`MaxDiff = 0,000e+00`)**. |
| **Verifier Ketat (`--strict-reports`)** | `reports/reproducibility/verifier_execution.log` | `<PROJECT_ROOT>` | `0` | Tercatat di log | **PASS** | Lulus seluruh validasi teknis bebas bias baseline (`18/18` tes OK), cek kompatibilitas `.joblib`, cek `52` paket lockfile, dan 7 berkas di `reports/reproducibility/`. |

> **Catatan Kriptografis SHA-256 Arsip Final:** Karena `clean_room_test.log` dan `reproducibility_summary.md` berada di dalam arsip ZIP, pengemasan ulang setelah penulisan log mengubah SHA-256 arsip final secara alami tanpa mengubah jumlah berkas (`60` berkas). Untuk membuktikan reproduksibilitas penuh terhadap arsip final yang tidak dimodifikasi lagi, pengujian *clean-room* 8 tahap penuh (ekstraksi, venv bersih, `unittest`, CLI `run_experiments.py`, `verify_project.py --strict-reports`, dan *fresh-kernel* notebook P14) juga dijalankan ulang terhadap arsip ZIP final dan dicatat secara eksternal di `CLEAN_ROOM_FINAL_ZIP_RECEIPT.log`.
