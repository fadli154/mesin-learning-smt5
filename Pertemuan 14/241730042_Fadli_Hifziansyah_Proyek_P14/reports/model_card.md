# Model Card: Prototipe Prediksi Dini Risiko *Dropout* Mahasiswa Akhir Semester Pertama

---

## 1. Identitas Model
* **Nama Model:** `LogReg-Dropout-Sem1-P14` (`LogisticRegression(C=0.3, solver='lbfgs', max_iter=2000)` di dalam `Pipeline` `ColumnTransformer`)
* **Versi:** `1.2-P14` (`outputs/models/final_logreg_pipeline.joblib` + `outputs/models/final_logreg_pipeline_meta.json`, dibangun pada `Python 3.14.5`, `scikit-learn 1.9.1`)
* **Tanggal:** 2026-12-08
* **Pembuat:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Mata Kuliah Pembelajaran Mesin)
* **Tujuan Dokumentasi:** Merangkum tujuan penggunaan, sumber data, bukti evaluasi adil, audit subkelompok berbasis denominator, batasan etis, larangan penggunaan, dan rencana pemantauan agar artefak dapat dipertanggungjawabkan secara akademis.

## 2. Tujuan dan Ruang Lingkup
* **Masalah yang Dituju:** Mendeteksi risiko putus studi lebih awal tepat setelah hasil akademik **Semester Pertama** keluar tanpa menggunakan fitur masa depan (*temporal leakage*).
* **Tujuan Prediksi:** Mengestimasi probabilitas status `Dropout = 1` vs. `Enrolled + Graduate = 0` berdasarkan 28 fitur hingga akhir Semester Pertama.
* **Cakupan Penggunaan yang Diperbolehkan:** Penelitian akademik, studi reproduksibilitas, serta prototipe pendukung prioritas pendampingan/konseling mahasiswa secara sukarela dan suportif dengan peninjauan manusia.
* **Hal yang Bukan Tujuan Model:** Menentukan penyebab kausal mahasiswa *dropout*, menjatuhkan sanksi akademik, atau menggantikan penilaian dosen wali.

## 3. Sumber dan Karakteristik Data
* **Nama Dataset:** *Predict Students' Dropout and Academic Success* (UCI Machine Learning Repository ID `#697`, DOI `10.24432/C5MC89`; Realinho et al., *Data* 2022, `7(11)`, 146, DOI `10.3390/data7110146`).
* **Lisensi:** **CC BY 4.0** (hash LF `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`).
* **Ukuran & Fitur:** `4.424` baris (`0` nilai hilang, `0` duplikat), `28` fitur hingga akhir Semester 1 (`13` numerik, `6` biner kategorikal, `9` nominal -> `213` kolom setelah *one-hot* pada `Development Set`). Sebanyak `6` fitur Semester 2 dan `2` kolom pembayaran dikeluarkan.
* **Distribusi Target Asli:** `Graduate = 2.209` (`49,93%`), `Dropout = 1.421` (`32,12%`), `Enrolled = 794` (`17,95%`).
* **Unit Analisis & Konteks Ekonomi:** Satu baris diasumsikan mewakili satu observasi mahasiswa unik pada Polytechnic Institute of Portalegre, Portugal. Dataset memiliki **sepuluh kombinasi unik nilai indikator ekonomi** (`Unemployment rate`, `Inflation rate`, `GDP`), tanpa kolom tanggal masuk atau keterangan resmi jumlah gelombang penerimaan.
* **Keterbatasan *Right-Censoring* `Enrolled` & Analisis Sensitivitas:** Mahasiswa `Enrolled` masih aktif saat pengumpulan data ditutup sehingga hasil akhirnya belum tercatat. Analisis sensitivitas dengan mengecualikan status `Enrolled` secara terpisah pada subset Dev/Test terkunci (`n_dev = 2.904`, `n_test = 726`) dengan Nested CV sejati menunjukkan perubahan kinerja pada populasi `Dropout` dan `Graduate` (`LogReg C=0,3`: `CV AP = 0,9109 ± 0,0128`, `Test eksploratif AP = 0,9183`; `DecisionTree Nested-CV`: `CV AP = 0,8753 ± 0,0173`, `Test eksploratif AP = 0,8747`). Hasil ini mengindikasikan bahwa definisi target dan karakteristik populasi memengaruhi evaluasi model; analisis tersebut bersifat **eksploratif**, bukan *blind test* independen, dan **tidak membuktikan hubungan sebab-akibat**.

## 4. Pengguna dan Konteks Penggunaan
* **Pengguna yang Dimaksud:** Peneliti pembelajaran mesin, pengelola analisis akademik perguruan tinggi, serta dosen wali / unit konseling mahasiswa.
* **Konteks Penggunaan:** Sebagai sinyal awal (*early warning*) berorientasi bantuan manusiawi (*human-in-the-loop*), bukan skor penentu mutlak.

