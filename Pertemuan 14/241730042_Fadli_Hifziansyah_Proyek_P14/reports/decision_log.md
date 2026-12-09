# Log Keputusan Proyek Pertemuan 14 (`decision_log.md`)

Dokumen ini mencatat seluruh keputusan metodologis, alternatif yang dipertimbangkan, bukti pendukung, hasil negatif, dan dampaknya secara transparan.

---

## Keputusan 1: Mempertahankan Pemetaan Target Utama + Analisis Sensitivitas Eksploratif Tanpa `Enrolled`
* **Keputusan:** Mempertahankan pemetaan utama `Dropout = 1` (`1.421` baris) vs. `Enrolled + Graduate = 0` (`3.003` baris), serta menambahkan analisis sensitivitas eksploratif pada populasi `Dropout` vs. `Graduate` (`n_dev = 2.904`, `n_test = 726`).
* **Perbaikan Kritis P14 (Tanpa Selection Leakage):** Analisis sensitivitas tidak lagi membentuk *split* ulang dari seluruh dataset ataupun meminjam `tuned_dt_params` dari Development Set utama. Sebaliknya, `run_enrolled_exclusion_sensitivity()` menyaring `Target != "Enrolled"` secara terpisah di dalam partisi terkunci `Dev` (`n = 2.904`) dan `Test` (`n = 726`), lalu menjalankan **Nested Cross-Validation sejati** (*outer 5-fold StratifiedKFold*, *inner 3-fold GridSearchCV* dengan `24` kombinasi di dalam `Pipeline`) murni pada subset Dev terkunci (`10_sensitivity_no_enrolled.csv`, `11_sensitivity_no_enrolled_per_fold.csv`, serta `P14-SENS-NCV-F1..F5` di `reports/experiment_log.csv`).
* **Posisi Metodologis & Interpretasi:** Analisis sensitivitas dengan mengecualikan status `Enrolled` menunjukkan perubahan kinerja pada populasi `Dropout` dan `Graduate` (`LogReg C=0,3`: `CV AP = 0,9109 ± 0,0128`, `Test eksploratif AP = 0,9183`; `DecisionTree Nested-CV`: `CV AP = 0,8753 ± 0,0173`, `Test eksploratif AP = 0,8747`; `MLPClassifier`: `CV AP = 0,9039 ± 0,0131`, `Test eksploratif AP = 0,9076`). Hasil ini mengindikasikan bahwa definisi target dan karakteristik populasi memengaruhi evaluasi model. Namun, analisis tersebut bersifat **eksploratif**, bukan *blind test* independen baru, tidak digunakan untuk memilih model utama, dan **tidak membuktikan hubungan sebab-akibat**.

## Keputusan 2: Pembatasan Ketat ke 28 Fitur Akhir Semester Pertama
* **Keputusan:** Mengeluarkan seluruh `6` fitur Semester Kedua dan `2` kolom pembayaran (`Debtor`, `Tuition fees up to date`).
* **Alasan:** Memasukkan nilai Semester Kedua menciptakan *temporal leakage* karena informasi tersebut belum tersedia pada akhir Semester Pertama.
* **Dampak:** Skor metrik lebih realistis dan relevan untuk deteksi dini, meski kehilangan sinyal kesulitan finansial dari kolom pembayaran yang waktunya tidak rinci.

## Keputusan 3: Rekonstruksi Split Terkunci 80/20 (`SEED = 42`) dan Pelaporan Jujur Riwayat *Test Set*
* **Keputusan:** Mengunci `idx_dev` (`3.539` baris) dan `idx_test` (`885` baris) menggunakan `stratify=df["Target"]` dan `random_state=42` agar sama persis dengan P11–P13; seluruh pembandingan P14 dijalankan menggunakan *5-fold StratifiedKFold* pada `Development Set`, sedangkan `Test Set` dievaluasi satu kali setelah model dikunci.
* **Kejujuran:** Karena partisi `Test Set` yang sama pernah dievaluasi satu kali pada akhir P11 dan P12, proyek P14 **secara eksplisit tidak mengklaim** bahwa hasil test (`AP = 0,8328`) merupakan *blind test* yang benar-benar belum pernah dilihat sebelumnya.

