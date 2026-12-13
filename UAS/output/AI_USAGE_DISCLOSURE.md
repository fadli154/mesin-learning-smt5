# Pengungkapan Penggunaan AI Generatif (`AI_USAGE_DISCLOSURE.md`)

**Dokumen Terkait:** `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`, `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx`  
**Tanggal Pembaruan:** 2026-12-12

---

## 1. Tujuan Penggunaan AI
Alat kecerdasan buatan generatif (*generative AI*) digunakan sebagai asisten rekayasa perangkat lunak, dokumentasi reproduksibilitas, penyuntingan struktur bahasa ilmiah, serta peninjauan kritis metodologi eksperimen dan kelayakan artikel UAS Mata Kuliah Pembelajaran Mesin. AI **tidak** digunakan untuk membuat dataset sintetis, mengarang hasil metrik, ataupun menggantikan eksekusi kode aktual.

## 2. Nama Alat AI yang Digunakan
1. **Antigravity** (asisten pengembangan perangkat lunak & agen eksekusi di IDE).
2. **ChatGPT** (model bahasa untuk peninjauan metodologi, kritik draf, dan penyusunan instruksi audit).

## 3. Bagian Pekerjaan yang Dibantu
* **Antigravity:**
  * Pemfaktoran ulang (*refactoring*) skrip eksperimen, pembuatan modul paket portabel `UAS/output/reproducibility/`, penulisan skrip pembuatan gambar (*matplotlib*) dan dokumen Word (*python-docx*) berbasis salinan `UAS/Template.docx`.
  * Pengujian otomatis (*pytest* unit test, *nbclient* fresh-kernel notebook execution), pemindaian konsistensi angka antar-CSV/tabel/teks, serta pembuatan berkas audit awal.
* **ChatGPT:**
  * Peninjauan metodologis atas rancangan pemodelan P11–P14 (pencegahan *temporal leakage*, *Nested Cross-Validation*, pengawasan ketidakseimbangan kelas dan *right-censoring* kelas `Enrolled`, serta ketidakpastian subkelompok dengan selang kepercayaan Wilson).
  * Audit independen terhadap draf artikel, *Test Set history*, keseimbangan perbandingan antar-model, dan identifikasi klaim berlebihan (*overclaiming*).

## 4. Ringkasan Jenis Prompt atau Instruksi
> **Catatan Transparansi:** Transkrip penuh seluruh riwayat percakapan eksternal tidak diarsipkan dalam repositori ini; berikut adalah ringkasan jujur jenis instruksi yang digunakan, bukan transkrip *verbatim*.

* Instruksi rekayasa untuk membatasi fitur hingga akhir Semester Pertama dan membungkus prapemrosesan di dalam `Pipeline`.
* Instruksi audit perbaikan (*corrective audit*) guna memisahkan *benchmark* waktu agar tidak menyentuh `X_test`, menyelaraskan protokol perbandingan model melalui *Harmonized Nested-CV*, menyusun *Model Card*, serta menyinkronkan angka CSV dengan tabel dan teks naskah.
* Instruksi penyuntingan akademik menggunakan panduan gaya IEEE dan aturan tata letak resmi Jurnal KONSTELASI.

## 5. Output yang Dihasilkan dengan Bantuan AI
* Kode Python modular di `UAS/output/reproducibility/src/` dan `scripts/`.
* Skrip pembuat grafik berwarna `fig01`–`fig05` dan pembuat naskah `build_uas_manuscript.py`.
* Sel pengisi dan kode eksekusi `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`.
* Draf dokumen tata kelola (`model_card.md`, `FINAL_MODEL_SELECTION.md`, dan berkas-berkas `audits/*.md`).

## 6. Cara Verifikasi Hasil AI
Setiap keluaran yang dihasilkan dengan bantuan AI diverifikasi melalui:
1. Eksekusi langsung kode Python dan `nbclient` terhadap dataset mentah UCI ID `#697` yang diverifikasi *checksum* SHA-256 LF (`19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`).
2. Pengujian otomatis menggunakan `pytest` dan verifikator teknis `verify_reproduction.py`.
3. Rekonsiliasi silang angka antara berkas CSV eksperimen, *Cell Output* notebook, teks artikel, dan tabel naskah.
4. Pemeriksaan tautan DOI seluruh 30 rujukan terhadap metadata Crossref/penerbit (termasuk pembacaan teks penuh Open Access untuk 8 sumber utama) serta inspeksi visual PDF hasil ekspor Microsoft Word.

## 7. Bagian yang Diperiksa Sendiri oleh Penulis
* `[PERLU VERIFIKASI PENULIS]` Penulis bertanggung jawab membaca ulang, menjalankan dari lingkungan bersih, memeriksa seluruh sel notebook `05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`, meninjau isi naskah akhir `Artikel_Ilmiah_UAS_Final.pdf`, serta memastikan kesesuaian seluruh pernyataan sebelum pengumpulan/submission.

## 8. Batas Tanggung Jawab AI
Perangkat AI tidak memiliki status kepengarangan (*authorship*), tidak melakukan pengumpulan data primer di institusi, tidak menanggung tanggung jawab hukum maupun etika akademik atas naskah, dan tidak menjamin penerimaan naskah di jurnal sasaran.

## 9. Pernyataan Tanggung Jawab Akademik Penulis
Seluruh keputusan penelitian, keakuratan data dan kode, validitas klaim ilmiah, ketepatan sitasi primer, serta tanggung jawab akademik penuh atas isi paket UAS ini berada pada mahasiswa penulis tunggal (**Fadli Hifziansyah**, NIM `241730042`).
