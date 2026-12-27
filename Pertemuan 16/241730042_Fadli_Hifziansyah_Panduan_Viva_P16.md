# Panduan Viva Individual 5–7 Menit — Pertemuan 16

**Mahasiswa:** Fadli Hifziansyah (`241730042` | Informatika 5B)  
**Target Durasi:** 5–7 menit (santai, tegas, siap menunjukkan langsung baris kode dan angka asli)

---

## 1. Letak Pencegahan *Data Leakage* dalam Kode & Pipeline (±1 menit)
- **File yang dibuka jika diminta dosen:** `UAS/03_Data_dan_Kode/src/preprocessing.py` dan `src/models.py`.
- **Jawaban singkatmu:**  
  *"Pencegahan kebocoran data ada di tiga titik dalam kode. Pertama, di `src/config.py` dan `validate_feature_columns()` pada `src/preprocessing.py`, saya mengunci tepat 28 fitur Semester Pertama dan secara otomatis menolak jika 6 fitur Semester Kedua, 2 kolom pembayaran tanpa cap waktu (`Debtor`, `Tuition fees up to date`), atau `Target` ikut masuk. Kedua, di `build_preprocessor()` dan `build_pipeline()`, seluruh imputasi, `StandardScaler`, dan `OneHotEncoder` dibungkus dalam satu `Pipeline`, sehingga parameternya hanya di-fit pada data latih di tiap fold CV. Ketiga, di tahap UAS seluruh pemilihan model, kalibrasi OOF, dan benchmark waktu dijalankan pada Development Set (`n=3.539`), sambil secara jujur melaporkan bahwa partisi uji `n=885` pernah diakses di P11–P12."*

## 2. Alasan Pemilihan Metrik Evaluasi (±1 menit)
- **Jawaban singkatmu:**  
  *"Saya memilih Average Precision (AP) sebagai metrik utama karena kelas positif Dropout hanya 32,12% (tidak seimbang). Kalau cuma melihat accuracy, model yang menebak semua mahasiswa aman sudah dapat sekitar 67,9%. AP menilai keseimbangan precision dan recall di seluruh ambang potong sekaligus, yang cocok dengan skenario kita yaitu mengurutkan prioritas mahasiswa untuk ditawari bimbingan sukarela. Sebagai pendamping, saya tetap melaporkan ROC-AUC, Precision, Recall, F1 kelas Dropout, Brier score, ECE-10, serta calibration slope dan intercept."*

## 3. Baseline dan Manfaat Perbaikan Model (±1 menit)
- **Jawaban singkatmu:**  
  *"Baseline-nya `DummyClassifier(strategy='prior')` dengan Mean CV AP 0,3213 ± 0,0007 di Development Set (`n=3.539`), hampir sama dengan prevalensi Dropout. Seluruh model prediktif melampaui baseline secara besar (+0,43 sampai +0,50 poin AP). Gradient Boosting meraih AP tertinggi 0,8226 ± 0,0229, sedangkan Logistic Regression C=0,3 meraih 0,8219 ± 0,0218. Selisihnya cuma +0,0008 dan Logistic Regression menang di 3 dari 5 fold. Saya memilih Logistic Regression karena kompromi terbaik: celah Train-CV paling kecil di antara model pembelajar (+0,0256), slope kalibrasi 0,9817, koefisien log-odds mudah dijelaskan ke dosen wali, dan waktu fit 22,2 kali lebih cepat (0,1238 vs 2,7504 detik)."*

## 4. Risiko Generalisasi dan Keterbatasan Hasil (±1 menit)
- **Jawaban singkatmu:**  
  *"Model ini belum siap dipasang langsung di kampus Indonesia karena empat keterbatasan utama: (1) datanya berasal dari satu politeknik di Portugal (UCI #697) tanpa kolom tahun angkatan untuk validasi temporal; (2) partisi uji `n=885` bersifat historical held-out dari P11–P12, bukan blind test baru; (3) 17,95% mahasiswa berstatus Enrolled masih aktif saat data ditutup (right-censoring), yang menyumbang 25 dari 38 false positive (65,8%); dan (4) pada audit subkelompok, Recall perempuan (55,4%) lebih rendah dari laki-laki (71,0%), sementara penerima beasiswa (n_pos=19) dan internasional (n_pos=9) masih kekurangan sampel (`INSUFFICIENT_EVIDENCE`). Karena itu, model dilarang untuk sanksi/DO, beasiswa, kelulusan, penerimaan, atau pelabelan permanen."*

## 5. Rencana Pemantauan dan Pembaruan Model (±1 menit)
- **Jawaban singkatmu:**  
  *"Jika kelak dikembangkan menuju uji coba lokal di kampus Indonesia, langkah wajibnya adalah: (1) mengumpulkan data lokal berizin dengan cap waktu fitur yang jelas; (2) menguji secara temporal lintas angkatan (out-of-time / LOCO); (3) menangani status Enrolled memakai survival analysis; (4) menetapkan ulang ambang sesuai kuota layanan konseling; dan (5) memantau pergeseran distribusi fitur (data drift), kalibrasi probabilitas (Brier/ECE), serta keadilan antar-subkelompok setiap akhir semester untuk menentukan jadwal pelatihan ulang model."*

---

## Cek Cepat Penguasaan Kode Sebelum Viva
- **Split terkunci (`SEED=42`, stratified 3 kelas `Target`):** `UAS/03_Data_dan_Kode/src/data_loader.py`
- **Anti-leakage & `ColumnTransformer` (`28` -> `228` kolom):** `UAS/03_Data_dan_Kode/src/preprocessing.py`
- **Definisi 10 model & `5x3 Nested-CV`:** `UAS/03_Data_dan_Kode/src/models.py`
- **Unit test otomatis (`pytest 6/6`):** `UAS/03_Data_dan_Kode/tests/`
