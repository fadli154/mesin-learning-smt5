# Model Card: Prototipe Skrining Dini Risiko Dropout Mahasiswa Akhir Semester Pertama

## 1. Ringkasan Model

- **Nama model:** `LogReg-Dropout-Sem1-P16`
- **Kandidat terpilih:** `LogisticRegression(C=0.3, solver="lbfgs", max_iter=2000)` di dalam `sklearn.pipeline.Pipeline`
- **Jenis tugas:** Klasifikasi biner probabilistik (`Dropout = 1` lawan bukan `Dropout = 0`)
- **Sumber kode:** `src/student_dropout_ml/models.py`, `src/student_dropout_ml/preprocessing.py`
- **Pemilik proyek:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)
- **Status penerapan:** Prototipe penelitian akademik (belum dipasang di lingkungan produksi kampus)

## 2. Tujuan dan Konteks Penggunaan

Model mengestimasi probabilitas risiko putus studi pada akhir Semester Pertama berdasarkan data pendaftaran dan capaian akademik Semester Pertama. Pengguna sasaran adalah peneliti *Educational Data Mining*, unit analisis akademik, serta dosen pembimbing akademik dalam alur kerja peninjauan manusia (*human-in-the-loop*).

Keputusan yang dapat dibantu terbatas pada penjadwalan konsultasi belajar sukarela, prioritas penawaran bimbingan akademik, dan alokasi awal layanan konseling pada Semester Kedua.

## 3. Batas Penggunaan (Out-of-Scope)

Model **tidak boleh** digunakan untuk:
1. Menjatuhkan sanksi akademik atau memberhentikan mahasiswa secara otomatis.
2. Mencabut beasiswa, bantuan biaya kuliah, atau hak administratif mahasiswa.
3. Menentukan nilai mata kuliah, kelulusan, atau menolak registrasi ulang.
4. Mengambil keputusan individual tanpa wawancara dan peninjauan konteks non-akademik oleh manusia.
5. Menempelkan label risiko permanen di sistem informasi akademik yang berisiko menimbulkan stigma.
6. Diterapkan langsung di perguruan tinggi Indonesia atau institusi lain tanpa pelatihan ulang dan validasi prospektif pada data lokal.

## 4. Data, Fitur, dan Prapemrosesan

- **Dataset:** *Predict Students' Dropout and Academic Success* (UCI ML Repository ID `#697`, DOI `10.24432/C5MC89`, lisensi `CC BY 4.0`, 4.424 observasi, 37 kolom, 0 nilai hilang, 0 duplikasi). Detail lengkap ada pada `docs/DATA_CARD.md`.
- **Target biner:** `Dropout = 1` (1.421; 32,12%) lawan gabungan `Graduate` (2.209; 49,93%) dan `Enrolled` (794; 17,95%) = `0` (3.003; 67,88%).
- **Fitur:** 28 fitur akhir Semester Pertama (13 numerik, 6 biner, 9 nominal) yang berubah menjadi 228 kolom fitur tertransformasi pada *Development Set* setelah `ColumnTransformer` (`SimpleImputer`, `StandardScaler`, `OneHotEncoder(handle_unknown="ignore")`).
- **Fitur dikeluarkan:** 6 fitur Semester Kedua serta `Debtor` dan `Tuition fees up to date` (lihat `docs/FEATURE_AVAILABILITY_AUDIT.md`).

## 5. Evaluasi dan Pemilihan Model

Seluruh model dibandingkan menggunakan split 80/20 berstrata (`SEED = 42`), `Pipeline` prapemrosesan identik, skema *5-Fold Stratified Cross-Validation* pada *Development Set* (`n = 3.539`), serta protokol tambahan *Harmonized 5×3 Nested-CV*. Metrik utama adalah **Average Precision (AP)** karena ketidakseimbangan kelas (`32,12%` positif), didampingi ROC-AUC, F1, Recall, Precision, Specificity, Brier Score, ECE-10, *calibration slope/intercept*, dan median waktu latih *Development-only*.

