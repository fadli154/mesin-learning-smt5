# Script Presentasi P15 & Tanya Jawab (Ringkas & Mudah Dipahami)

**Identitas:** Fadli Hifziansyah (`241730042` | Informatika 5B)  
**Target Waktu:** Presentasi 6–8 menit (10 slide) + Demo 3 menit + Tanya Jawab 5 menit  
**Rekan Tanya Jawab:** Ferdi Ahyana Yusri (`241730039`)

---

## Pegangan Istilah Singkat (Kalau Ditanya)

- **Dropout:** Mahasiswa berhenti kuliah sebelum lulus.
- **Data leakage:** Model tidak sengaja "mencontek" data masa depan yang belum ada saat prediksi dibuat.
- **Baseline (Dummy):** Model tebakan polos sesuai rata-rata data, dipakai sebagai pembanding awal.
- **Average Precision (AP):** Skor 0–1 untuk mengukur ketepatan menangkap mahasiswa berisiko tanpa banyak salah tuduh (makin dekat 1, makin baik).
- **Pipeline:** Paket kerja tertutup agar proses merapikan data hanya belajar dari data latih, bukan data ujian.
- **Right-censoring (`Enrolled`):** Mahasiswa yang masih aktif kuliah saat data ditutup, jadi hasil akhirnya belum diketahui.

---

## Bagian 1: Script Bicara 10 Slide (Ringkas & Langsung ke Inti)

### Slide 1 — Judul & Ringkasan (0:25)
Selamat pagi/siang, Pak/Bu dan teman-teman. Saya Fadli Hifziansyah, NIM 241730042. Proyek saya membahas cara mendeteksi lebih awal mahasiswa yang berisiko *dropout*, cukup dari data sampai akhir Semester Pertama. Dari perbandingan beberapa model, saya memilih *Logistic Regression* `C=0,3` sebagai model acuan dengan skor *AP* 0,8219. Tujuannya untuk mengurutkan prioritas tawaran bimbingan sukarela, bukan menentukan nasib mahasiswa.

### Slide 2 — Masalah & Keputusan (0:35)
Masalah utamanya soal waktu. Setelah nilai Semester 1 keluar dan sebelum Semester 2 mulai, dosen wali atau unit konseling perlu tahu siapa yang lebih dulu ditawari bimbingan. Karena kapasitas layanan terbatas, skor model membantu menyusun prioritas. Keputusan tetap di tangan manusia, karena kalau mahasiswa berisiko terlewat (*false negative*), dia kehilangan bantuan; sebaliknya kalau salah menandai mahasiswa yang aman (*false positive*), waktu konseling terbuang.

### Slide 3 — Data & Batasannya (0:35)
Saya memakai data publik UCI nomor 697 dari satu politeknik di Portugal, sebanyak 4.424 mahasiswa dan 37 kolom, bersih tanpa data kosong atau ganda. Sekitar 32,1% berstatus *Dropout*, 49,9% *Graduate*, dan 18% *Enrolled*. Untuk model dua kelas, *Dropout* jadi kelas positif, sementara *Graduate* dan *Enrolled* digabung jadi nol. Catatannya, kelompok *Enrolled* ini masih aktif saat data ditutup, jadi belum tentu pasti lulus.

### Slide 4 — Pembagian Data & Anti-Leakage (0:45)
Data dibagi proporsional 80:20 (`seed=42`) menjadi 3.539 data pengembangan dan 885 data uji. Agar model tidak mencontek masa depan, saya hanya memakai 28 informasi Semester Pertama. Enam nilai Semester Kedua dan dua status pembayaran (*Debtor* serta *Tuition fees up to date*) dibuang karena tidak ada tanggal pencatatannya. Semua tahap merapikan data dibungkus di dalam `Pipeline`. Satu hal yang perlu saya sampaikan jujur: 885 data uji ini pernah dipakai di Pertemuan 11 dan 12, jadi di tahap UAS ini statusnya data uji historis, bukan ujian baru yang steril, dan seluruh pemilihan model dilakukan di 3.539 data pengembangan.

