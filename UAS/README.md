# Proyek UAS Pembelajaran Mesin — Prediksi Dini Dropout Mahasiswa

**Judul Penelitian:** Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama  
**Penulis:** Fadli Hifziansyah | NIM `241730042` | Kelas `5 INF B` | Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten  
**Target Jurnal:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (SINTA 4) — status: `Draf penelitian / belum disubmit`

---

## Struktur Folder yang Rapi & Mudah Dipahami

Seluruh berkas duplikat, cadangan lama, dan *cache* telah dibersihkan. Folder `UAS/` kini dibagi menjadi **5 folder bernomor** sesuai alur pembacaan:

```text
UAS/
├── README.md                                  Panduan ini
├── 01_Artikel_Ilmiah/                         Naskah final & referensi
│   ├── 241730042_Fadli_Hifziansyah_Artikel_UAS.pdf      Naskah final PDF (15 halaman Word COM)
│   ├── 241730042_Fadli_Hifziansyah_Artikel_UAS.docx     Naskah final Word (siap edit)
│   ├── 241730042_Fadli_Hifziansyah_Artikel_UAS.md       Naskah versi Markdown
│   ├── Template_Jurnal_KONSTELASI.docx                  Templat resmi jurnal
│   ├── Daftar_Referensi_Terverifikasi.csv               30 rujukan IEEE terverifikasi
│   └── Daftar_Referensi.bib                             Daftar pustaka format BibTeX
├── 02_Notebook/                               Notebook penelitian & tugas
│   ├── 241730042_Fadli_Hifziansyah_UAS_Pembelajaran_Mesin.ipynb   Notebook resmi UAS (tereksekusi bersih)
│   └── 04_TUGAS_P16_Pemeriksaan_Akhir_Artikel_dan_Bukti_Publikasi.ipynb  Templat tugas P16 dosen
├── 03_Data_dan_Kode/                          Dataset publik, kode sumber, & pengujian
│   ├── data/                                            Dataset UCI #697 (CC BY 4.0) & checksum SHA-256
│   ├── src/                                             Modul Python (config, data_loader, preprocessing, models, evaluation)
│   ├── scripts/                                         Skrip eksperimen CV, Nested-CV, benchmark, & audit MLP
│   ├── tests/                                           Unit test otomatis (pytest)
│   ├── requirements.txt & requirements_lock.txt         Kebutuhan pustaka Python
│   └── konfigurasi_eksperimen.json & environment.json   Konfigurasi seed & lingkungan
├── 04_Hasil_Eksperimen/                       Seluruh luaran angka & visualisasi
│   ├── gambar/                                          5 grafik berwarna 300 DPI (Gambar 01–05)
│   ├── tabel/                                           9 tabel CSV hasil analisis (Tabel 01–09)
│   └── mentah_cv/                                       Output mentah 5-fold CV, 5x3 Nested-CV, & benchmark waktu
└── 05_Dokumentasi_dan_Audit/                  Tata kelola, etika, & laporan audit
    ├── Model_Card.md                                    Ruang lingkup, keterbatasan, & 5 larangan otomatis
    ├── Pernyataan_Penggunaan_AI.md                      Transparansi bantuan AI (Antigravity & ChatGPT)
    ├── Pernyataan_Kontribusi_Penulis.md                 Pernyataan kontribusi penulis
    ├── Tindakan_Penulis_Sebelum_Kumpul.md               Daftar konfirmasi akhir penulis (ACT-01..06)
    ├── Matriks_Klaim_dan_Bukti.csv                      Keterlacakan 17 klaim artikel -> bukti
    ├── Keputusan_Pemilihan_Model.md                     Alasan pemilihan LogisticRegression (C=0,3)
    ├── Audit_Referensi_30_Rujukan.md                    Audit 30 rujukan IEEE (90,0% jurnal)
    ├── Audit_Penggunaan_Test_Set.md                     Pengungkapan jujur riwayat Test Set P11–P12
    ├── Audit_Kepatuhan_UAS.md                           Evaluasi jujur 10 kriteria UAS
    └── Laporan_Kualitas_Akhir.md                        Ringkasan konsolidasi seluruh hasil
```

---

## Cara Menjalankan Pengujian Otomatis

Dari folder `UAS/03_Data_dan_Kode/`:

```powershell
pytest tests/ -v
```

Untuk mengunduh ulang dataset publik UCI `#697` atau menjalankan ulang eksperimen dari awal:

```powershell
python scripts/download_data.py
python scripts/run_cv.py
python scripts/run_harmonized_nested_cv.py
python scripts/run_benchmark.py
```

*(Catatan: Arsip cadangan historis lengkap sebelum pembersihan tetap tersimpan aman di `UAS_Research_Archive.zip` pada folder utama proyek.)*
