# Paket Artikel Ilmiah UAS Pembelajaran Mesin

**Judul:** Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama
**Penulis:** Fadli Hifziansyah (241730042, 5 INF B)
**Status:** draf siap kirim ke KONSTELASI (belum disubmit)

## Isi folder

```text
UAS/output/
├── README.md                        ← berkas ini
├── 01_WORKSPACE_AUDIT.md            inventaris workspace dan sumber angka
├── 02_SKILL_USAGE_AUDIT.md          skill yang dipakai dan penerapannya
├── 03_TEMPLATE_STYLE_AUDIT.md       aturan template KONSTELASI
├── 04_CLAIM_EVIDENCE_MATRIX.csv     klaim artikel → berkas bukti
├── 05_REFERENCE_AUDIT.md            audit 25 rujukan (salinan: reference_audit.md)
├── references_verified.csv          metadata rujukan terverifikasi
├── references.bib                   BibTeX
├── manuscript/
│   ├── Artikel_Ilmiah_UAS_Final.docx   naskah utama (dibangun di atas salinan Template.docx)
│   ├── Artikel_Ilmiah_UAS_Final.pdf    ekspor Word, 15 halaman
│   └── Artikel_Ilmiah_UAS_Final.md     versi teks
├── figures/                         4 gambar 300 DPI
├── tables/                          7 tabel publikasi (CSV, presisi penuh)
├── experiments/                     eksperimen ekstensi ansambel pohon + hasil mentah
├── scripts/                         skrip build gambar, naskah, inspeksi, ekspor PDF
└── audits/                          audit ilmiah, sitasi, bahasa, format, kepatuhan, laporan akhir
```

## Asal angka

- Data: `dataset-asli.csv` (UCI ID 697, CC BY 4.0, 4.424 baris × 37 kolom).
- Pipeline, fitur, split, dan model dasar: `Pertemuan 14/241730042_Fadli_Hifziansyah_Proyek_P14/src/`.
- Random Forest, Gradient Boosting, dan perbandingan ulang semua model pada fold yang sama: `experiments/run_uas_ensemble_extension.py`. Skrip ini hanya membaca proyek P14 dan menulis ke `experiments/`.

## Cara membangun ulang (Windows, PowerShell)

Jalankan dari root workspace `c:\fadli\smt5\mesin-learning`, memakai lingkungan Python yang sama dengan proyek P14 (Python 3.14, scikit-learn 1.9.1; lihat `requirements-lock.txt` P14) ditambah `matplotlib` dan `python-docx`.

```powershell
# 1. Eksperimen (±10 menit pada AMD Ryzen 7 7435HS)
python UAS\output\experiments\run_uas_ensemble_extension.py

# 2. Gambar dan tabel publikasi
python UAS\output\scripts\build_uas_figures_and_tables.py
python UAS\output\scripts\fix_fig2_fig4.py

# 3. Naskah .md dan .docx (berisi gerbang otomatis: jumlah kata abstrak, urutan sitasi, frasa terlarang)
python UAS\output\scripts\build_uas_manuscript.py

# 4. Ekspor PDF dan hitung halaman (butuh Microsoft Word)
powershell -ExecutionPolicy Bypass -File UAS\output\scripts\export_pdf_word.ps1
```

Catatan: skrip memakai path absolut `c:\fadli\smt5\mesin-learning`. Jika folder dipindah, ubah konstanta `WORKSPACE`/`WORKSPACE_ROOT` di bagian atas skrip. Waktu komputasi akan berbeda di perangkat lain; metrik model seharusnya sama karena seluruh seed dikunci.

## Penggunaan AI

Antigravity membantu menjalankan eksperimen ekstensi, membuat gambar, menyusun dan menata naskah, serta menulis audit. ChatGPT dipakai untuk menyusun prompt dan meninjau metodologi. Penulis bertanggung jawab memeriksa dan memahami seluruh isi sebelum dikumpulkan.
