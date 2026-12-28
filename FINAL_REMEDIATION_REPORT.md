# FINAL REMEDIATION & QUALITY ASSURANCE REPORT — PERTEMUAN 16

**Mahasiswa:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Tanggal Finalisasi:** `2026-12-28`  
**Run ID Eksperimen & Evaluasi:** `run-20261227T180413Z-f9394374`

---

## A. Executive Summary

Seluruh 17 prioritas remediasi dan *Quality Assurance* terhadap paket **`FINAL_P16_SUBMISSION`** dan **`241730042_Fadli_Hifziansyah_Pertemuan16_FINAL.zip`** telah diimplementasikan, diverifikasi secara visual, dan diuji ulang dari direktori ekstraksi bersih (*clean extraction offline*). Dataset UCI `#697` (lisensi **CC BY 4.0**) kini disertakan dalam paket Classroom sehingga ekstraksi ZIP ke folder kosong langsung meluluskan **20/20 tes `pytest` secara offline** tanpa ketergantungan folder pengembang, sekaligus tetap menyediakan `scripts/download_data.py` untuk skenario unduhan ulang. Seluruh 5 output evaluasi kini diverifikasi SHA-256 melalui `evaluation_manifest.json` bersama `experiment_manifest.json` (`14/14` cek manifest ketat). Naskah artikel kini tersedia dalam dua versi terpisah (**Classroom Author Version** dan **Journal Anonymized Version**), metadata seluruh 5 DOCX bersih dari jejak editor template (`0` kebocoran), dan seluruh dokumen Pertemuan 16 tersedia dalam pasangan PDF + DOCX sumber yang sinkron.

---

## B. Before vs After

| Aspek Audit | Kondisi Sebelumnya | Kondisi Setelah Remediasi Final |
|---|---|---|
| **Portabilitas dataset di ZIP** | `data/raw/dataset_uci_697.csv` tidak ada di ZIP → `pytest` gagal 8/14 tes saat diekstrak langsung | Dataset CC BY 4.0 disertakan di ZIP + `download_data.py` tersedia → ekstraksi ke folder kosong lulus **`20 passed in 3.69s`** secara **offline** |
| **Metadata dokumen DOCX** | Salinan DOCX lama di `articels/` masih menyisakan `Elisabeth Marsella` / `Jurnal Konstelasi SI UAJY` dan tanggal template lama | Folder duplikat `articels/` dihapus; seluruh DOCX di dalam ZIP diaudit dengan path aktual pada `DOCUMENT_METADATA_AUDIT.csv` (`0` kebocoran pada dokumen aktif; `01_ARTIKEL/TEMPLATE_JURNAL.docx` ditandai `TEMPLATE_SOURCE`) |
| **Sinkronisasi jumlah pengujian** | Refleksi menyebut `6/6`, AI disclosure menyebut `5 berkas uji`, kode berisi `14` tes | Seluruh dokumen (`Refleksi`, `Checklist`, `AI_USE_DISCLOSURE`, `REPRODUCIBILITY`, `TEST_RESULTS`, `FINAL_AUDIT`) sinkron pada **20 tes pada 6 berkas uji** dengan log aktual di `reports/testing/pytest_report.txt` |
| **Manifest evaluasi & validasi** | Hanya 10 output eksperimen di-hash; `evaluation_meta.json` hanya dicek keberadaannya | `evaluation_manifest.json` men-hash seluruh 5 CSV evaluasi + mencocokkan `run_id` dengan `experiment_manifest.json` (`14/14` cek ketat + 7 unit test skenario gagal/lolos di `tests/test_config.py`) |
| **Versi artikel** | Hanya 1 versi artikel beridentitas penulis | Tersedia 2 versi terpisah: `01_ARTIKEL/classroom_author_version/ARTICLE_CLASSROOM_AUTHOR_VERSION.{docx,pdf}` dan `01_ARTIKEL/journal_anonymized_version/ARTICLE_JOURNAL_ANONYMIZED.{docx,pdf}` |
| **Dokumen sumber P16** | Hanya PDF (tanpa DOCX sumber yang dapat diedit) | Seluruh 3 dokumen P16 (`Refleksi`, `Checklist`, `Status & Revisi`) tersedia lengkap dalam **PDF dan DOCX** |
| **Traceability & Audit CSV** | Sebagian file audit tersebar / belum seragam | Lengkap di `04_EVIDENCE/` & `docs/audits/`: `ARTICLE_FIGURE_TRACEABILITY.csv`, `CLAIMS_EVIDENCE_MATRIX.csv`, `REFERENCE_VERIFICATION.csv` (11 kolom), `DOCUMENT_METADATA_AUDIT.csv`, `JOURNAL_REQUIREMENTS_AUDIT.md`, `pytest_report.txt` |

