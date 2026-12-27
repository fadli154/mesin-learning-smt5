# FINAL HANDOFF — PERTEMUAN 16 & ARTEFAK SIAP GITHUB

**Mahasiswa:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Mata Kuliah:** Pembelajaran Mesin  
**Tanggal Finalisasi:** 2026-12-27

---

## A. Ringkasan Eksekusi

Seluruh fase audit forensik, rekonstruksi kode modular, eksekusi ulang eksperimen riil, pengujian otomatis, pembuatan 4 notebook tanpa *fallback* angka manual, penyusunan dokumentasi teknis/tata kelola, pembaruan luaran PDF Pertemuan 16, serta pemindaian Quality Gates A–F telah diselesaikan di folder bersih **`artefak-p16-github/`**. Seluruh folder historis asli (`UAS/`, `Pertemuan 11`–`16/`, dan `dataset-asli.csv`) tetap utuh tanpa diubah.

## B. Inventaris Artefak Utama

1. **Audit Awal di Root Workspace:**
   - `AUDIT_INITIAL_INVENTORY.md`
   - `MISSING_EVIDENCE.md`
   - `FINAL_HANDOFF_P16.md` (dokumen ini)
2. **Repositori Siap GitHub (`artefak-p16-github/`):**
   - **Akar repositori:** `README.md` (21 bagian lengkap), `CITATION.cff`, `pyproject.toml`, `requirements.txt`, `.gitignore`, `.gitattributes`, `.env.example`, `configs/default.yaml`. *(Berkas `LICENSE` sengaja belum dibuat menunggu pilihan lisensi penulis.)*
   - **Paket sumber (`src/student_dropout_ml/`):** `__init__.py`, `config.py`, `data.py`, `validation.py`, `preprocessing.py`, `models.py`, `evaluation.py`, `visualization.py`, `reporting.py`.
   - **Skrip CLI (`scripts/`):** `download_data.py`, `run_experiments.py`, `evaluate.py`, `generate_reports.py`.
   - **Pengujian (`tests/`):** `test_data.py`, `test_splits.py`, `test_pipeline.py`, `test_evaluation.py`, `test_reproducibility.py`.
   - **Notebook reproduksi (`notebooks/`):** `01_data_audit.ipynb`, `02_experiment_reproduction.ipynb`, `03_error_and_bias_analysis.ipynb`, `04_p16_final_review.ipynb` (semua bebas *fallback* DataFrame manual).
   - **Hasil eksekusi aktual (`reports/`):** `17` tabel CSV di `reports/tables/`, `5` grafik 300 DPI di `reports/figures/`, dan `3` berkas metadata JSON di `reports/metrics/`.
   - **Dokumentasi (`docs/`):** `DATA_CARD.md`, `FEATURE_AVAILABILITY_AUDIT.md`, `DATA_LEAKAGE_AUDIT.md`, `MODEL_CARD.md`, `REPRODUCIBILITY.md`, `CLAIMS_EVIDENCE_MATRIX.csv` (8 kolom tepat, 17 klaim), `REFERENCES.md` (30 rujukan IEEE terverifikasi), `AI_USE_DISCLOSURE.md`, `AUTHOR_CONTRIBUTIONS.md`, `REVISION_LOG.md`, `SUBMISSION_STATUS.md`, `VIVA_GUIDE.md` (alur 0:00–6:30 + 16 tanya jawab), `FINAL_AUDIT.md`.
   - **Luaran PDF P16 (`deliverables/`):** `241730042_Fadli_Hifziansyah_Refleksi_P16.pdf` (2 halaman, 1.052 kata) dan `241730042_Fadli_Hifziansyah_Checklist_P16.pdf` (1 halaman, 12 kriteria, 5 kolom, 4 status jujur).

## C. Bukti Verifikasi Aktual

| Pengujian | Perintah / Mekanisme | Hasil Aktual |
|---|---|---|
| Unduh & checksum UCI `#697` | `python scripts/download_data.py` | `PASS` (LF SHA-256 `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`) |
| Eksperimen CV, OOF, Timing, Harmonized Nested-CV | `python scripts/run_experiments.py` | `PASS` (`477,36 dtk`, `MLP no-ES outer warnings = 5`) |
| Evaluasi historis, error, subgroup Wilson CI, sensitivitas | `python scripts/evaluate.py` | `PASS` (`122,30 dtk`, `LogReg historical AP = 0,8328`, `FP = 38`, `FP Enrolled = 25`) |
| Laporan kualitas data & 5 grafik 300 DPI | `python scripts/generate_reports.py` | `PASS` (`17` CSV, `5` PNG diperiksa visual tanpa pemotongan label) |
| Unit & integrasi otomatis | `pytest -v` | `PASS` (**`10 passed in 3.01s`**) |
| Eksekusi *fresh-kernel* 4 notebook | `nbclient` | `PASS` (`4/4` notebook, `0` error, `0` *fallback* DataFrame) |
| Pemindaian Quality Gates A–F | `run_quality_gates.py` | `PASS` (0 path pribadi, 0 token/rahasia, 0 `LICENSE` prematur, `.gitignore` valid) |

