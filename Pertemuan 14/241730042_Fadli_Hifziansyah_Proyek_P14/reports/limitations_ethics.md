# Keterbatasan Teknis, Metodologis, dan Pertimbangan Etika (`limitations_ethics.md`)

1. **Riwayat Pemakaian Ulang *Test Set* (`885` baris):**
   * `[FAKTA]` Partisi *Test Set* 20% (`SEED = 42`) identik dengan partisi yang pernah dievaluasi satu kali di Pertemuan 11 (`LogisticRegression C=1,0 + Isotonic`) dan Pertemuan 12 (`LogisticRegression C=0,3`).
   * `[BATASAN]` Walaupun P14 melakukan seleksi model pada `Development Set` (`n = 3.539`), skor `Test Set` P14 (`AP = 0,8328`) tidak boleh diklaim sebagai evaluasi *blind test* yang sepenuhnya baru.
2. **Masalah *Right-Censoring* pada Kelas `Enrolled` (`17,95%`) & Analisis Sensitivitas Nested CV:**
   * `[FAKTA]` Sebanyak `794` mahasiswa berstatus `Enrolled` dipetakan ke kelas negatif (`0`), dan di *Test Set* kelompok ini menyumbang `25` dari `38` *False Positive* (`FPR = 15,72%`, Wilson 95% CI `[10,88%–22,18%]`).
   * `[INTERPRETASI]` Analisis sensitivitas dengan mengecualikan status `Enrolled` menggunakan Nested CV sejati pada subset Dev/Test terkunci (`n_dev = 2.904`, `n_test = 726`, `10_sensitivity_no_enrolled.csv`, `11_sensitivity_no_enrolled_per_fold.csv`) menunjukkan perubahan kinerja pada populasi `Dropout` dan `Graduate` (`LogReg C=0,3`: `CV AP = 0,9109 ± 0,0128`, `Test eksploratif AP = 0,9183`; `DecisionTree Nested-CV`: `CV AP = 0,8753 ± 0,0173`, `Test eksploratif AP = 0,8747`). Hasil ini mengindikasikan bahwa definisi target dan karakteristik populasi memengaruhi evaluasi model. Namun, analisis tersebut bersifat **eksploratif** dan **tidak membuktikan hubungan sebab-akibat**.
3. **Keterbatasan Preprocessing *Internal Validation* pada `MLPClassifier`:**
   * Pada Pipeline MLP standar, preprocessing dipelajari menggunakan seluruh *outer training fold* sebelum MLP membagi sebagian data untuk *internal validation* (*early stopping*). Oleh karena itu, *internal validation* tidak sepenuhnya independen dari proses *fit preprocessing*. Namun, *outer validation* tetap tidak digunakan dalam pembelajaran preprocessing. Keterbatasan ini dipertimbangkan saat menginterpretasikan hasil MLP.
4. **Ketiadaan Kolom Waktu & Interpretasi Indikator Ekonomi:**
   * `[FAKTA]` Dataset publik UCI `#697` tidak mencantumkan ID mahasiswa maupun tahun masuk eksplisit, hanya **sepuluh kombinasi unik nilai indikator ekonomi** (`Unemployment rate`, `Inflation rate`, `GDP`).
   * `[BATASAN]` Tidak diklaim bahwa 10 kombinasi nilai indikator ekonomi tersebut pasti mewakili 10 gelombang penerimaan resmi karena sumber data tidak menyediakan bukti periode penerimaan; ketiadaan cap waktu juga menghalangi validasi kronologis antarkohort.
5. **Denominator Subkelompok, Wilson 95% CI, & Fairness:**
   * Kelompok penerima beasiswa (`n_total = 205`, **`n_positive = 19 < 30`**, `Recall = 0,3158`, Wilson 95% CI `[0,1536–0,5399]`) dan mahasiswa internasional (`n_total = 24 < 50`, `n_positive = 9`, `n_negative = 15`, `Recall = 0,4444` `[0,1888–0,7333]`) berstatus **`INSUFFICIENT_EVIDENCE`**. Kelompok lain berstatus `SCREENING_OK` sesuai batas skrining operasional (`>=50 / >=30 / >=30`), namun hal itu tidak membuktikan presisi statistik mutlak.
   * Perbedaan metrik antarsubkelompok merupakan sinyal risiko yang perlu diperiksa lebih lanjut dan **tidak membuktikan model diskriminatif secara kausal**.
6. **Kompatibilitas Artefak Model, Versi Python, & Waktu Komputasi:**
   * Artefak `.joblib` terikat metadata `scikit-learn==1.9.1` dan `Python 3.14.5` (`outputs/models/final_logreg_pipeline_meta.json`); memuat model lintas versi (mis. `1.8.0`) memicu `InconsistentVersionWarning` dan ditolak verifier dengan status `NEEDS ATTENTION`. Versi Python maupun OS lain (Linux/macOS) belum diuji pada lingkungan ini.
   * Pengukuran `5` ulangan *single-fit* (`median`: `LogReg C=0,3` = `0,0923` dtk; `DecisionTree tuned refit` = `0,0558` dtk; `MLP` = `0,5375` dtk) spesifik pada perangkat uji (`AMD Ryzen 7 7435HS`, Windows 11).
7. **Prinsip Etika & Larangan Penggunaan Otomatis:**
   * Prediksi risiko merupakan alat pendukung riset dan prioritas pendampingan suportif berbasis konsultasi manusia, **dilarang** dipakai untuk pemberian sanksi, penghapusan beasiswa, penentuan kelulusan, atau pelabelan stigma terhadap mahasiswa.