### Slide 5 — Patokan Awal & Cara Uji (0:40)
Patokan awalnya memakai `DummyClassifier` dengan *AP* 0,3213, hampir sama dengan proporsi *dropout* 32,1%. Saya memakai *Average Precision* karena jumlah kelasnya tidak seimbang. Model yang dibandingkan adalah *Logistic Regression*, *Decision Tree*, *Random Forest*, *Gradient Boosting*, dan *MLP*, semuanya diuji pakai *5-fold cross-validation* di data pengembangan. Batasnya, jumlah setelan yang dicoba tiap model memang tidak sama persis. Untuk `C=0,3`, nilainya berasal dari eksplorasi Pertemuan 12, lalu saat diuji ulang di data pengembangan saja, nilai ini menang di 4 dari 5 lipatan.

### Slide 6 — Hasil Utama (0:50)
Di grafik kiri, semua model jauh melampaui patokan *Dummy* di 0,3213. *Gradient Boosting* meraih rata-rata *AP* tertinggi 0,8226, disusul sangat rapat oleh *Logistic Regression* `C=0,3` sebesar 0,8219. Selisihnya cuma 0,0008, dan per lipatan *Logistic Regression* unggul di 3 dari 5 uji sedangkan *Gradient Boosting* unggul di 2 uji. Karena tidak ada uji signifikansi formal, selisih tipis ini tidak saya anggap perbedaan yang signifikan. *Brier score* keduanya juga hampir sama, 0,1194 dan 0,1198.

### Slide 7 — Analisis Kesalahan & Subkelompok (0:50)
Pada 885 data uji historis, model tetap bisa meleset. Contohnya kasus 801: dia lulus semua 8 mata kuliah di Semester 1 sehingga peluang risikonya cuma 2,3%, padahal akhirnya *dropout* karena faktor di luar nilai yang tidak ada di data. Sebaliknya, kasus 535 berstatus *Enrolled* tapi diberi risiko 94,9%. Nyatanya, 25 dari 38 *false positive* berasal dari kelompok *Enrolled* (65,8%) yang memang belum selesai kuliah. Di grafik kiri, tingkat deteksi (*recall*) perempuan 55,4% lebih rendah daripada laki-laki 71,0%. Pada penerima beasiswa angkanya 31,6%, tetapi kasus *dropout*-nya cuma 19 orang sehingga datanya belum cukup untuk menyimpulkan.

### Slide 8 — Rekomendasi (0:40)
Saya merekomendasikan *Logistic Regression* `C=0,3` sebagai model acuan karena kompromi terbaik: skornya hampir sama dengan *Gradient Boosting*, selisih skor latih-ujinya lebih kecil, bobot faktornya mudah dibaca dosen wali, dan waktu latihnya sekitar 22 kali lebih cepat (0,124 detik lawan 2,750 detik). Skor ini hanya dipakai untuk menyusun prioritas tawaran bimbingan sukarela. Batas 0,50 di laporan hanya standar evaluasi, sehingga kalau diterapkan harus disesuaikan dengan kapasitas konselor kampus.

### Slide 9 — Risiko, Keterbatasan, & Etika (0:40)
Prototipe ini belum siap langsung dipakai di kampus Indonesia karena datanya berasal dari satu institusi di Portugal, belum ada uji lintas angkatan atau lintas kampus, dan status *Enrolled* masih tersensor kanan. Karena itu, model dilarang keras dipakai untuk keputusan otomatis seperti DO, sanksi, pencabutan beasiswa, seleksi masuk, kelulusan, atau cap permanen mahasiswa. Dalam pengerjaannya, AI membantu merapikan kode, dokumentasi, dan audit, sementara seluruh angka berasal dari eksekusi program yang saya verifikasi sendiri.

