# ARSIP SALINAN EKSPERIMEN TAHAP 1 — JANGAN DIGUNAKAN UNTUK ARTIKEL FINAL

Kesepuluh berkas pada folder ini dipindahkan dari root `UAS/output/experiments/` agar tidak bercampur dengan artefak final aktif (`UAS/output/experiments/final/` dan `UAS/output/experiments/harmonized_nested_cv/`).

- Berkas `01_uas_cv_all_models_summary.csv` memuat label teks manual warisan P14 `"Tinggi (214 param log-odds)"` yang mencerminkan jumlah fitur partisi latih P13/P14 yang lebih kecil, **bukan** matriks `ColumnTransformer` pada *Development Set* penuh (`n = 3.539`) yang secara aktual menghasilkan **`228` kolom fitur** (`experiments/final/logreg_coefficients_dev.csv`, ditambah `1` *intercept* = `229` parameter).
- Berkas `03_uas_repeated_timing_all_models.csv` telah digantikan sepenuhnya oleh *Dev-only benchmark* `experiments/final/timing_benchmark_dev_only.csv` (`n_fit = 2.831`, `n_pred = 708`, nol akses `X_test`).
