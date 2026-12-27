# Panduan Viva Individual Pertemuan 16 (5–7 Menit)

Dokumen ini disiapkan sebagai pegangan presentasi lisan dan tanya jawab teknis berdurasi 5–7 menit untuk **Fadli Hifziansyah (NIM 241730042)**. Seluruh angka dan rujukan kode sesuai dengan eksekusi aktual repositori ini.

## 1. Alur Waktu Viva (Total 6 Menit 30 Detik)

| Segmen | Waktu | Durasi | Poin Utama yang Disampaikan | Bukti yang Ditunjukkan |
|---|---|---|---|---|
| 1. Pembukaan & Masalah | `0:00 – 0:45` | 45 dtk | Prediksi dini risiko *dropout* mahasiswa pada akhir Semester Pertama untuk membantu dosen wali memprioritaskan bimbingan sukarela, bukan sanksi otomatis. Dataset UCI `#697` (`N = 4.424`, `32,12%` *Dropout*). | `docs/DATA_CARD.md`, `notebooks/01_data_audit.ipynb` |
| 2. Pencegahan Data Leakage | `0:45 – 1:55` | 70 dtk | Dua lapis pencegahan: (1) temporal, membuang 6 fitur Semester Kedua serta `Debtor` dan `Tuition fees up to date` yang tidak punya cap waktu; (2) prapemrosesan, seluruh imputer, `StandardScaler`, dan `OneHotEncoder(handle_unknown="ignore")` dibungkus dalam `Pipeline(ColumnTransformer)` di dalam tiap lipatan CV. Juga jujur mengungkap riwayat penggunaan partisi uji `n = 885` di P11–P12. | `src/student_dropout_ml/config.py`, `src/student_dropout_ml/preprocessing.py`, `docs/DATA_LEAKAGE_AUDIT.md` |
| 3. Metrik & Baseline | `1:55 – 2:55` | 60 dtk | Mengapa **Average Precision (AP)** dipilih: kelas timpang (`32,12%` positif), sehingga akurasi atau ROC-AUC saja bisa menutupi kesalahan pada kelas minoritas. Baseline `DummyClassifier (prior)` memperoleh CV AP `0,3213 ± 0,0007`; semua model pembelajar melonjak jauh di atas baseline (hingga `0,82+`). | `reports/tables/baseline_comparison.csv`, `reports/figures/fig02_cv_model_comparison.png` |
| 4. Perbandingan & Pemilihan Model | `2:55 – 4:10` | 75 dtk | Membandingkan 5 keluarga pada split & `Pipeline` identik (`Dev n = 3.539`). `GradientBoosting (Nested-CV)` unggul numerik tipis (`0,8226 ± 0,0229`), tetapi `LogisticRegression (C=0,3)` mencapai `0,8219 ± 0,0218` (selisih `0,0008`, menang di `3/5` fold), gap *Train–CV* terkecil (`+0,0256`), kalibrasi *slope* paling dekat ideal (`0,9817`), interpretabel lewat koefisien *log-odds*, dan jauh lebih cepat dilatih. | `reports/tables/cv_model_comparison.csv`, `reports/tables/timing_benchmark_dev_only.csv`, `reports/figures/fig03_pr_and_roc_curves.png` |
| 5. Analisis Kesalahan & Subkelompok | `4:10 – 5:15` | 65 dtk | Mayoritas *False Positive* berasal dari mahasiswa `Enrolled` (`65,79%` pada `LogReg`) karena *right-censoring*. Kasus *False Negative* ekstrem (`#801`, lulus 8/8 MK Sem 1 tapi akhirnya *dropout*) lolos di semua model karena pemicu pasca-Sem 1 tidak ada di data. Audit subkelompok Wilson 95% CI menunjukkan Recall Perempuan (`55,4%`) lebih rendah dari Laki-laki (`71,0%`), serta penerima beasiswa (`n_pos=19`) dan internasional (`n_pos=9`) berstatus `INSUFFICIENT_EVIDENCE`. | `reports/tables/error_analysis.csv`, `reports/tables/subgroup_evaluation.csv`, `reports/figures/fig05_subgroup_wilson_ci.png` |
| 6. Risiko, Batas & Pemantauan | `5:15 – 6:00` | 45 dtk | Dilarang dipakai untuk DO otomatis, pencabutan beasiswa, atau langsung dipasang di kampus Indonesia tanpa validasi ulang lokal. Rencana pemantauan: *data drift*, *label shift*, audit kalibrasi (`ECE > 0,05` sebagai batas *rollback*), dan penyesuaian ambang sesuai kapasitas konselor. | `docs/MODEL_CARD.md` |
| 7. Penutup & Status Artikel | `6:00 – 6:30` | 30 dtk | Naskah siap untuk review dosen, target jurnal *KONSTELASI* (SINTA 4 terverifikasi), status saat ini `Not submitted` menunggu persetujuan penulis/dosen sebelum unggah OJS. | `docs/SUBMISSION_STATUS.md`, `deliverables/241730042_Fadli_Hifziansyah_Checklist_P16.pdf` |