### Slide 10 — Kesimpulan & Transisi Demo (0:30)
Singkatnya, *Logistic Regression* `C=0,3` adalah model acuan yang seimbang untuk pemetaan risiko awal, tetapi belum menggantikan penilaian manusia. Langkah lanjutan paling penting adalah menguji ulang model pada data kampus Indonesia lintas angkatan dan melacak kelompok *Enrolled* secara jangka panjang. Setelah ini saya tunjukkan demo singkatnya lewat file notebook.

---

## Bagian 2: Script Demo Pipeline (Maks. 3 Menit — Langkah demi Langkah)

Buka `241730042_Fadli_Hifziansyah_Demo_Pipeline_P15.ipynb` (di VS Code / Jupyter / Google Colab), lalu tekan **Run All** di awal. Sambil berjalan atau sambil menggulir outputnya, jelaskan per bagian dengan alur berikut:

### Langkah 1 — Pembuka & Cek Keaslian Data (0:00 – 0:35)
- **Yang ditunjuk di layar:** Output Sel 1 (`SHA-256 LF`, `4,424 baris x 37 kolom`, tabel distribusi `Target`).
- **Yang kamu ucapkan:**  
  *"Untuk demo, saya tidak menampilkan kode panjang, tapi langsung menjalankan satu notebook mandiri yang bisa dibuka di laptop lokal maupun Google Colab. Di Bagian 1 ini, program otomatis membaca dataset publik UCI 697 dan mengecek keaslian filenya lewat sidik jari SHA-256. Terlihat datanya utuh: 4.424 mahasiswa, 37 kolom, tanpa data kosong dan tanpa data ganda, dengan proporsi Dropout sekitar 32,12% dan Enrolled 17,95%."*

### Langkah 2 — Pembagian Data & Pencegahan Leakage (0:35 – 1:10)
- **Yang ditunjuk di layar:** Output Sel 2 (`28 fitur`, `Development Set : 3,539`, `Historical Test : 885`).
- **Yang kamu ucapkan:**  
  *"Di Bagian 2, program menyaring fitur agar model tidak mencontek masa depan. Hanya 28 informasi Semester Pertama yang dipakai, sedangkan 6 nilai Semester Kedua, 2 status pembayaran, dan kolom Target otomatis dibuang. Setelah itu data dibagi 80 banding 20 menjadi 3.539 data pengembangan untuk melatih model, dan 885 data uji historis yang sengaja tidak disentuh sama sekali dalam demo ini."*

### Langkah 3 — Pipeline, Model Tersimpan `.joblib`, & Uji Baseline (1:10 – 1:50)
- **Yang ditunjuk di layar:** Output Sel 3 (`Waktu fit ~0,1 detik`, `228 kolom`, `model_logreg_c03_p15.joblib`, dan tabel perbandingan `0,3213` vs `0,8219`).
- **Yang kamu ucapkan:**  
  *"Di Bagian 3, semua tahap merapikan data dan model Logistic Regression C=0,3 saya bungkus jadi satu Pipeline, lalu hasil modelnya disimpan ke file `model_logreg_c03_p15.joblib` berukuran sekitar 10 KB. Waktu latihnya sangat singkat, di bawah 0,2 detik. Di tabel ini juga terlihat uji langsung 5-fold cross-validation pada 3.539 data pengembangan: patokan polos Dummy mendapat AP 0,3213, sedangkan model acuan kita mendapat 0,8219, sama persis dengan yang saya tampilkan di Slide 6."*

### Langkah 4 — Simulasi 3 Profil Mahasiswa Buatan & Grafik Risiko (1:50 – 2:30)
- **Yang ditunjuk di layar:** Tabel hasil & grafik batang horizontal di Bagian 4 (Profil A `62,9%`, Profil B `43,4%`, Profil C `6,9%`).
- **Yang kamu ucapkan:**  
  *"Di Bagian 4, program memuat ulang file model `model_logreg_c03_p15.joblib` tadi untuk mencoba memprediksi. Demi menjaga privasi, kita tidak memakai data mahasiswa nyata, melainkan 3 profil buatan. Pada Profil A, mahasiswa mengambil 6 mata kuliah di Semester 1, baru lulus 2 dengan nilai rata-rata 9,0: model memperkirakan risiko dropout 62,9%, sehingga muncul di prioritas atas tawaran konsultasi sukarela. Pada Profil B yang lulus 3 mata kuliah risikonya turun ke 43,4%, dan pada Profil C yang lulus semua dengan nilai 13,5 risikonya hanya 6,9%. Sekali lagi, angka ini hanya contoh cara kerja sistem, bukan vonis atau label pasti."*

