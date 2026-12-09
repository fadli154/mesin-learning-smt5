# Laporan Audit Data dan Ketersediaan Fitur (`data_audit.md`)

## 1. Profil Umum dan Integritas Dataset
* **[FAKTA]:** Sumber data adalah *Predict Students' Dropout and Academic Success* (UCI Machine Learning Repository ID `#697`, DOI `10.24432/C5MC89`, lisensi **CC BY 4.0**), diterbitkan oleh Realinho et al. (*Data*, 2022, `7(11)`, 146, DOI `10.3390/data7110146`).
* **[FAKTA]:** Berkas lokal `data/raw/dataset-asli.csv` berukuran `533.230` byte, *hash* SHA-256 LF `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`, cocok identik dengan arsip resmi UCI ZIP (`data.csv`).
* **[FAKTA]:** Dimensi dataset adalah `4.424` baris x `37` kolom (`0` nilai hilang, `0` baris duplikat identik). Header kolom `Daytime/evening attendance\t` pada file mentah memiliki karakter tab di ujung dan dinormalisasi di memori oleh `src/data_loader.py` tanpa mengubah berkas mentah.

## 2. Verifikasi Unit Analisis, Kamus Data, dan Kombinasi Nilai Ekonomi
* **[FAKTA]:** Tidak ada kolom pengenal individu (`student_id`), tahun ajaran masuk, ataupun cap waktu kronologis eksplisit pada dataset publik ini. Pengelompokan terhadap triplet indikator makroekonomi (`Unemployment rate`, `Inflation rate`, `GDP`) menghasilkan **sepuluh kombinasi unik nilai indikator ekonomi dalam dataset** (masing-masing berjumlah `362` hingga `571` baris).
* **[BATASAN]:** Karena sumber data publik tidak mencantumkan kolom tahun atau periode penerimaan, sepuluh kombinasi nilai indikator ekonomi tersebut **tidak diklaim secara pasti** sebagai jumlah gelombang penerimaan mahasiswa. Ketiadaan duplikat baris identik mendukung asumsi kerja bahwa satu baris mewakili satu observasi mahasiswa unik, namun pemisahan kronologis antarkohort waktu tidak dapat dilakukan.
* **[PERBAIKAN KAMUS DATA]:** Pada `data/data_dictionary.csv` (16 kolom untuk seluruh 37 atribut), fitur numerik mencatat `min_val`, `max_val`, `mean_val`, dan `mode_val`, sedangkan seluruh fitur kategorikal nominal, biner, serta `Target` diset `NA` pada `min_val`, `max_val`, dan `mean_val` serta dilengkapi daftar `categories` dan `mode_val` agar kategori berkode angka tidak diasumsikan memiliki urutan numerik.

## 3. Audit Definisi Target dan *Right-Censoring*
* **[FAKTA]:** Kolom `Target` asli memiliki 3 kategori: `Graduate` (`2.209` baris; `49,93%`), `Dropout` (`1.421` baris; `32,12%`), dan `Enrolled` (`794` baris; `17,95%`). Pemetaan biner utama mendefinisikan `label_dropout = (Target == "Dropout").astype(int)` (`1.421` positif vs. `3.003` negatif).
* **[INTERPRETASI]:** Mahasiswa `Enrolled` masih aktif kuliah ketika pengumpulan data ditutup sehingga hasil akhirnya belum diketahui (*right-censoring*). Model utama memprediksi status `Dropout` vs. bukan `Dropout` saat pengamatan berakhir, bukan memprediksi kelulusan akhir secara pasti. Dampak pencampuran kelas `Enrolled` dieksplorasi secara terpisah pada subset Dev/Test terkunci (`outputs/tables/10_sensitivity_no_enrolled.csv`).

## 4. Audit Ketersediaan Fitur (Pencegahan *Temporal Leakage*)
Seluruh 37 kolom diaudit berdasarkan titik waktu prediksi (**akhir Semester Pertama**) dan dicatat rinci di `data/data_dictionary.csv`:
* **`28` fitur dipertahankan:** `13` numerik (pendaftaran, indikator ekonomi saat masuk, dan 6 metrik akademik Semester 1), `6` biner kategorikal saat masuk (`Daytime/evening attendance`, `Displaced`, `Educational special needs`, `Gender`, `Scholarship holder`, `International`), serta `9` kategorikal nominal berkode integer tak berurutan saat masuk (`Marital status`, `Application mode`, `Course`, `Previous qualification`, `Nacionality`, pendidikan & pekerjaan orang tua).
* **`6` fitur Semester Kedua dikeluarkan:** Seluruh kolom `Curricular units 2nd sem (...)` belum terjadi ketika prediksi dini dibuat pada akhir Semester Pertama (*temporal leakage*).
* **`2` kolom pembayaran dikeluarkan secara konservatif:** `Debtor` dan `Tuition fees up to date` tetap dikeluarkan mengikuti P11–P13 karena dokumentasi publik tidak menjamin status tunggakan tercatat khusus sebelum akhir Semester Pertama.
* **`1` kolom target (`Target`):** Hanya dipakai membentuk `label_dropout` dan stratifikasi awal; dilarang keras masuk matriks fitur dan dijaga oleh `validate_feature_columns()`.

## 5. Anomali Nilai dan Catatan Domain
* **[FAKTA]:** Terdeteksi `0` kasus di mana `Curricular units 1st sem (approved) > Curricular units 1st sem (enrolled)`. Sebanyak `180` mahasiswa tercatat mengambil `0` SKS pada Semester 1, `718` mahasiswa memiliki nilai rata-rata Semester 1 = `0,0`, dan `1` baris memiliki `Application order = 0`.
* **[TINDAKAN]:** Nilai nol tersebut dipertahankan sebagai kondisi administratif yang valid, sedangkan kode kategori tak berurutan pada `9` fitur nominal diubah via `OneHotEncoder(handle_unknown="ignore")` di dalam `Pipeline`.
