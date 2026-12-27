# Pernyataan Kontribusi (`CONTRIBUTION_STATEMENT.md`)

**Proyek:** UAS Pembelajaran Mesin — *Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama*  
**Penulis:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)

---

## 1. Kontribusi Penulis (`[PERLU VERIFIKASI PENULIS]`)
* `[PERLU VERIFIKASI PENULIS]` Penetapan topik penelitian dan penyelarasan judul tugas UAS lintas Pertemuan 11 hingga Pertemuan 14.
* `[PERLU VERIFIKASI PENULIS]` Pengumpulan materi tugas dosen, template rumah jurnal KONSTELASI, serta pengawasan kesesuaian konteks tugas mata kuliah.
* `[PERLU VERIFIKASI PENULIS]` Evaluasi akhir naskah, peninjauan kode dan notebook dari awal hingga akhir, keputusan pengumpulan paket UAS, dan penanggung jawab tunggal isi ilmiah artikel.

## 2. Bantuan Alat AI Generatif
* **Antigravity:** Membantu implementasi kode Python modular, pemfaktoran ulang skrip eksperimen dan reproduksibilitas, penulisan pengujian otomatis, pembuatan visualisasi grafik, pengisian sel kode/narasi notebook UAS, serta penataan dokumen Word berdasarkan salinan `UAS/Template.docx`.
* **ChatGPT:** Membantu peninjauan kritis metodologi, audit kelemahan penelitian (*Test Set usage*, kesetaraan prosedur *tuning* antar-model, *right-censoring* kelas `Enrolled`, ketepatan klaim statistik), serta evaluasi struktur instruksi perbaikan.

## 3. Perangkat Lunak dan Pustaka Terbuka
* **Python 3.14.5**, **Scikit-learn 1.9.1**, **NumPy 2.4.4**, **Pandas 3.0.6**, **SciPy 1.17.1**, **Matplotlib 3.10.9**, **Joblib**, **pytest**, **nbformat / nbclient**, **python-docx**, dan **Microsoft Word 16.0** (ekspor PDF presisi).
* **Dataset Publik:** Realinho *et al.* (2021/2022), UCI Machine Learning Repository ID `#697` (`CC BY 4.0`, DOI `10.24432/C5MC89`).

## 4. Pemeriksaan Independen & Audit
* Seluruh angka eksperimen diverifikasi ulang secara terprogram terhadap berkas CSV aktual (`run_cv.py`, `run_benchmark.py`, `run_harmonized_nested_cv.py`, `verify_reproduction.py`).
* Pengungkapan penggunaan *Test Set* historis, pembatasan fitur Semester Pertama, dan keterbatasan studi dicatat secara terbuka pada `audits/TEST_SET_USAGE_AUDIT.md`, `audits/MODEL_COMPARABILITY_AUDIT.md`, dan `audits/UAS_COMPLIANCE_AUDIT.md`.
* Persetujuan akhir penulis (*sign-off*) untuk seluruh item yang ditandai `[PERLU VERIFIKASI PENULIS]` wajib dikonfirmasi langsung oleh mahasiswa sebelum pengiriman berkas final.