### Langkah 5 — Alasan Skor Naik/Turun & Penutup Demo (2:30 – 3:00)
- **Yang ditunjuk di layar:** Grafik bobot *log-odds* di Bagian 5 (batang hijau menurunkan risiko, batang oranye menaikkan risiko).
- **Yang kamu ucapkan:**  
  *"Terakhir di Bagian 5, ini alasan kenapa Logistic Regression mudah dipakai dosen wali. Kita bisa melihat langsung faktor apa yang menurunkan risiko, ditandai batang hijau seperti jumlah mata kuliah yang lulus dan nilai rata-rata Semester 1, dan faktor yang menaikkan skor di batang oranye. Jadi dosen wali bukan cuma dikasih angka, tapi juga tahu konteksnya untuk diajak berdiskusi dengan mahasiswa. Sekian demo dari saya, terima kasih."*

### Jalur Cadangan Jika Error / Laptop Bermasalah
- Jika saat *Run All* muncul kendala teknis, jangan panik: seluruh tabel dan grafik di notebook ini **sudah tersimpan** dari eksekusi bersih sebelumnya. Cukup gulir (*scroll*) dari Bagian 1 sampai 5 sambil mengatakan jujur: *"Ini output eksekusi yang sudah saya jalankan dan verifikasi sebelumnya."*

---

## Bagian 3: Pertanyaan untuk Ferdi (`241730039`) & Jawaban Singkatmu

Minta Ferdi pilih **2 pertanyaan saja** untuk sesi tanya jawab 5 menit:

### 1. Kenapa pilih Logistic Regression, bukan Gradient Boosting yang skornya 0,8226?
- **Tanya Ferdi:** *"Di Slide 6 kan skor Gradient Boosting paling tinggi (0,8226), sementara Logistic Regression 0,8219. Kenapa kamu tetap pilih Logistic Regression?"*
- **Jawabmu:** "Selisihnya cuma 0,0008, sangat tipis, dan *Logistic Regression* justru unggul di 3 dari 5 lipatan uji. Saya memilihnya karena cara kerjanya mudah dijelaskan ke dosen wali, tidak gampang menghafal data latih, dan proses latihnya 22 kali lebih cepat."

### 2. Kenapa data tunggakan SPP (`Debtor` & `Tuition fees`) dibuang?
- **Tanya Ferdi:** *"Di Slide 4 kamu membuang dua data pembayaran. Padahal masalah biaya sering bikin mahasiswa putus kuliah. Kenapa dibuang?"*
- **Jawabmu:** "Di data sumber, tidak ada tanggal kapan status tunggakan itu dicatat. Kalau tunggakan baru dicatat setelah mahasiswa berhenti, memasukkannya bakal jadi *data leakage* atau mencontek masa depan. Lebih aman dibuang dulu supaya semua fitur benar-benar tersedia di akhir Semester 1."

### 5. Apakah model ini bisa langsung dipakai di kampus kita?
- **Tanya Ferdi:** *"Kalau kampus kita di Indonesia mau pakai ini semester depan, apakah bisa langsung dipasang?"*
- **Jawabmu:** "Belum bisa, karena datanya dari satu politeknik di Portugal yang sistemnya berbeda. Wajib dilatih dan diuji ulang dulu pakai data lokal lintas angkatan, diatur batas deteksinya sesuai kuota konselor, dan tetap hanya untuk menawarkan bimbingan sukarela."
