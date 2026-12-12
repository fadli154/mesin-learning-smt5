# Audit Reproduksibilitas (`REPRODUCIBILITY_AUDIT.md`)

**Lingkup:** Paket kode portabel (`UAS/output/reproducibility/`), notebook resmi (`UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`), dan eksperimen final (`UAS/output/experiments/final/` & `harmonized_nested_cv/`).  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **TECHNICAL_PASS** *(reproduksibilitas lokal bersih terverifikasi; kompatibilitas lintas platform seperti Google Colab/Linux tidak diklaim PASS sebelum diuji pada platform target)*

---

## 1. Lingkungan Eksekusi Aktual (Runtime Verified)

Sumber pencatatan: `UAS/output/experiments/final/notebook_runtime_env.json` dan `UAS/output/reproducibility/requirements-lock.txt` (`30` paket terkunci).

- **Sistem Operasi & CPU:** Windows 11 (`AMD64`), `16` *logical cores*
- **Python:** `3.14.5`
- **Pustaka Inti:** `numpy==2.4.4`, `pandas==3.0.6`, `scikit-learn==1.9.1`, `scipy==1.17.1`, `matplotlib==3.10.9`, `joblib==1.6.0`
- **Pustaka Pengujian, Notebook, & Dokumen:** `pytest==9.2.0`, `nbformat==5.11.1`, `nbclient==0.11.0`, `python-docx==1.2.0`
- **Seed Deterministik Global:** `SEED = 42`

---

## 2. Pengujian Otomatis dan Verifikasi Teknis yang Dijalankan

| Pengujian / Skrip | Cakupan | Hasil Terukur | Status |
|---|---|---|---|
| `python scripts\download_data.py` | Verifikasi keberadaan `dataset-asli.csv` (UCI `#697`, CC BY 4.0) & checksum LF SHA-256 | `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71` cocok (`RAW SHA-256: 3ef126de...`) | **PASS** |
| `pytest tests\ -v` (6 pengujian) | `test_raw_checksum_and_dimensions`, `test_target_mapping_and_locked_split`, `test_feature_counts_and_disjoint_sets`, `test_validate_rejects_forbidden_columns`, `test_pipeline_fit_predict_and_metrics`, `test_wilson_interval_and_dev_timing` | `6 passed in 2.43s` (keluar 0; cek berulang pasca-perbaikan akhir) | **PASS** |
| `python scripts\run_cv.py` | Reproduksi penuh *5-Fold Stratified CV* 10 model + *Out-of-Fold Calibration* + koefisien LogReg | Selesai `245,18 detik`; selisih maksimum *Mean CV AP* vs `experiments/original/` = `4,088e-11` | **PASS** |
| `python scripts\run_benchmark.py` | *Benchmark* waktu fit/prediksi 5 ulangan (`n_jobs=1`) murni di sub-split *Development* (`2.831` / `708`) | Selesai tanpa mengakses `X_test`; menghasilkan `timing_benchmark_dev_only.csv` | **PASS** |
| `python scripts\run_harmonized_nested_cv.py` | *Harmonized 5×3 Nested-CV* untuk seluruh 5 keluarga algoritma + Dummy | Selesai `361,28 detik`; menghasilkan `harmonized_cv_summary.csv` & `harmonized_cv_per_fold.csv` | **PASS** |
| `python scripts\verify_reproduction.py` | 7 pemeriksaan teknis non-bias (tanpa assertion model mengalahkan baseline) | `7/7 PASS` (`TECHNICAL_PASS`, exit code `0`) | **PASS** |
| `python ..\scripts\build_uas_notebook.py` | Pembangunan & eksekusi berurutan *fresh kernel* pada `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | Selesai `20 detik`; `30` sel total, `11` sel kode (`[1]`..`[11]`), `0` error, `0` `TODO`, *live CV max diff* `< 1e-6` | **PASS** |
| Pemindaian Path & Rahasia | Cek path absolut pribadi (`c:\fadli`, `C:\Users\Fadli`) dan pola token/kredensial di berkas aktif `UAS/` | `0` kredensial; `0` path absolut aktif pada skrip/notebook (hanya salinan arsip historis & pola pendeteksi pada `verify_reproduction.py`) | **PASS** |

---

## 3. Keutuhan Artefak Sebelumnya

Pemeriksaan waktu modifikasi terakhir dan checksum SHA-256 memastikan direktori `Pertemuan 11/` (`2026-11-27T11:19:39`), `Pertemuan 12/` (`2026-11-28T20:55:18`), `Pertemuan 13/` (`2026-12-05T20:52:55`), `Pertemuan 14/` (`2026-12-09T16:41:12`), `dataset-asli.csv` akar workspace (`SHA-256: 3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae`), dan `UAS/Template.docx` (`SHA-256: 1609d975d2daf99c76ec598ecadbebdb6fa7ff24edd7b280b86dee93f9d3a7da`) **tidak dimodifikasi**.
