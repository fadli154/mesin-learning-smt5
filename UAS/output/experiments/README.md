# Direktori Hasil Eksperimen (`UAS/output/experiments/`)

Direktori ini telah dipisahkan secara tegas antara **artefak eksperimen final aktif** yang menjadi sumber angka artikel ilmiah dan **arsip historis tahap awal** yang disimpan semata-mata untuk keterlacakan audit.

## 1. Sumber Aktif Artikel Final (Digunakan Naskah & Notebook)

1. **`final/`** — Keluaran resmi dari paket portabel `UAS/output/reproducibility/scripts/`:
   - `cv_10_models_summary.csv` & `cv_10_models_per_fold.csv`: Hasil *5-Fold Stratified Cross-Validation* utama (`n = 3.539`, 10 konfigurasi model; *5×3 Nested-CV* untuk tiga model pohon).
   - `timing_benchmark_dev_only.csv` & `timing_benchmark_meta.json`: *Benchmark* waktu *single-fit* berulang murni di sub-split *Development Set* (`n_fit = 2.831`, `n_pred = 708`, `5` ulangan, `n_jobs = 1`, nol akses `X_test`).
   - `oof_calibration_summary.csv` & `oof_calibration_bins.csv`: Evaluasi kalibrasi *out-of-fold* (`Brier Score`, `ECE-10`, *calibration intercept*, dan *slope*) di *Development Set*.
   - `logreg_coefficients_dev.csv`: `228` baris koefisien *log-odds* `LogisticRegression (C = 0,3)` hasil *fit* penuh pada *Development Set* (`n = 3.539`; `13` numerik + `6` biner + `209` indikator *one-hot* nominal = `228` kolom fitur tertransformasi, ditambah `1` *intercept* = `229` parameter linear).
   - `run_cv_meta.json` & `notebook_runtime_env.json`: Metadata eksekusi dan lingkungan runtime.

2. **`harmonized_nested_cv/`** — Keluaran protokol tambahan keseragaman *5×3 Nested Cross-Validation* (`run_harmonized_nested_cv.py` & `audit_mlp_warnings.py`):
   - `harmonized_cv_summary.csv`, `harmonized_cv_per_fold.csv`, & `harmonized_nested_cv_meta.json`: Evaluasi *5×3 Nested-CV* lintas lima keluarga pembelajar (`6, 24, 18, 24, 8` kandidat).
   - `mlp_convergence_audit.csv` & `mlp_convergence_audit.json`: Audit status penghentian pelatihan (`EARLY_STOPPING_TRIGGERED` vs `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING`) serta pemisahan `120` peringatan kandidat *inner* + `5` peringatan *refit outer* = `125` `ConvergenceWarning`.

*(Tabel siap-publikasi yang disinkronkan dari artefak aktif di atas berada pada `UAS/output/tables/tabel01_*.csv` s.d. `tabel09_*.csv`).*

---

## 2. Arsip Historis (TIDAK Digunakan sebagai Sumber Angka Utama Naskah Final)

- **`original/`** (serta salinan root lama yang telah dipindahkan ke `UAS/output/archive/legacy_experiments_stage1_root/`):
  - Merupakan hasil eksekusi ekstensi awal pra-koreksi (`run_uas_ensemble_extension.py`) yang dibekukan untuk jejak audit (`TEST_SET_USAGE_AUDIT.md`).
  - **Catatan Perbedaan Historis:** Berkas lama `01_uas_cv_all_models_summary.csv` memuat label teks manual warisan P14 `"Tinggi (214 param log-odds)"` (jumlah kolom pada partisi latih P13/P14 yang lebih kecil sebelum penggabungan penuh *Development Set* `n = 3.539` yang menghasilkan `228` kolom fitur + `1` *intercept*), dan `03_uas_repeated_timing_all_models.csv` masih memakai `X_test` sebagai matriks prediksi waktu sehingga telah digantikan sepenuhnya oleh `final/timing_benchmark_dev_only.csv`.
  - **Jangan menggunakan berkas di `original/` maupun `archive/legacy_experiments_stage1_root/` untuk mengutip waktu komputasi atau jumlah fitur artikel final.**
