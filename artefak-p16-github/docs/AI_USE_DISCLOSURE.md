# Pengungkapan Penggunaan AI Generatif

Dokumen ini mencatat penggunaan alat bantu kecerdasan buatan generatif selama pengembangan proyek UAS Pembelajaran Mesin dan penyusunan artefak Pertemuan 16.

## 1. Alat AI yang Digunakan

1. **Antigravity:** Asisten rekayasa perangkat lunak di lingkungan kerja (IDE) untuk pemfaktoran ulang kode Python modular, penulisan pengujian otomatis, pembuatan grafik, penyusunan draf dokumentasi, dan penataan format dokumen.
2. **ChatGPT:** Alat peninjauan kritis metodologi untuk mengidentifikasi celah validasi, audit riwayat *Test Set*, penyelarasan protokol *Nested Cross-Validation*, serta koreksi klaim berlebihan pada draf artikel.

## 2. Batasan Penggunaan AI

Alat AI **tidak** digunakan untuk:
- Membuat dataset sintetis atau memodifikasi data mentah UCI ID `#697`.
- Mengarang nilai metrik, hasil cross-validation, waktu komputasi, atau bukti *submission* jurnal.
- Membuat referensi atau DOI fiktif.
- Menggantikan eksekusi kode aktual pada Python dan Jupyter Notebook.

## 3. Metode Verifikasi Keluaran

Setiap kode, tabel, dan angka yang disusun dengan bantuan AI diverifikasi melalui:
1. Verifikasi checksum SHA-256 (LF-normalized) dataset UCI `#697` pada `scripts/download_data.py`.
2. Eksekusi langsung skrip eksperimen (`scripts/run_experiments.py`, `scripts/evaluate.py`, `scripts/generate_reports.py`) dan pencocokan silang seluruh angka di laporan terhadap CSV keluaran.
3. Pengujian otomatis menggunakan `pytest` pada seluruh 6 berkas uji (20 tes) di `tests/` (`reports/testing/pytest_report.txt`).
4. Eksekusi ulang seluruh notebook di `notebooks/` dari *fresh kernel* tanpa *fallback* angka manual.
5. Verifikasi DOI dan metadata 30 referensi terhadap penerbit dan Crossref (`docs/REFERENCES.md`), serta verifikasi profil jurnal sasaran langsung pada portal SINTA (`docs/SUBMISSION_STATUS.md`).

## 4. Tanggung Jawab Akademik

Alat AI tidak memiliki status kepengarangan (*authorship*) dan tidak menanggung tanggung jawab etika maupun ilmiah. Seluruh keputusan teknis, validitas hasil eksperimen, isi artikel, dan penguasaan materi saat viva menjadi tanggung jawab penuh mahasiswa (**Fadli Hifziansyah**, NIM `241730042`).