## Keputusan 4: Memasukkan `DecisionTree` (Default & Nested-CV) serta `MLPClassifier` ke *5-Fold CV* yang Sama
* **Keputusan:** Membandingkan `DummyClassifier`, `LogisticRegression (C=1,0)`, `LogisticRegression (C=0,3)`, `DecisionTree (default)`, `DecisionTree (tuned Nested-CV)`, dan `MLPClassifier ((32,) ReLU, ES)` pada *fold*, *preprocessing*, dan metrik yang sama di `Development Set` (`n = 3.539`).
* **Pencatatan Nested CV yang Benar:** Pada `DecisionTree (tuned Nested-CV)`, parameter terbaik dicari secara terpisah pada setiap *outer training fold* memakai *inner 3-fold GridSearchCV* (`24` kombinasi) dan dicatat lengkap per fold (`P14-NCV-F1` s.d. `P14-NCV-F5` pada `reports/experiment_log.csv` serta `outputs/tables/03_cv_per_fold_p14.csv`). Parameter refit `GridSearchCV` pada seluruh `X_dev` (`max_depth=None, min_samples_leaf=40`) dicatat terpisah pada `P14-REF-DT-FULLDEV` dan tidak diklaim sebagai parameter tunggal *outer fold*.
* **Hasil Negatif yang Dicatat Terbuka:**
  1. `DecisionTree (default)` mencatat `Train AP = 1,0000` namun `CV AP` anjlok ke `0,5164 ± 0,0213` (*gap* `+0,4836`; *overfitting* parah).
  2. `DecisionTree (tuned Nested-CV)` mencatat `Mean CV AP = 0,7492 ± 0,0232` (`ROC-AUC = 0,8334 ± 0,0202`, `F1 = 0,6819`, `Brier = 0,1414`, *gap* `+0,0803`), tertinggal `0,0727` poin AP di bawah `LogisticRegression (C=0,3)`.
  3. `MLPClassifier ((32,) ReLU, ES)` pada *5-fold CV* P14 memperoleh `CV AP = 0,7939 ± 0,0127` (`Brier = 0,1303`), di bawah kedua model regresi logistik dengan waktu *single-fit* paling lama (`median = 0,5375` dtk vs. `0,0923` dtk untuk `LogReg C=0,3` pada perangkat uji). Pada Pipeline MLP standar, preprocessing dipelajari menggunakan seluruh *outer training fold* sebelum MLP membagi sebagian data untuk *internal validation*; keterbatasan ini tidak membocorkan *outer validation* dan dicatat jujur saat menginterpretasikan MLP.
* **Pemisahan Riwayat P13 vs. P14:** Skor P13 `MLPClassifier` (`External Validation AP = 0,8300 ± 0,0095` pada holdout `2.654/885`) tetap dipisahkan dari skor *5-fold CV* P14 pada `reports/experiment_log.csv`.

## Keputusan 5: Mengunci `LogisticRegression (C=0,3)` sebagai Model Final P14 dan Perbaikan Verifier
* **Keputusan:** Memilih `LogisticRegression (C=0,3)` berdasarkan kestabilan CV (`SD AP = 0,0218`), *gap Train–CV* rendah (`+0,0256`), `ROC-AUC` terbaik (`0,8792`), `F1` tertinggi (`0,7137`), `Brier Score` terbaik (`0,1198`), serta keterbacaan koefisien aditif.
* **Perbaikan Verifier Reproduksibilitas (`scripts/verify_project.py`):** Menghapus seluruh assertion yang mensyaratkan model harus mengalahkan `DummyClassifier`, dan menggantinya dengan 11 pemeriksaan teknis (keberadaan berkas, checksum, skema, finiteness metrik, rentang nilai, kesesuaian kelas, konsistensi JSON-CSV, verifikasi `.joblib`, audit statis, unit test, serta *default* `strict_reports=True`).