---

## 2. Bank 16 Pertanyaan Teknis Dosen dan Jawaban Terverifikasi

### 1. Di baris kode mana Anda mencegah *data leakage* prapemrosesan?
Di `src/student_dropout_ml/preprocessing.py` pada fungsi `build_preprocessor()` dan `build_pipeline()`. `SimpleImputer`, `StandardScaler`, dan `OneHotEncoder(handle_unknown="ignore")` disatukan dalam `ColumnTransformer` lalu dibungkus di dalam `sklearn.pipeline.Pipeline` sebelum masuk ke `StratifiedKFold` dan `GridSearchCV` di `src/student_dropout_ml/evaluation.py`. Ini juga diuji otomatis oleh `tests/test_pipeline.py`.

### 2. Mengapa `Debtor` dan `Tuition fees up to date` dibuang padahal faktor biaya penting?
Pada dokumentasi UCI `#697`, kedua kolom itu tidak memiliki cap waktu pencatatan. Jika status menunggak baru tercatat di semester lanjut atau setelah mahasiswa berhenti kuliah, memasukkannya akan menjadi kebocoran masa depan (*temporal leakage*). Kami mengeluarkannya secara konservatif di `src/student_dropout_ml/config.py` dan mencatatnya di `docs/FEATURE_AVAILABILITY_AUDIT.md`.

### 3. Mengapa tidak memakai 6 fitur Semester Kedua supaya skor lebih tinggi?
Tujuan sistem adalah deteksi dini tepat setelah nilai Semester Pertama terbit agar pendampingan bisa diberikan di Semester Kedua. Memasukkan nilai Semester Kedua membuat prediksi kehilangan sifat dini dan membocorkan informasi masa depan.

### 4. Mengapa memilih Average Precision (AP), bukan Accuracy atau ROC-AUC saja?
Proporsi *Dropout* hanya `32,12%`. Pada data timpang, model konstan pun bisa mendapat akurasi `67,88%`, sementara ROC-AUC dipengaruhi banyaknya *True Negative*. AP berfokus langsung pada kurva *Precision–Recall* untuk kelas positif *Dropout*, sehingga lebih sensitif mengevaluasi kualitas pemeringkatan mahasiswa berisiko.

### 5. Apa fungsi `DummyClassifier(strategy="prior")` di proyek ini?
Sebagai garis dasar tanpa fitur (*no-skill baseline*). Pada 5-Fold CV, skornya `0,3213 ± 0,0007` (sama dengan prevalensi *Dropout*). Ini membuktikan bahwa skor `0,8219` pada `LogisticRegression` merupakan lonjakan nyata sebesar `+0,5006` AP di atas tebakan prior.

### 6. `GradientBoosting` punya skor CV AP tertinggi (`0,8226`). Kenapa tetap memilih `LogisticRegression (C=0,3)` (`0,8219`)?
Selisih rata-ratanya hanya `0,0008` (tidak diuji signifikansi inferensial dan `LogReg` justru unggul di `3/5` lipatan CV). `LogisticRegression (C=0,3)` dipilih karena celah *Train–CV* paling kecil di antara model pembelajar (`+0,0256`), kalibrasi *slope* paling mendekati ideal (`0,9817`), koefisien *log-odds* mudah dijelaskan kepada dosen wali, serta waktu *single-fit* jauh lebih cepat.

### 7. Apakah Anda bisa mengklaim `GradientBoosting` atau `LogisticRegression` unggul secara statistik?
Tidak. Lima lipatan CV saling berbagi data latih sehingga tidak independen, dan kami tidak melakukan uji hipotesis inferensial formal. Karena itu di artikel dan laporan kami menyebut performa keduanya berimbang secara deskriptif.

### 8. Apa cerita di balik kegagalan konvergensi MLP di eksperimen Anda?
Pada protokol *Harmonized 5×3 Nested-CV*, varian `MLP (no-ES)` tanpa *early stopping* mencapai batas `max_iter=300` pada seluruh pencarian dalam dan refit luar (`125` `ConvergenceWarning`), mengalami *overfitting* (`Train AP 0,9955` vs `CV AP 0,7898`), dan kalibrasi memburuk (`Brier 0,1437`). Sebaliknya, varian `MLP (ES)` berhenti lebih awal pada `24–35` iterasi tanpa peringatan, tetapi tetap lebih rendah (`CV AP 0,7939`) dari `LogReg`. Pelajarannya: arsitektur neural tidak otomatis mengungguli model linear terregularisasi pada data tabular berukuran sedang.

