# ARSIP HISTORIS PRA-KOREKSI — JANGAN DIGUNAKAN UNTUK NASKAH FINAL

Berkas di dalam folder `UAS/output/experiments/original/` (dan salinan duplikatnya yang telah dipindahkan dari root `experiments/` ke `UAS/output/archive/legacy_experiments_stage1_root/`) adalah **artefak historis tahap awal** sebelum perbaikan isolasi *benchmark* waktu dan audit fitur *Development Set* penuh.

- Sumber angka final yang sah berada di `../final/`, `../harmonized_nested_cv/`, dan `../../tables/tabel01..tabel09.csv`.
- Keterangan teks `"Tinggi (214 param log-odds)"` pada `01_uas_cv_all_models_summary.csv` adalah teks deskriptif warisan partisi latih lama dan **bukan** dimensi `ColumnTransformer` pada *Development Set* penuh (`n = 3.539`), yang secara terverifikasi menghasilkan **`228` kolom fitur** (`final/logreg_coefficients_dev.csv`).
