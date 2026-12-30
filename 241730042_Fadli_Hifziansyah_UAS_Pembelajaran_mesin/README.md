# Proyek UAS Pembelajaran Mesin — Prediksi Dini Dropout Mahasiswa

**Judul Artikel:** Prediksi Dini Dropout Mahasiswa Semester Pertama: Komparasi Regresi Logistik, Ansambel Pohon, dan MLP  
**Penulis Pertama (*Corresponding Author*):** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, `241730042.fadlihifziansyah@uinbanten.ac.id`)  
**Penulis Kedua:** Ahmad Tabrani (`ahmad.tabrani@uinbanten.ac.id`)  
**Afiliasi:** Program Studi Informatika, Universitas Islam Negeri Sultan Maulana Hasanuddin Banten, Serang, Indonesia  
**Jurnal Sasaran:** *Jurnal Buana Informatika (JBI)* — Fakultas Teknologi Industri, Universitas Atma Jaya Yogyakarta (**SINTA 4**, P-ISSN `2087-2534`, E-ISSN `2089-7642`, OJS: https://ojs.uajy.ac.id/index.php/jbi)  
**Status Submission OJS:** **`SUBMITTED`** pada **31 Desember 2026** | **OJS Submission ID: `17758`** | Akun: `hifziansyah` | Berkas: `ARTICLE_JOURNAL_ANONYMIZED.docx` (File ID `60781`) | Tahap: **`Submission` (*Pre-Review*)** | Bukti: `05_Dokumentasi_dan_Audit/Bukti_Submission_OJS_JBI_17758.png`  
**Dataset Publik:** *Predict Students' Dropout and Academic Success* (UCI Machine Learning Repository ID `697`, Lisensi `CC BY 4.0`, DOI: `10.24432/C5MC89`, URL: https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success)

---

## Pemetaan Luaran UAS

| Luaran UAS | Lokasi dalam Paket |
|---|---|
| Artikel ilmiah format DOCX sesuai template JBI | `01_Artikel_Ilmiah/241730042_Fadli_Hifziansyah_Artikel_UAS.docx` |
| Artikel ilmiah format PDF | `01_Artikel_Ilmiah/241730042_Fadli_Hifziansyah_Artikel_UAS.pdf` |
| Notebook UAS final tereksekusi lengkap (eksperimen, hasil, grafik, & bukti submit OJS tertanam) | `02_Notebook/241730042_Fadli_Hifziansyah_UAS_Pembelajaran_Mesin.ipynb` |
| Paket reproducibility (`README`, `requirements`, data & tautan resmi, kode modular, unit test, output CSV/PNG) | `README.md`, `03_Data_dan_Kode/`, `04_Hasil_Eksperimen/` |
| *Model Card* & keterlacakan klaim–bukti | `05_Dokumentasi_dan_Audit/Model_Card.md`, `05_Dokumentasi_dan_Audit/Matriks_Klaim_dan_Bukti.csv` |
| Bukti status artikel (*submission* OJS ID `17758`) | `05_Dokumentasi_dan_Audit/Bukti_Submission_OJS_JBI_17758.png`, `05_Dokumentasi_dan_Audit/Status_Artikel_dan_Bukti_Submission_OJS.md` |
| Pernyataan kontribusi individual dan penggunaan AI | `05_Dokumentasi_dan_Audit/Pernyataan_Kontribusi_Penulis.md` |

---

## Struktur Folder Proyek

```text
241730042_Fadli_Hifziansyah_UAS_Pembelajaran_Mesin/
├── README.md                                                     Panduan reproduksibilitas & struktur proyek
├── .gitignore                                                    Pengecualian berkas sementara/kredensial
├── 01_Artikel_Ilmiah/                                            Naskah artikel ilmiah & daftar pustaka
│   ├── 241730042_Fadli_Hifziansyah_Artikel_UAS.docx              Naskah final format JBI (Word, 2 penulis, 18 hal.)
│   ├── 241730042_Fadli_Hifziansyah_Artikel_UAS.pdf               Naskah final PDF hasil ekspor resmi Word COM
│   ├── 241730042_Fadli_Hifziansyah_Artikel_UAS.md                Salinan naskah versi Markdown
│   ├── Template_Jurnal_Buana_Informatika.docx                    Template resmi Jurnal Buana Informatika (2026)
│   ├── Daftar_Referensi.bib                                      35 rujukan IEEE terverifikasi (BibTeX)
│   └── Daftar_Referensi_Terverifikasi.csv                        Tabel audit 35 rujukan (80,0% jurnal 2023–2026 + 1 JBI)
├── 02_Notebook/                                                  Notebook utama reproduksibilitas UAS
│   └── 241730042_Fadli_Hifziansyah_UAS_Pembelajaran_Mesin.ipynb  Notebook lengkap tereksekusi bersih (0 error, dual lokal & Colab)
├── 03_Data_dan_Kode/                                             Dataset publik, kode sumber modular, & unit test
│   ├── data/                                                     Dataset UCI #697 (CC BY 4.0) & checksum SHA-256
│   ├── src/                                                      Modul Python (config, data_loader, preprocessing, models, evaluation)
│   ├── scripts/                                                  Skrip eksperimen CV, Nested-CV, benchmark, & audit MLP
│   ├── tests/                                                    Pengujian unit otomatis (pytest)
│   ├── requirements.txt & requirements_lock.txt                  Kebutuhan paket & versi lingkungan Python
│   └── konfigurasi_eksperimen.json & environment.json            Konfigurasi random seed (42) & metadata runtime
├── 04_Hasil_Eksperimen/                                          Seluruh tabel CSV & grafik hasil eksperimen
│   ├── gambar/                                                   5 grafik berwarna resolusi tinggi (Gambar 01–05)
│   ├── tabel/                                                    9 tabel CSV hasil evaluasi & audit (Tabel 01–09)
│   └── mentah_cv/                                                Output mentah 5-fold CV, 5x3 Nested-CV, & benchmark
└── 05_Dokumentasi_dan_Audit/                                     Tata kelola model, bukti submission, & keterlacakan bukti
    ├── Bukti_Submission_OJS_JBI_17758.png                        Tangkapan layar resmi bukti submission OJS JBI (ID 17758)
    ├── Status_Artikel_dan_Bukti_Submission_OJS.md                Ringkasan resmi status submission & metadata OJS JBI
    ├── Model_Card.md                                             Model card lengkap, keterbatasan, & batas penggunaan
    ├── Matriks_Klaim_dan_Bukti.csv                               Pemetaan setiap klaim artikel ke berkas bukti
    └── Pernyataan_Kontribusi_Penulis.md                          Kontribusi penulis pertama, penulis kedua, & transparansi AI
```

---

## Cara Menjalankan Ulang Proyek

### 1. Instalasi Lingkungan
```powershell
cd 03_Data_dan_Kode
pip install -r requirements.txt
```

### 2. Verifikasi Unit Test (`pytest`)
```powershell
cd 03_Data_dan_Kode
pytest tests/ -v
```

### 3. Reproduksi Eksperimen Inti dari Awal
```powershell
cd 03_Data_dan_Kode
python scripts/download_data.py
python scripts/run_cv.py
python scripts/run_harmonized_nested_cv.py
python scripts/run_benchmark.py
python scripts/audit_mlp_warnings.py
```

### 4. Menjalankan Notebook UAS (Lokal maupun Google Colab)
- **Lokal (Jupyter / VS Code):** Buka `02_Notebook/241730042_Fadli_Hifziansyah_UAS_Pembelajaran_Mesin.ipynb`, lalu pilih **Restart & Run All**.
- **Google Colab (Mandiri):** Unggah langsung berkas `.ipynb` ke Google Colab dan pilih **Runtime → Run all**. Notebook otomatis mendeteksi mode `COLAB_STANDALONE`, mengunduh dataset publik resmi UCI `#697` (`CC BY 4.0`), memverifikasi checksum SHA-256, dan menjalankan seluruh eksperimen tanpa *error*.