### 9. Apakah ada kebocoran kecil pada `MLP (ES)` di protokol 5-Fold utama?
Ya, kami mencatatnya secara terbuka di `docs/DATA_LEAKAGE_AUDIT.md`. *Outer validation fold* tetap terisolasi penuh, namun `early_stopping=True` bawaan `scikit-learn` mengambil `10%` validasi internal dari data yang sudah melewati `ColumnTransformer` pada *outer training fold*. Karena itu kami menambahkan pembanding `MLP (no-ES)` di *Harmonized Nested-CV* untuk memastikan validasi dalam terisolasi dari prapemrosesan.

### 10. Mengapa partisi uji `n = 885` disebut "partisi uji historis", bukan *blind test*?
Karena pada pengerjaan awal Pertemuan 11 dan 12, partisi `n = 885` pernah dievaluasi dan terlibat dalam riwayat munculnya nilai `C = 0,3`. Menyembunyikan fakta itu melanggar integritas ilmiah. Oleh karena itu, pada tahap UAS dan P16 seluruh pemilihan model dan *timing benchmark* dikunci pada *Development Set* (`n = 3.539`), sementara `n = 885` hanya dipakai untuk evaluasi deskriptif historis, analisis kesalahan, dan audit subkelompok.

### 11. Mengapa mayoritas *False Positive* berasal dari kelas `Enrolled`?
Karena `17,95%` data (`794` mahasiswa) berstatus `Enrolled` (masih aktif saat data ditutup, mengalami *right-censoring*). Dalam target biner, `Enrolled` digabung ke kelas `0`. Mahasiswa `Enrolled` yang prestasi Semester Pertamanya sangat buruk (misalnya kasus `#535`, ambil 6 MK dan lulus 0 MK) diprediksi berisiko tinggi oleh semua model (`P > 0,91`), sehingga secara operasional tercatat sebagai *False Positive* padahal hasil akhirnya belum diketahui.

### 12. Apa dampak analisis sensitivitas saat kelas `Enrolled` dikeluarkan?
Ketika `Enrolled` dikeluarkan (`Dropout` vs `Graduate`), Mean CV AP `LogReg` naik dari `0,8219` ke `0,9109`. Namun kami tidak mengklaim model tiba-tiba menjadi lebih pintar, karena prevalensi positif juga naik dari `32,12%` ke `39,15%` (skor `DummyClassifier` ikut naik `+0,0702`). Analisis ini hanya mengukur kepekaan terhadap definisi target.

### 13. Mengapa kasus *False Negative* seperti mahasiswa `#801` lolos dari semua model?
Mahasiswa `#801` melulusi `8/8` mata kuliah Semester Pertama dengan nilai rata-rata `12,83`, sehingga seluruh lima keluarga algoritma memberi probabilitas risiko sangat rendah (`0,0000–0,0694`). Faktor penyebab *dropout* yang muncul setelah Semester Pertama (misalnya kendala ekonomi mendadak, kesehatan, atau pindah kampus) tidak terekam pada data Semester Pertama. Ini membuktikan model tidak boleh menjadi satu-satunya jalur akses layanan konseling.

### 14. Kelompok mana yang menerima performa lebih buruk menurut audit subkelompok?
Pada ambang `0,50`, Recall mahasiswa Perempuan (`55,4% [47,1%–63,4%]`) lebih rendah dibanding Laki-laki (`71,0% [63,2%–77,8%]`), dan mahasiswa usia `<= 20 tahun` memiliki Recall `50,5%` dibanding usia `> 25 tahun` (`73,9%`, tetapi FPR usia `> 25 tahun` juga melonjak ke `16,7%`). Untuk penerima beasiswa (`n_pos = 19`) dan mahasiswa internasional (`n_pos = 9`), selang Wilson 95% sangat lebar sehingga kami menandainya `INSUFFICIENT_EVIDENCE` agar tidak menarik kesimpulan gegabah.

### 15. Apakah model ini bisa langsung dipasang di UIN SMH Banten semester depan?
Belum bisa. Dataset berasal dari satu politeknik di Portugal dengan sistem penilaian 0–20 dan demografi berbeda. Sebelum uji coba di kampus Indonesia, model wajib dilatih ulang pada data lokal lintas angkatan, dievaluasi dengan validasi *out-of-time* (kohort mendatang), disesuaikan ambangnya dengan kuota konselor, dan tetap dibatasi untuk menawarkan bimbingan sukarela.

### 16. Bagaimana cara memastikan orang lain bisa menjalankan ulang proyek ini dari nol?
Cukup klon repositori, buat *virtual environment* baru, instal `requirements.txt`, lalu jalankan berurutan: `python scripts/download_data.py`, `python scripts/run_experiments.py`, `python scripts/evaluate.py`, `python scripts/generate_reports.py`, dan `pytest -v`. Seluruh notebook di `notebooks/` tidak lagi memiliki angka *fallback* manual; jika CSV hasil eksperimen belum ada, notebook akan langsung melempar `FileNotFoundError`.