## 5. Model dan Metode
* **Algoritma Terpilih:** `LogisticRegression(C=0.3, solver="lbfgs", max_iter=2000)` (`214` parameter bobot linier terregularisasi L2).
* **Preprocessing dalam Pipeline (`src/preprocessing.py`):**
  * `13` fitur numerik: `SimpleImputer(strategy="median")` + `StandardScaler()`.
  * `6` fitur biner: `SimpleImputer(strategy="most_frequent")`.
  * `9` fitur nominal: `SimpleImputer(strategy="most_frequent")` + `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`.
* **Pembagian Data & Validasi (`SEED = 42`):** `80%` *Development Set* (`3.539` baris; `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`) dan `20%` *Test Set* (`885` baris, identik dengan P11–P13). **Catatan kejujuran:** `Test Set` yang sama pernah dievaluasi satu kali pada akhir P11 dan P12, sehingga hasil tes P14 bukan *blind test* yang benar-benar baru.

## 6. Hasil Evaluasi
* **Perbandingan *5-Fold CV* (`Development Set`, `n = 3.539`, ambang `0,50`):**
  * `DummyClassifier (prior)`: `CV AP = 0,3213 ± 0,0007`, `ROC-AUC = 0,5000`, `F1 = 0,0000`, `Brier = 0,2181`.
  * `LogisticRegression (C=1,0)`: `CV AP = 0,8220 ± 0,0233`, `ROC-AUC = 0,8782 ± 0,0169`, `F1 = 0,7092 ± 0,0156`, `Brier = 0,1205`.
  * **`LogisticRegression (C=0,3)` [Terpilih]:** `CV AP = 0,8219 ± 0,0218`, `ROC-AUC = 0,8792 ± 0,0156`, `F1 = 0,7137 ± 0,0191`, `Recall = 0,6402`, `Precision = 0,8072`, `Specificity = 0,9272`, `Brier = 0,1198 ± 0,0069` (*single-fit* median = `0,0923` dtk).
  * `DecisionTree (default)`: `Train AP = 1,0000` vs. `CV AP = 0,5164 ± 0,0213` (*overfitting* parah).
  * `DecisionTree (tuned Nested-CV, inner 3-fold per outer fold)`: `CV AP = 0,7492 ± 0,0232`, `ROC-AUC = 0,8334 ± 0,0202`, `F1 = 0,6819`, `Brier = 0,1414` (parameter per fold dicatat pada `03_cv_per_fold_p14.csv` dan `experiment_log.csv`).
  * `MLPClassifier ((32,) ReLU, ES)`: `CV AP = 0,7939 ± 0,0127`, `ROC-AUC = 0,8632`, `F1 = 0,6706`, `Brier = 0,1303` (*single-fit* median = `0,5375` dtk). *Keterbatasan internal validation:* Pada Pipeline MLP standar, preprocessing dipelajari menggunakan seluruh *outer training fold* sebelum MLP membagi sebagian data untuk *internal validation*. Oleh karena itu, *internal validation* tidak sepenuhnya independen dari proses *fit preprocessing*. Namun, *outer validation* tetap tidak digunakan dalam pembelajaran preprocessing. Keterbatasan ini dipertimbangkan saat menginterpretasikan hasil MLP.
* **Evaluasi Final *Test Set* (`n = 885`, satu kali setelah model dikunci):**
  * `AP = 0,8328` (vs. `Dummy = 0,3209`), `ROC-AUC = 0,8938`, `Precision = 0,8257`, `Recall = 0,6338`, `Specificity = 0,9368`, `F1 = 0,7171`, `Accuracy = 0,8395`, `Balanced Accuracy = 0,7853`, `Brier = 0,1161`.
  * *Confusion Matrix* (`@0,50`): `TP = 180`, `FP = 38`, `TN = 563`, `FN = 104` (verifikasi manual cocok terhadap `scikit-learn`, selisih `1,11e-16`).
* **Ringkasan Analisis Kesalahan (`outputs/tables/08_error_analysis_test_cases.csv`):** *False Negative* terjadi pada mahasiswa berkinerja Semester 1 baik (mis. `#801`, `P = 0,0232`); sebanyak **`25` dari `38` *False Positive*** berasal dari kelompok `Enrolled` (`FPR = 15,72%`) dibanding `Graduate` (`FPR = 2,94%`).