Alasan pemilihan `LogisticRegression(C=0.3)`:
- Mencapai Mean CV AP `0,8219 ± 0,0218` pada *Development Set*, hanya terpaut `0,0008` di bawah `GradientBoosting (Nested-CV)` (`0,8226 ± 0,0229`), namun unggul pada 3 dari 5 lipatan CV.
- Memiliki celah *Train–CV* AP terkecil di antara model pembelajar (`+0,0256`), kalibrasi OOF yang terawat (`Brier 0,1198`, `slope 0,9817`, `intercept -0,0128`), koefisien *log-odds* yang dapat dijelaskan langsung ke dosen wali, serta waktu *single-fit* jauh lebih cepat dibanding ansambel pohon dan MLP.
- Rincian angka aktual berada di `reports/tables/cv_model_comparison.csv`, `reports/tables/harmonized_nested_cv_summary.csv`, `reports/tables/oof_calibration_summary.csv`, dan `reports/tables/timing_benchmark_dev_only.csv`.

## 6. Analisis Kesalahan dan Evaluasi Subkelompok

- **Dominasi *False Positive* pada kelas `Enrolled`:** Pada partisi uji historis (`n = 885`, ambang `0,50`), mayoritas *False Positive* berasal dari mahasiswa berstatus `Enrolled` (pada `LogReg C=0,3`: 25 dari 38 *False Positive*, atau `65,79%`). Penyebab utamanya adalah penyensoran kanan (*right-censoring*): mahasiswa masih aktif kuliah sehingga status akhirnya belum tercatat.
- **Keterbatasan fitur Semester Pertama:** Beberapa kasus *False Negative* (misalnya kasus anomali mahasiswa yang lulus seluruh mata kuliah Semester Pertama namun tercatat *dropout* pada akhir periode pengamatan) luput di seluruh lima keluarga algoritma karena pemicu *dropout* yang terjadi setelah Semester Pertama tidak terekam di fitur.
- **Kesenjangan subkelompok (Wilson 95% CI pada `n = 885`, ambang `0,50`):**
  - `Gender`: Recall Perempuan lebih rendah dibanding Laki-laki (`0,5540 [0,4710; 0,6340]` vs `0,7103 [0,6318; 0,7780]`).
  - `Usia`: Recall meningkat seiring kelompok usia, tetapi FPR pada kelompok `> 25 tahun` juga jauh lebih tinggi (`0,1667`) dibanding `<= 20 tahun` (`0,0418`).
  - `Scholarship holder = 1` (`n_pos = 19`) dan `International = 1` (`n_pos = 9`) memiliki ukuran sampel positif terlalu kecil sehingga ditandai `INSUFFICIENT_EVIDENCE` di `reports/tables/subgroup_evaluation.csv`.
  - Perbedaan ini mencerminkan interaksi prevalensi dasar historis dengan ambang potong tetap `0,50`, bukan bukti diskriminasi kausal maupun jaminan keadilan.

## 7. Risiko Etika, Privasi, dan Keterbatasan

1. **Riwayat partisi uji historis:** Partisi `n = 885` pernah digunakan pada eksplorasi P11–P12 sehingga tidak dapat diklaim sebagai *blind test* independen baru (lihat `docs/DATA_LEAKAGE_AUDIT.md`).
2. **Stigmatisasi:** Penggunaan skor risiko tanpa prosedur konseling yang suportif dapat merugikan mahasiswa *False Positive*. Sebaliknya, mengandalkan model sebagai satu-satunya pintu bantuan berisiko melewatkan mahasiswa *False Negative*.
3. **Privasi:** Dataset publik tidak mengandung PII, tetapi penerapan nyata pada data kampus mewajibkan kontrol akses ketat, anonimisasi pelaporan, dan persetujuan tata kelola institusi.
4. **Ketiadaan validasi lintas kohort dan institusi:** Data berasal dari satu politeknik di Portugal tanpa penanda tahun masuk eksplisit.

## 8. Rencana Pemantauan dan Pembaruan (Konseptual)

Karena model belum di-deploy, rencana berikut bersifat konseptual sebelum uji coba prospektif:
1. Pemeriksaan pergeseran distribusi 28 fitur Semester Pertama (*data drift*) setiap akhir semester.
2. Pemantauan proporsi `Dropout`, `Enrolled`, dan `Graduate` (*label shift*) lintas angkatan.
3. Audit berkala kalibrasi (`Brier Score`, `ECE-10`) dan metrik subkelompok beserta Wilson 95% CI.
4. Kalibrasi ulang ambang keputusan berdasarkan kapasitas konselor kampus, bukan mematok `0,50`.
5. Kriteria penghentian sementara (*rollback*) bila AP turun di bawah manfaat operasional, `ECE > 0,05`, atau kesenjangan kesalahan antarsubkelompok memburuk.
