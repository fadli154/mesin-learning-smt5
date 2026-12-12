# Audit Kualitas Ilmiah dan Metodologi (`SCIENTIFIC_AUDIT.md`)

**Naskah:** `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` (dan `.pdf` / `.md`)  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **PASS (dengan pengungkapan jujur pemakaian ulang partisi uji historis)**

---

## 1. Pemeriksaan Validitas Metodologi & Keterlacakan Bukti

| Aspek Pemeriksaan | Status | Bukti & Evaluasi Kritis |
|---|:---:|---|
| **Kejelasan Tujuan & Pertanyaan Riset** | **PASS** | Tiga pertanyaan riset terukur dirumuskan pada akhir `1. Pendahuluan` dan dijawab pada `3.1`–`3.4` serta `4. Kesimpulan`. |
| **Kesesuaian Judul dengan Eksperimen** | **PASS** | Istilah *Regresi Logistik*, *Ansambel Pohon*, dan *Multilayer Perceptron* seluruhnya dieksekusi di atas protokol terkunci (`cv_10_models_summary.csv` & `harmonized_cv_summary.csv`). |
| **Pencegahan *Temporal Data Leakage*** | **PASS** | Enam fitur Semester Kedua dan dua variabel pembayaran tanpa cap waktu (`Debtor`, `Tuition fees up to date`) dikeluarkan, menyisakan `28` fitur Semester Pertama (`228` kolom pasca-`ColumnTransformer` pada *Development Set* `n = 3.539`: `13` numerik + `6` biner + `209` indikator *one-hot* nominal). |
| **Pencegahan *Preprocessing & Selection Leakage*** | **PASS** | Imputasi, penskalaan, dan *one-hot encoding* terbungkus dalam `Pipeline(ColumnTransformer)`; *Nested Cross-Validation* (`5×3`) dipakai pada tuning berbasis pohon dan protokol penyetaraan *Harmonized 5×3 Nested-CV* untuk seluruh 5 keluarga algoritma. |
| **Pengukuran Biaya Komputasi Terisolasi (`Dev-only`)** | **PASS** | `timing_benchmark_dev_only.csv` (5 ulangan, `n_jobs = 1`, `n_fit = 2.831`, `n_pred = 708`, nol akses `X_test`) menggantikan pengukuran lama, mencatat median fit `LogReg (C=0,3) = 0,1238 detik` berbanding `GB (Nested-CV) = 2,7504 detik` (`22,2×` lebih lambat). |
| **Kalibrasi OOF & Keterjelasan Koefisien** | **PASS** | `oof_calibration_summary.csv` (`LogReg ECE-10 = 0,0165`, *intercept* `-0,0128`, *slope* `0,9817`, `Brier = 0,1198`) dan `logreg_coefficients_dev.csv` (`Curricular units 1st sem (approved) beta = -2,3337`, *OR* `0,0969`) dirangkum pada `Gambar 5`. |
| **Kejujuran Pelaporan Keterbatasan** | **PASS** | Naskah mengungkapkan tegas: (1) partisi uji `n = 885` telah pernah dipakai pada P11–P12 (`TEST_SET_USAGE_AUDIT.md`) sehingga tidak diklaim *blind test* baru; (2) *right-censoring* kelas `Enrolled` (`65,79%–83,33%` positif palsu); (3) *early stopping* `MLP` pada pipeline standar mem-fit *preprocessing* sebelum pemisahan `10%` validasi internal, sedangkan versi `MLP no-ES` pada *Harmonized Nested-CV* memicu `ConvergenceWarning` di `300` iterasi dengan *overfitting* (`Train AP 0,9955` vs `CV AP 0,7898 ± 0,0195`); (4) lebarnya 95% Wilson CI pada subkelompok kecil (`Beasiswa = 1`, `n_pos = 19`; `Internasional = 1`, `n = 24`); dan (5) absennya validasi eksternal di Indonesia. |

---

## 2. Rekonsiliasi Silang Angka Utama Lintas Artefak

Seluruh angka di naskah dan notebook dicocokkan langsung dengan CSV tervalidasi (`tables/*.csv`, `experiments/final/*.csv`, `experiments/harmonized_nested_cv/*.csv`):
- **Dataset:** `N = 4.424` (`Graduate = 2.209 [49,93%]`, `Dropout = 1.421 [32,12%]`, `Enrolled = 794 [17,95%]`), `0` missing, `0` duplikat, `SEED = 42`.
- **Protokol 10-Model (`5-Fold CV`, `Dev n = 3.539`, reproduksi `max_ap_diff = 4,088e-11`):** `Dummy 0,3213 ± 0,0007`; `LogReg C=1,0 0,8220 ± 0,0233`; `LogReg C=0,3 0,8219 ± 0,0218` (`ROC-AUC 0,8792`, `F1 0,7137`, `Brier 0,1198`); `DT default 0,5164 ± 0,0213`; `DT Nested-CV 0,7492 ± 0,0232`; `RF default 0,8075 ± 0,0085`; `RF Nested-CV 0,8145 ± 0,0107`; `GB default 0,8200 ± 0,0229`; `GB Nested-CV 0,8226 ± 0,0229` (selisih `+0,0008 ± 0,0133` vs `LogReg C=0,3`, `2/3` menang/kalah); `MLP (32,) ES 0,7939 ± 0,0127`.
- **Protokol Penyetaraan (`Harmonized 5×3 Nested-CV`):** `Dummy 0,3213 ± 0,0007`; `LogReg 0,8216 ± 0,0219` (`C=0,3` terpilih pada `4/5` lipatan); `DT 0,7492 ± 0,0232`; `RF 0,8145 ± 0,0107`; `GB 0,8226 ± 0,0229`; `MLP (no-ES) 0,7898 ± 0,0195`.
- **Partisi Uji Historis (`n = 885`, `@0,50`):** `LogReg (C=0,3)` meraih `AP 0,8328`, `ROC-AUC 0,8938`, `Precision 0,8257`, `Recall 0,6338`, `Specificity 0,9368`, `F1 0,7171`, `Brier 0,1161` (`TP = 180, FP = 38 [25 Enrolled], TN = 563, FN = 104`), sedangkan `MLP (32,) ES` meraih `Precision 0,8500` dan `Specificity 0,9501` lebih tinggi pada ambang `0,50`.
- **Audit Subkelompok (`Tabel 6`, sinkron langsung dari CSV):** `Gender P` `Recall = 0,5540` (`[0,4710–0,6340]`), `Gender L` `Recall = 0,7103` (`[0,6320–0,7779]`); `Usia <= 20` `FPR = 0,0418`; `Usia 21–25` `FPR = 0,0492`; `Usia > 25` `FPR = 0,1667`.
- **Sensitivitas Eksploratif Tanpa `Enrolled` (`n = 3.630`, `Dev = 2.904`, `Test = 726`):** `LogReg (C=0,3)` mencatat `Mean CV AP 0,9109 ± 0,0128` dan `GB (Nested-CV)` `0,9173 ± 0,0159`, diposisikan murni sebagai sensitivitas non-kausal terhadap penyensoran kanan.