## 7. Kelompok yang Memiliki Indikasi Risiko Performa Rendah & 95% Wilson CI (`outputs/tables/09_subgroup_audit_test.csv`)
* **Penerima Beasiswa (`Scholarship holder = 1 (Ya)`):** `n_total = 205`, **`n_positive = 19`**, `n_negative = 186`; `TP = 6, FP = 3, TN = 183, FN = 13`; `Recall = 0,3158` (**Wilson 95% CI `[0,1536–0,5399]`**), `FPR = 0,0161` (`[0,0055–0,0463]`), `Specificity = 0,9839`, `Precision = 0,6667`, `F1 = 0,4286`. **Status: `INSUFFICIENT_EVIDENCE`** karena `n_positive = 19 < 30` (interval kepercayaan sangat lebar hampir 39 poin persentase).
* **Mahasiswa Usia `<=20` Tahun:** `n_total = 490`, `n_positive = 107`, `n_negative = 383`; `Recall = 0,5047` (`[0,4114–0,5976]`), `FPR = 0,0418` (`[0,0259–0,0668]`), `Specificity = 0,9582` (`SCREENING_OK`, dibanding `>25` tahun: `n_total = 215, n_positive = 119, n_negative = 96, Recall = 0,7395 [0,6540–0,8100], FPR = 0,1667 [0,1053–0,2537]`).
* **Perempuan (`Gender = 0 (Perempuan)`):** `n_total = 570`, `n_positive = 139`, `n_negative = 431`; `Recall = 0,5540` (`[0,4710–0,6340]`), `FPR = 0,0510` (`[0,0339–0,0761]`) (`SCREENING_OK`, dibanding `Laki-laki`: `n_total = 315, n_positive = 145, n_negative = 170, Recall = 0,7103 [0,6318–0,7780], FPR = 0,0941 [0,0588–0,1474]`).
* **Mahasiswa Internasional (`Internasional = 1 (Ya)`):** `n_total = 24`, `n_positive = 9`, `n_negative = 15`; `Recall = 0,4444` (`[0,1888–0,7333]`), `FPR = 0,0000` (`[0,0000–0,2039]`). **Status: `INSUFFICIENT_EVIDENCE`** (`n_total < 50`, `n_positive < 30`, `n_negative < 30`).
* **Makna `SCREENING_OK` & Interpretasi Fairness:** Status `SCREENING_OK` menandakan subkelompok memenuhi batas penyaringan operasional awal (`n_total>=50`, `n_positive>=30`, `n_negative>=30`), **bukan bukti bahwa estimasi sudah presisi secara statistik** (lebar ketidakpastian tetap ditunjukkan oleh 95% Wilson CI). Hasil evaluasi menunjukkan adanya perbedaan metrik performa antar-subkelompok pada *threshold* yang digunakan (`0,50`). Perbedaan tersebut merupakan sinyal risiko yang perlu diperiksa lebih lanjut, namun jumlah sampel dan distribusi kelas tiap kelompok membatasi kekuatan kesimpulan sehingga **tidak membuktikan model diskriminatif secara kausal**.
* **Risiko Penggunaan & Rekomendasi:** Mengandalkan ambang kaku `0,50` berisiko melewatkan mahasiswa berkesulitan pada subkelompok berprevalensi rendah; diperlukan audit ambang berbasis kapasitas layanan dan pengumpulan data tambahan pada kelompok berstatus `INSUFFICIENT EVIDENCE` sebelum penerapan apa pun.

## 8. Batas Penggunaan dan Larangan Mutlak
Model **tidak boleh digunakan** untuk:
1. Mengeluarkan (*drop out* administratif) mahasiswa atau menolak registrasi ulang.
2. Menentukan kelulusan, nilai mata kuliah, ataupun penerimaan mahasiswa baru.
3. Mencabut beasiswa atau fasilitas bantuan keuangan.
4. Pengambilan keputusan individual otomatis tanpa dialog dan pemeriksaan konteks non-akademik oleh manusia.
5. Diterapkan langsung di perguruan tinggi Indonesia tanpa kalibrasi dan validasi ulang pada data lokal.

## 9. Bias, Risiko Etika, Privasi, dan Penyalahgunaan
* **Bias Representasi Data:** Data berasal dari satu institusi di Portugal; pola kode `Course`, `Application mode`, dan indikator ekonomi tidak bersifat universal.
* **Stigmatisasi Mahasiswa:** Probabilitas harus diperlakukan sebagai sinyal internal untuk penawaran bimbingan yang empatik, bukan label permanen.
* **Risiko Privasi & Keamanan:** Meskipun data UCI `#697` teranonimkan (`0` PII), integrasi nyata mewajibkan kontrol akses ketat, enkripsi, dan kepatuhan regulasi privasi data mahasiswa.

## 10. Rencana Pemantauan (Belum Diterapkan di Produksi)
*Status saat ini: **belum di-deploy di lingkungan produksi kampus**; poin berikut merupakan rancangan ke depan jika prototipe diuji lebih lanjut:*
1. **Validasi Prospektif Antarkohort:** Menguji ulang model pada angkatan baru secara kronologis (tanpa tumpang tindih dengan *Test Set* P11–P12).
2. **Pemantauan *Data Drift* & *Target Shift*:** Memantau pergeseran distribusi `Curricular units 1st sem (approved/grade)` dan rasio `Dropout`/`Enrolled` tiap akhir Semester Pertama.
3. **Audit Subkelompok & Kalibrasi Berkala:** Mengevaluasi ulang `Recall`, `Specificity`, `FPR`, `Brier Score`, serta ukuran `n_positive`/`n_negative` tiap subkelompok per siklus semester.
4. **Pengaturan Ambang Berbasis Kapasitas:** Menyesuaikan ambang keputusan pada data validasi kohort baru sesuai kapasitas nyata tim konseling.
5. **Siklus Pembaruan & Penghentian:** Audit ulang tahunan; model wajib dihentikan sementara (*rollback*) bila metrik peringkat turun atau kesenjangan performa antarkelompok melebar.
