# Audit Ketersediaan Fitur pada Titik Prediksi (Akhir Semester Pertama)

Audit ini memeriksa seluruh 36 kolom prediktor dalam dataset UCI ID `#697` (*Predict Students' Dropout and Academic Success*) terhadap titik waktu prediksi yang ditetapkan: **tepat setelah nilai Semester Pertama terbit** (sebelum mahasiswa menjalani Semester Kedua).

Ringkasan keputusan:
- **Dipakai (28 fitur):** 13 numerik, 6 biner, 9 kategorikal nominal.
- **Dikeluarkan (8 fitur):** 6 fitur akademik Semester Kedua (kebocoran temporal pasti) dan 2 fitur status pembayaran (cap waktu pembaruan tidak terdokumentasi di UCI `#697`, dikeluarkan secara konservatif).

## Tabel Audit Seluruh 36 Prediktor

| Feature | Jenis | Sumber | Tersedia pada waktu prediksi? | Potensi leakage | Keputusan |
|---|---|---|---|---|---|
| `Marital status` | Nominal | Administrasi pendaftaran | Ya (saat masuk) | Rendah | Dipakai |
| `Application mode` | Nominal | Administrasi pendaftaran | Ya (saat masuk) | Rendah | Dipakai |
| `Application order` | Numerik | Administrasi pendaftaran | Ya (saat masuk) | Rendah | Dipakai |
| `Course` | Nominal | Administrasi pendaftaran | Ya (saat masuk) | Rendah | Dipakai |
| `Daytime/evening attendance` | Biner | Administrasi pendaftaran | Ya (saat masuk) | Rendah | Dipakai |
| `Previous qualification` | Nominal | Riwayat pendidikan | Ya (saat masuk) | Rendah | Dipakai |
| `Previous qualification (grade)` | Numerik | Riwayat pendidikan | Ya (saat masuk) | Rendah | Dipakai |
| `Nacionality` | Nominal | Demografi pendaftaran | Ya (saat masuk) | Rendah | Dipakai |
| `Mother's qualification` | Nominal | Latar belakang keluarga | Ya (saat masuk) | Rendah | Dipakai |
| `Father's qualification` | Nominal | Latar belakang keluarga | Ya (saat masuk) | Rendah | Dipakai |
| `Mother's occupation` | Nominal | Latar belakang keluarga | Ya (saat masuk) | Rendah | Dipakai |
| `Father's occupation` | Nominal | Latar belakang keluarga | Ya (saat masuk) | Rendah | Dipakai |
| `Admission grade` | Numerik | Seleksi masuk | Ya (saat masuk) | Rendah | Dipakai |
| `Displaced` | Biner | Demografi pendaftaran | Ya (saat masuk) | Rendah | Dipakai |
| `Educational special needs` | Biner | Administrasi pendaftaran | Ya (saat masuk) | Rendah | Dipakai |
| `Debtor` | Biner | Administrasi keuangan | Tidak pasti (tanpa cap waktu) | Tinggi (berisiko mencerminkan tunggakan pasca-Sem 1 atau setelah berhenti) | Dikeluarkan |
| `Tuition fees up to date` | Biner | Administrasi keuangan | Tidak pasti (tanpa cap waktu) | Tinggi (berisiko mencatat status bayar di semester lanjut atau saat *dropout*) | Dikeluarkan |
| `Gender` | Biner | Demografi pendaftaran | Ya (saat masuk) | Rendah (risiko bias demografis diaudit terpisah) | Dipakai |
| `Scholarship holder` | Biner | Administrasi pendaftaran | Ya (awal studi; catatan: status beasiswa dapat berubah di semester lanjut) | Rendah-Sedang (dicatat sebagai batasan) | Dipakai |
| `Age at enrollment` | Numerik | Demografi pendaftaran | Ya (saat masuk) | Rendah | Dipakai |
| `International` | Biner | Demografi pendaftaran | Ya (saat masuk) | Rendah | Dipakai |
| `Curricular units 1st sem (credited)` | Numerik | Akademik Semester 1 | Ya (akhir Sem 1) | Rendah | Dipakai |
| `Curricular units 1st sem (enrolled)` | Numerik | Akademik Semester 1 | Ya (akhir Sem 1) | Rendah | Dipakai |
| `Curricular units 1st sem (evaluations)` | Numerik | Akademik Semester 1 | Ya (akhir Sem 1) | Rendah | Dipakai |
| `Curricular units 1st sem (approved)` | Numerik | Akademik Semester 1 | Ya (akhir Sem 1) | Rendah | Dipakai |
| `Curricular units 1st sem (grade)` | Numerik | Akademik Semester 1 | Ya (akhir Sem 1) | Rendah | Dipakai |
| `Curricular units 1st sem (without evaluations)` | Numerik | Akademik Semester 1 | Ya (akhir Sem 1) | Rendah | Dipakai |
| `Curricular units 2nd sem (credited)` | Numerik | Akademik Semester 2 | Tidak (masa depan) | Kritis (*temporal leakage*) | Dikeluarkan |
| `Curricular units 2nd sem (enrolled)` | Numerik | Akademik Semester 2 | Tidak (masa depan) | Kritis (*temporal leakage*) | Dikeluarkan |
| `Curricular units 2nd sem (evaluations)` | Numerik | Akademik Semester 2 | Tidak (masa depan) | Kritis (*temporal leakage*) | Dikeluarkan |
| `Curricular units 2nd sem (approved)` | Numerik | Akademik Semester 2 | Tidak (masa depan) | Kritis (*temporal leakage*) | Dikeluarkan |
| `Curricular units 2nd sem (grade)` | Numerik | Akademik Semester 2 | Tidak (masa depan) | Kritis (*temporal leakage*) | Dikeluarkan |
| `Curricular units 2nd sem (without evaluations)` | Numerik | Akademik Semester 2 | Tidak (masa depan) | Kritis (*temporal leakage*) | Dikeluarkan |
| `Unemployment rate` | Numerik | Indikator makroekonomi | Ya (tahun masuk) | Rendah | Dipakai |
| `Inflation rate` | Numerik | Indikator makroekonomi | Ya (tahun masuk) | Rendah | Dipakai |
| `GDP` | Numerik | Indikator makroekonomi | Ya (tahun masuk) | Rendah | Dipakai |

## Catatan Metodologis

1. Kolom `Target` hanya digunakan sebagai variabel respons (`label_dropout`) dan diuji oleh `tests/test_data.py` agar tidak pernah masuk ke daftar fitur `FEATURES_28`.
2. Keputusan mengeluarkan `Debtor` dan `Tuition fees up to date` bersifat konservatif. Jika di masa depan institusi memiliki catatan pembayaran bertanggal (per akhir Semester Pertama), kedua indikator tersebut dapat diuji kembali tanpa risiko kebocoran masa depan.
3. Implementasi daftar fitur dikunci secara terpusat di `src/student_dropout_ml/config.py` dan divalidasi oleh `tests/test_data.py`.
