# Audit Inventarisasi Awal Workspace (`AUDIT_INITIAL_INVENTORY.md`)

**Tanggal Audit:** 27 Desember 2026  
**Mahasiswa:** Fadli Hifziansyah (`241730042` | Informatika 5B)  
**Cakupan:** Seluruh direktori, arsip ZIP, kode sumber, dataset, hasil eksperimen, naskah artikel, dan dokumen Pertemuan 11–16 di workspace aktif.

---

## 1. Tabel Inventarisasi Utama

| File/Folder | Ditemukan | Fungsi | Sumber | Status |
|---|---|---|---|---|
| `dataset-asli.csv` | Ya (`533.230` B) | Dataset mentah primer UCI `#697` (`4.424 × 37`, semikolon) | UCI ML Repository (`CC BY 4.0`, DOI `10.24432/C5MC89`) | `VERIFIED` (SHA-256 LF `19737f02...`) |
| `UAS/01_Artikel_Ilmiah/241730042_Fadli_Hifziansyah_Artikel_UAS.{pdf,docx,md}` | Ya (`15` hlm PDF) | Manuskrip artikel ilmiah final format *KONSTELASI* (SINTA 4) | Proyek UAS | `VERIFIED` (status: `Not submitted`) |
| `UAS/01_Artikel_Ilmiah/Daftar_Referensi_Terverifikasi.csv` & `.bib` | Ya (`30` rujukan) | Metadata bibliografis 30 rujukan IEEE (`90,0%` jurnal) | Crossref / OA Full Text | `VERIFIED` (`8` Full Text, `22` Abstract) |
| `UAS/02_Notebook/241730042_Fadli_Hifziansyah_UAS_Pembelajaran_Mesin.ipynb` | Ya (`30` sel) | Notebook resmi UAS tereksekusi bersih (`11/11` sel kode, `0` error) | Proyek UAS | `VERIFIED` |
| `UAS/03_Data_dan_Kode/src/{config,data_loader,preprocessing,models,evaluation,reporting}.py` | Ya (`7` modul) | Kode sumber modular pipeline ML & evaluasi | Proyek UAS | `VERIFIED` |
| `UAS/03_Data_dan_Kode/scripts/{download_data,run_cv,run_harmonized_nested_cv,run_benchmark,audit_mlp_warnings}.py` | Ya (`5` skrip) | Skrip CLI akuisisi data, eksperimen CV/Nested-CV, benchmark, & audit MLP | Proyek UAS | `VERIFIED` |
| `UAS/03_Data_dan_Kode/tests/{test_data,test_features,test_pipeline}.py` | Ya (`3` berkas) | Pengujian otomatis `pytest` (`6/6` lulus) | Proyek UAS | `VERIFIED` |
| `UAS/03_Data_dan_Kode/{requirements.txt,requirements_lock.txt,konfigurasi_eksperimen.json,environment.json}` | Ya (`4` berkas) | Manajemen dependensi & konfigurasi eksperimen | Proyek UAS | `VERIFIED` |
| `UAS/04_Hasil_Eksperimen/tabel/Tabel_01..Tabel_09*.csv` | Ya (`9` tabel) | Tabel hasil 5-fold CV, selisih per-fold, benchmark, test historis, studi kasus, subkelompok Wilson CI, sensitivitas, koefisien, kalibrasi OOF | Eksekusi aktual UAS | `VERIFIED` |
| `UAS/04_Hasil_Eksperimen/gambar/Gambar_01..Gambar_05*.png` | Ya (`5` gambar) | Grafik berwarna 300 DPI untuk artikel UAS | Eksekusi aktual UAS | `VERIFIED` |
| `UAS/04_Hasil_Eksperimen/mentah_cv/` | Ya (`6` CSV) | Output mentah CV 10 model, 5×3 Nested-CV, audit konvergensi MLP, benchmark Dev-only | Eksekusi aktual UAS | `VERIFIED` |
| `UAS/05_Dokumentasi_dan_Audit/` | Ya (`10` berkas) | `Model_Card.md`, `Matriks_Klaim_dan_Bukti.csv`, `Audit_Penggunaan_Test_Set.md`, `Audit_Referensi_30_Rujukan.md`, `Pernyataan_Penggunaan_AI.md`, dll. | Proyek UAS | `VERIFIED` |
| `Pertemuan 11/` – `Pertemuan 14/` | Ya (`158` berkas) | Histori eksperimen P11–P14 (termasuk bukti forensik pemakaian partisi uji `n=885` di P11–P12 & model `.joblib` P14) | Arsip historis | `VERIFIED` (Read-Only) |
| `Pertemuan 15/` | Ya (`11` berkas) | Slide 10 hlm, notebook P15, demo `.ipynb`, `.joblib`, peer review Ferdi (`241730039`), log revisi Q&A (Ferdi, Jihad, Nopal), elevator pitch | Proyek P15 | `VERIFIED` |
| `Pertemuan 16/` | Ya (`6` berkas) | Refleksi PDF (`1.052` kata), Checklist PDF, Status & Revisi PDF, Panduan Viva, Notebook P16 (memiliki *fallback* literal CSV yang wajib dihapus di `artefak-p16-github/`) | Proyek P16 | `PARTIAL` (perlu paket GitHub-ready bebas *fallback* literal) |
| `241730042_Fadli_Hifziansyah_UAS_Pembelajaran_Mesin.zip`, `UAS_Submission.zip`, `UAS_Research_Archive.zip` | Ya (`3` arsip) | Paket pengumpulan & arsip historis UAS | Pengemasan sebelumnya | `VERIFIED` |
| `artefak-p16-github/` | Belum ada | Repository final GitHub-ready (struktur lengkap, 0 *fallback* literal, `pyproject.toml`, 5 suite test, 4 notebook, `DATA_CARD.md`, dll.) | Target Fase 8 | `NOT COMPLETED` (akan dibangun) |

---

## 2. Penetapan Sumber Kebenaran Tunggal (*Single Source of Truth*) & Hierarki Artefak

Untuk mencegah konflik versi hasil di antara arsip lama dan paket baru:

1. **Sumber Dataset Primer:** `dataset-asli.csv` (UCI `#697`, `CC BY 4.0`, SHA-256 LF `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`).
2. **Sumber Kode & Pipeline Utama:** `UAS/03_Data_dan_Kode/src/` (akan difaktorkan bersih ke `artefak-p16-github/src/student_dropout_ml/`).
3. **Sumber Hasil Eksperimen Aktual:** Output eksekusi ulang langsung oleh `artefak-p16-github/scripts/{run_experiments,evaluate,generate_reports}.py`, diverifikasi paritasnya terhadap `UAS/04_Hasil_Eksperimen/`.
4. **Sumber Artikel Ilmiah:** `UAS/01_Artikel_Ilmiah/241730042_Fadli_Hifziansyah_Artikel_UAS.{pdf,docx,md}`.
5. **Sumber Referensi:** `UAS/01_Artikel_Ilmiah/Daftar_Referensi_Terverifikasi.csv` (`30` rujukan IEEE).
6. **Sumber Histori *Test Set*:** `Pertemuan 11/` & `Pertemuan 12/` beserta `UAS/05_Dokumentasi_dan_Audit/Audit_Penggunaan_Test_Set.md`.
7. **Kebijakan Preservasi:** Seluruh folder asli (`UAS/`, `Pertemuan 11`–`16`, `dataset-asli.csv`) dipertahankan utuh; seluruh paket GitHub-ready dan perbaikan P16 dibangun bersih di `artefak-p16-github/`.
