# Ringkasan Pengujian Reproduksibilitas (`reproducibility_summary.md`)

**Tanggal Uji:** 2026-12-09  
**Lingkungan Terverifikasi:** Windows 11 (`AMD Ryzen 7 7435HS`), `Python 3.14.5`, `numpy==2.4.4`, `pandas==3.0.6`, `scikit-learn==1.9.1`, `scipy==1.17.1`, `matplotlib==3.10.9`, `seaborn==0.13.2`, `joblib==1.6.0`, `nbformat==5.11.1`, `nbclient==0.11.0`, `ipykernel==7.4.0`.  
**Catatan:** Versi Python atau sistem operasi lain belum diuji pada lingkungan ini.

---

## Ringkasan Eksekusi Berkas Log Reproduksibilitas

| Pengujian | Berkas Log | Lokasi Uji | Exit Code | Durasi | Status | Ringkasan Bukti |
|---|---|---|---:|---:|:---:|---|
| **Unit Tests (`18` tes)** | `reports/reproducibility/unit_tests.log` | Workspace P14 | `0` | `30,06s` | **PASS** | `18/18` tes OK (`test_data`, `test_preprocessing`, `test_pipeline`, `test_verifier_and_downloader`). |
| **CLI (`run_experiments.py`)** | `reports/reproducibility/cli_execution.log` | Workspace P14 | `0` | `81,00s` | **PASS** | Menghasilkan 11 tabel CSV, 4 grafik PNG, model `.joblib` + metadata SHA-256, `experiment_log.csv`, & `run_summary.json` (`69,25s` runtime internal). |
| **Notebook *Fresh Kernel*** | `reports/reproducibility/notebook_p14_execution.log` | `notebooks/` | `0` | `61,75s` (P14) / `3,92s` (EDA) | **PASS** | EDA `execs=[1..3]`, P14 `execs=[1..10]`, `0` error; Audit Kesimpulan Bagian 14 LULUS (`299` kata cocok JSON runtime). |
| **Clean-Room ZIP + Venv** | `reports/reproducibility/clean_room_test.log` | `%TEMP%\p14_cleanroom_v4` + venv `%TEMP%\p14_cleanroom_v4_venv` | `0` | `318,80s` (total 7 langkah) | **PASS** | Venv bersih diinstal dari `requirements-lock.txt` (`52` paket); `unittest` `30,08s`, `run_experiments.py` `63,09s`, `verify_all` `28,86s`, `nbclient` P14 `62,65s`; **seluruh metrik CV, sensitivitas Nested-CV, & Test identik (`max_diff = 0,000e+00 < 1e-12`)**. |
| **Verifier Ketat (`--strict-reports`)** | `reports/reproducibility/verifier_execution.log` | Workspace P14 | `0` | `30,23s` | **PASS** | Lulus seluruh validasi teknis bebas bias baseline (`18/18` tes `26,86s`), cek kompatibilitas `.joblib`, cek `52` paket lockfile, dan 6 berkas log reproduksibilitas. |