## D. Rekonsiliasi Angka Kunci

- **Dataset:** `4.424` observasi × `37` kolom asli (`0` nilai hilang, `0` duplikasi), `28` fitur akhir Semester Pertama (`228` kolom setelah `ColumnTransformer` pada `Dev n = 3.539`).
- **5-Fold Stratified CV (`Dev n = 3.539`):** `DummyClassifier (prior)` = `0,3213 ± 0,0007`; `LogisticRegression (C=0,3)` **[Terpilih]** = `0,8219 ± 0,0218` (`gap +0,0256`, `Brier 0,1198`, `slope 0,9817`, unggul `3/5` fold atas GB); `GradientBoosting (Nested-CV)` = `0,8226 ± 0,0229`; `RandomForest (Nested-CV)` = `0,8145 ± 0,0107`; `MLP (ES)` = `0,7939 ± 0,0127`; `DecisionTree (Nested-CV)` = `0,7492 ± 0,0232`.
- **Partisi uji historis (`n = 885`, ambang `0,50`, pernah diakses P11–P12):** `LogReg (C=0,3)` `AP = 0,8328`, `TP = 180, FP = 38 (25 Enrolled = 65,79%), TN = 563, FN = 104`.

## E. Status Checklist 12 Kriteria P16 (Jujur)

- **`PASS` (9/12):** Kriteria 1, 2, 3, 5, 6, 7, 8, 9, 11.
- **`PARTIAL` (2/12):**
  - Kriteria 4: Pemilihan model UAS/P16 murni di `Dev`, tetapi partisi `n = 885` memiliki riwayat evaluasi P11–P12 (diungkap terbuka di `docs/DATA_LEAKAGE_AUDIT.md`).
  - Kriteria 10: Peran CRediT tercatat, tetapi persetujuan akhir co-author/dosen (**Ahmad Tabrani**) sebelum submission masih tertunda (`docs/AUTHOR_CONTRIBUTIONS.md`).
- **`NOT VERIFIED` (1/12):**
  - Kriteria 12: Artikel berstatus **`Not submitted`** — belum ada bukti OJS/LoA (`docs/SUBMISSION_STATUS.md`).
- **`FAIL` (0/12).**

## F. Pemisahan Tegas Status Publikasi

- **Jurnal sasaran (*KONSTELASI*, UAJY, SINTA 4, ID `11794`):** `VERIFIED`.
- **Submission naskah ke OJS:** `NOT SUBMITTED` (belum diklaim terkirim/diterima/terbit).

## G. Tindakan yang Sengaja Ditahan (Menunggu Keputusan Penulis)

1. **Tidak ada `git push` atau pembuatan repositori remote GitHub** tanpa persetujuan eksplisit penulis.
2. **Tidak ada berkas `LICENSE`** sampai penulis memilih lisensi kode (misalnya MIT atau Apache-2.0).
3. **Tidak ada pengunggahan OJS** sampai penulis dan dosen pengampu (**Ahmad Tabrani**) menyetujui naskah akhir.

## H. Langkah Cepat Mahasiswa Sebelum Pengumpulan & Viva

1. Buka `artefak-p16-github/deliverables/` untuk mengunduh/mengumpulkan `241730042_Fadli_Hifziansyah_Refleksi_P16.pdf` dan `241730042_Fadli_Hifziansyah_Checklist_P16.pdf`.
2. Latih presentasi lisan 5–7 menit menggunakan `artefak-p16-github/docs/VIVA_GUIDE.md` (alur 7 segmen + 16 pertanyaan teknis).
3. Jika ingin memublikasikan `artefak-p16-github/` ke GitHub: pilih lisensi (`LICENSE`), inisialisasi `git init`, periksa `git status` (pastikan `data/raw/*.csv` dan `artifacts/*.joblib` tidak ikut ter-track), lalu commit dan push ke repositori GitHub Anda.
4. Untuk nilai artikel UAS (B+ ke atas), minta persetujuan dosen pengampu atas naskah di `UAS/01_Artikel_Ilmiah/`, unggah ke OJS *KONSTELASI*, lalu simpan bukti konfirmasi *submission*.

## I. Jaminan Keutuhan Berkas Historis

Tidak ada file di `UAS/`, `Pertemuan 11/`–`Pertemuan 16/`, atau `dataset-asli.csv` yang dihapus atau ditimpa selama proses ini.

## J. Penutup

Repositori `artefak-p16-github/` siap ditinjau oleh mahasiswa dan dosen, dengan seluruh bukti teknis terverifikasi dari eksekusi aktual dan seluruh keterbatasan/item tertunda dilaporkan secara transparan.