---

## C. Daftar File Utama yang Diubah / Ditambahkan

- `artefak-p16-github/src/student_dropout_ml/reporting.py`: Menambahkan `build_evaluation_manifest()` dan validasi 14 cek ketat (`VERIFIED / PARTIAL / NOT_VERIFIED / BLOCKED / FAILED`) lintas `experiment_manifest.json` & `evaluation_manifest.json`.
- `artefak-p16-github/scripts/evaluate.py`: Menulis `reports/metrics/evaluation_manifest.json` bertaut `run_id` dengan SHA-256 seluruh 5 CSV evaluasi.
- `artefak-p16-github/tests/test_config.py`: Menambahkan 7 unit test manifest (total 10 tes di `test_config.py`, total keseluruhan **20 tes** pada 6 berkas uji).
- `artefak-p16-github/reports/testing/pytest_report.txt`: Log aktual `20 passed in 3.77s` (bebas path absolut pribadi).
- `artefak-p16-github/reports/figures/ARTICLE_FIGURE_TRACEABILITY.csv`: Matriks 8 kolom traceability 5 gambar artikel (`article_fig01..05.png`).
- `artefak-p16-github/docs/audits/{DOCUMENT_METADATA_AUDIT.csv, REFERENCE_VERIFICATION.csv, JOURNAL_REQUIREMENTS_AUDIT.md}`: Audit metadata 5 DOCX (`0` kebocoran), audit 30 referensi 11 kolom, dan audit kesiapan 3 jalur (Classroom / GitHub / Jurnal).
- `artefak-p16-github/deliverables/`: Pembaruan `Refleksi_P16.{docx,pdf}` (`827` kata, 2 hal., sinkron 20 tes, memuat *historical test-set exposure* & *search budget*), `Checklist_P16.{docx,pdf}`, dan `Status_Artikel_dan_Revisi_P16.{docx,pdf}`.
- `FINAL_P16_SUBMISSION/01_ARTIKEL/`: Pemisahan `classroom_author_version/` dan `journal_anonymized_version/` (DOCX & PDF bersih) + `TEMPLATE_JURNAL.docx`.
- `artefak-p16-github/docs/{AI_USE_DISCLOSURE.md, REPRODUCIBILITY.md, TEST_RESULTS.md, FINAL_AUDIT.md}`: Sinkronisasi penuh angka 20 tes, 6 berkas uji, dan 14 cek manifest.

---

## D. Testing Evidence (Aktual)

| Kategori Verifikasi | Status | Bukti Eksekusi Aktual |
|---|---|---|
| **Unit-tested (`pytest`)** | `PASS` | `20 passed in 3.77s` (workspace) & **`20 passed in 3.69s`** (ekstraksi bersih offline dari ZIP) |
| **Notebook-executed (`nbclient`)** | `PASS` | `01_data_audit.ipynb` (`4,12s`), `02_experiment_reproduction.ipynb` (`2,24s`), `03_error_and_bias_analysis.ipynb` (`2,26s`), `04_p16_final_review.ipynb` (`2,24s`) — `0` error, `0` fallback |
| **Experiment-reproduced** | `PASS` | `run_experiments.py` (`468,02s`, `run_id = run-20261227T180413Z-f9394374`) + `evaluate.py` (`136,96s`) |
| **Report-generated & Manifest** | `PASS` | `generate_reports.py` → `status=VERIFIED` (`14/14` cek manifest eksperimen + evaluasi, `18` CSV, `5` PNG) baik di workspace maupun di ekstraksi bersih ZIP |
| **Dataset Checksum** | `PASS` | LF SHA-256 `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71` terverifikasi |
| **Document-rendered & Visual Check** | `PASS` | Seluruh PDF dirender via Microsoft Word COM; halaman 1 `ARTICLE_JOURNAL_ANONYMIZED.pdf`, `Refleksi_P16.pdf` (2 hal., **`920` kata menurut Microsoft Word Word Count** / `827` kata isi paragraf), `Checklist_P16.pdf` (1 hal.), `Status_Artikel_dan_Revisi_P16.pdf` (1 hal.), dan 5 `article_fig01..05.png` telah diperiksa secara visual |
| **Quality Gates A–F** | `PASS` | `34` file wajib, `0` path pribadi, `0` API key/secret, `0` `LICENSE` prematur, `.gitignore` valid |

---

## E. Remaining Limitations (Jujur & Terbuka)

1. **Formal similarity report belum tersedia:** `Formal similarity verification not available in current evidence package.` (Turnitin/iThenticate resmi belum dijalankan).
2. **Persetujuan co-author (`Ahmad Tabrani`):** Masih berstatus `PENDING CONFIRMATION` — tidak ditambahkan ke naskah tanpa persetujuan tertulis.
3. **Status pengiriman jurnal:** Tetap **`NOT SUBMITTED`** (belum ada ID naskah OJS maupun LoA).
4. **Historical test-set exposure (`n = 885`):** Partisi uji historis pernah diakses pada P11–P12 sehingga tidak berlaku sebagai *blind test* independen baru ataupun validasi eksternal.
5. **Ketidaksetaraan search budget & nuansa MLP ES:** Anggaran kandidat Nested-CV tidak sama (`6, 24, 18, 24, 8`) dan split internal 10% `MLP (ES)` terjadi setelah fit preprocessor *outer fold*.
6. **Konflik minor panduan OJS (12 pt) vs template DOCX (11 pt):** Didokumentasikan untuk dikonfirmasi penulis sebelum unggah OJS.

---

## F. Submission Readiness (Tiga Status Terpisah)

| Jalur | Status | Alasan |
|---|---|---|
| **1. Classroom Readiness (P16 / UAS)** | **`READY WITH DISCLOSURES`** | Seluruh luaran wajib dosen lengkap (artikel versi penulis DOCX/PDF, Refleksi `920` kata MS Word Count DOCX/PDF, Checklist jujur DOCX/PDF, Status & Revisi DOCX/PDF, Viva Guide, 4 notebook *fresh-kernel*, 20/20 unit test lulus offline dari ekstraksi ZIP). Berstatus *with disclosures* karena artikel belum disubmit ke OJS dan riwayat paparan partisi uji historis P11–P12 diungkapkan terbuka. |
| **2. GitHub Public Readiness** | **`NOT READY UNTIL FINAL APPROVAL`** | Kode modular, YAML config aktif, manifest hash ketat, 0 secret/API key/path lokal pribadi, `.gitignore` valid, dan `README_GITHUB_PUBLIC.md` tersanitasi sudah disiapkan. Status ditahan `NOT READY UNTIL FINAL APPROVAL` sampai penulis menentukan `LICENSE` dan menyetujui kebijakan publikasi identitas (NIM/email) sebelum `git push`. |
| **3. Journal Submission Readiness (OJS KONSTELASI)** | **`NOT READY`** | Memerlukan 3 langkah non-teknis penulis: persetujuan tertulis co-author (`Ahmad Tabrani`), laporan *similarity* resmi kampus, serta konfirmasi final ukuran huruf 11 pt vs 12 pt OJS sebelum mengunggah `ARTICLE_JOURNAL_ANONYMIZED.docx`. |

---

## G. Final File Location

- **Folder final terstruktur:** `FINAL_P16_SUBMISSION/`
- **Arsip ZIP final (siap unggah Google Classroom, mencakup `04_EVIDENCE/FINAL_REMEDIATION_REPORT.md`):** **`241730042_Fadli_Hifziansyah_Pertemuan16_FINAL.zip`** (ekstraksi bersih offline terverifikasi: `20 passed` `pytest`, `status=VERIFIED` `generate_reports.py`, dan `4/4` notebook *fresh-kernel* lulus).
- **Repositori sumber lokal (belum di-`git push`):** `artefak-p16-github/`
