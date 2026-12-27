# FINAL REMEDIATION REPORT — PERTEMUAN 16 & UAS PEMBELAJARAN MESIN

**Mahasiswa:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Tanggal Remediasi Final:** `2026-12-28`  
**Run ID Eksperimen:** `run-20261227T180413Z-f9394374`

---

## A. Executive Summary

Putaran remediasi final menyelesaikan seluruh temuan teknis kritis dan tinggi dari audit independen sebelumnya tanpa mengubah hasil eksperimen historis yang sah dan tanpa mengarang bukti apa pun. Perbaikan utama meliputi: regenerasi penuh kelima gambar multi-panel artikel (`article_fig01.png`–`article_fig05.png`) langsung dari CSV hasil eksekusi aktual, audit menyeluruh 17 klaim artikel beserta nomor halaman PDF dan nama fungsi Python nyata, pengaktifan penuh konfigurasi `configs/default.yaml` melalui `load_config()` disertai uji unit, penggantian status `VERIFIED` longgar dengan validasi bukti ketat terhadap `experiment_manifest.json`, pembersihan metadata warisan template pada DOCX artikel, verifikasi 30 referensi via OpenAlex API (`30/30` disitasi), pembaruan dokumen Pertemuan 16 secara jujur, serta pengemasan tunggal **`241730042_Fadli_Hifziansyah_Pertemuan16_FINAL.zip`** untuk Google Classroom.

---

## B. Findings Closed

| Temuan | Status | Ringkasan Penyelesaian Terverifikasi |
|---|---|---|
| **Temuan A** (Sinkronisasi 5 gambar artikel) | **CLOSED** | Kelima gambar multi-panel (`article_fig01.png`–`article_fig05.png`, 300 DPI) digenerasi dari CSV aktual oleh `src/student_dropout_ml/visualization.py::plot_article_fig01..05` dan dilacak di `docs/ARTICLE_FIGURE_TRACEABILITY.csv`. Seluruh 5 gambar diperiksa secara visual. |
| **Temuan B** (Matriks klaim–bukti 17 klaim) | **CLOSED** | Seluruh 17 klaim diaudit langsung terhadap PDF 15 halaman, fungsi Python aktual (`audit_dataset_quality`, `create_locked_split`, `compute_oof_calibration`, `get_harmonized_nested_cv_models`, dll.), dan CSV sumber pada `docs/CLAIMS_EVIDENCE_MATRIX.csv` (10 kolom standar). |
| **Temuan C** (Integrasi YAML `configs/default.yaml`) | **CLOSED** | `src/student_dropout_ml/config.py::load_config()` memuat dan memvalidasi skema, tipe, serta rentang `configs/default.yaml` (`config_sha256`), dipakai di seluruh skrip CLI, dan diuji pada `tests/test_config.py`. |
| **Temuan D** (Manifest & validasi bukti ketat) | **CLOSED** | `scripts/run_experiments.py` menulis `reports/metrics/experiment_manifest.json` (`run_id`, timestamp, seed, `dataset_sha256`, `config_sha256`, `package_versions`, `model_parameters`, SHA-256 setiap file). `scripts/generate_reports.py` memanggil `validate_evidence_status()` (10 cek ketat; mengembalikan `NOT VERIFIED` bila manifest hilang). |
| **Temuan E** (Ketidaksetaraan search budget) | **CLOSED** | Jumlah kandidat aktual (`LogReg 6`, `DT 24`, `RF 18`, `GB 24`, `MLP no-ES 8`) dicatat di `experiment_manifest.json`, `docs/DATA_LEAKAGE_AUDIT.md`, `README.md`, dan `VIVA_GUIDE.md` tanpa klaim *equal search budget*. |
| **Temuan F** (Terminologi *historical held-out*) | **CLOSED** | Seluruh dokumen konsisten menyebut `n = 885` sebagai *historical held-out evaluation* (pernah diakses P11–P12), membedakan validasi internal `Dev` vs validasi eksternal (belum dilakukan). |
| **Temuan G** (MLP *early stopping* & pipeline) | **CLOSED** | Mekanisme pemisahan 10% validasi internal pasca-fit `ColumnTransformer` pada `outer training fold` dijelaskan akurat di `docs/DATA_LEAKAGE_AUDIT.md` dan `Checklist_P16.pdf`. |
| **Temuan H.10.3** (Metadata DOCX) | **CLOSED** | Metadata warisan template (`Elisabeth Marsella` / `Jurnal Konstelasi SI UAJY`) dibersihkan menjadi `Fadli Hifziansyah` pada `Artikel_UAS.docx` dan PDF disinkronkan ulang via Word COM (`15` halaman). |
| **Temuan J** (Audit 30 referensi via OpenAlex) | **CLOSED** | `docs/REFERENCE_VERIFICATION.csv` mencatat audit 30 referensi (`29/29` DOI terverifikasi OpenAlex + 1 URL resmi JMLR; `30/30` disitasi di badan artikel; status `FULL_TEXT_VERIFIED` vs `ABSTRACT_REVIEWED` dipisah tegas). |
| **Temuan K, M, N, O, P** (Checklist, Status PDF, Viva Guide, Docs, 4 Notebooks) | **CLOSED** | Seluruh PDF, dokumen Markdown, dan 4 notebook bebas *fallback* manual disinkronkan dan diuji ulang dari *fresh kernel*. |

---

## C. Findings Remaining (Terbuka Jujur / Non-Teknis)

1. **Formal similarity report (Turnitin/sejenis):** `Formal similarity verification not available in current evidence package.` (Menyebabkan Kriteria 8 Checklist berstatus `PARTIAL`).
2. **Persetujuan akhir co-author (`Ahmad Tabrani`):** Masih berstatus `PENDING`; nama/email tidak ditambahkan otomatis ke naskah artikel (Kriteria 10 berstatus `PARTIAL`).
3. **Konflik minor panduan format OJS vs template DOCX:** Template memakai 11 pt dan Pendahuluan di halaman 2 (15 halaman Word vs 16 halaman LibreOffice), sedangkan halaman *submission* OJS menyebut 12 pt spasi tunggal — didokumentasikan di `docs/SUBMISSION_STATUS.md` (Kriteria 11 berstatus `PARTIAL`).
4. **Submission artikel ke OJS:** Masih **`NOT SUBMITTED`** — belum ada ID naskah OJS maupun LoA (Kriteria 12 berstatus `NOT VERIFIED`).
5. **Riwayat akses *historical held-out* (`n = 885` pada P11–P12):** Keterbatasan historis yang tidak dapat dihapus retrospektif (Kriteria 4 berstatus `PARTIAL`).

---

## D. Experiment Reproducibility

| Perintah | Hasil Aktual |
|---|---|
| `python scripts/download_data.py` | `PASS` (LF SHA-256 `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`) |
| `python scripts/run_experiments.py` | `PASS` (`468,02s`, `run_id = run-20261227T180413Z-f9394374`, `MLP warnings = 5` outer) |
| `python scripts/evaluate.py` | `PASS` (`116,40s`, `historical_test_predictions.csv` & `logreg_c03_pipeline.joblib` dibuat) |
| `python scripts/generate_reports.py` | `PASS` (`status = VERIFIED`, `10/10` manifest checks, `18` CSV, `5` PNG `article_fig01..05.png`) |
| `pytest -q` | **`14 passed in 3.07s`** (6 berkas uji: `test_config`, `test_data`, `test_splits`, `test_pipeline`, `test_evaluation`, `test_reproducibility`) |
| `nbclient` (`01..04*.ipynb`) | **`4/4 PASS`** (`4,26s`, `2,62s`, `2,25s`, `2,25s`; `0` error, `0` *fallback* DataFrame) |
| `run_quality_gates.py` | **`QUALITY_GATES: ALL PASS (A-F)`** |

---

## E. Article Consistency

- **5 Gambar Artikel (`reports/figures/article_fig01.png`–`article_fig05.png`):** Seluruhnya sesuai panel artikel (Gambar 1: distribusi target + boxplot Sem 1; Gambar 2: 5-Fold CV vs Train AP + Brier vs Median Fit Time; Gambar 3: PR + ROC + Confusion Matrix `n=885`; Gambar 4: Subgroup Recall & FPR Wilson 95% CI; Gambar 5: Reliability OOF 10-bin + Top-10 Koefisien Log-Odds) dan terverifikasi di `docs/ARTICLE_FIGURE_TRACEABILITY.csv`.
- **Artikel DOCX & PDF:** Metadata bersih (`author = Fadli Hifziansyah`), PDF diekspor ulang lewat Microsoft Word (`15` halaman), seluruh angka cocok dengan CSV aktual.

---

## F. Claims Evidence Audit (17 Klaim)

- **`VERIFIED`:** 15 klaim (`CLM-01..03`, `CLM-05..13`, `CLM-15..17`).
- **`PARTIAL`:** 2 klaim (`CLM-04`, `CLM-14` — angka & grafik cocok 100%, diberi status `PARTIAL` karena partisi `n = 885` berstatus *historical held-out* dari P11–P12).
- **`NOT VERIFIED` / `FAILED`:** 0 klaim.

---

## G. Checklist Status (12 Kriteria P16)

- **`PASS` (7):** 1, 2, 3, 5, 6, 7, 9.
- **`PARTIAL` (4):** 4 (*historical held-out*), 8 (belum ada laporan *similarity* formal), 10 (persetujuan co-author `PENDING`), 11 (catatan format 11pt template vs 12pt OJS).
- **`NOT VERIFIED` (1):** 12 (`NOT SUBMITTED`).
- **`FAIL` (0).**

---

## H. Document Revision

- **DOCX/PDF Artikel:** `241730042_Fadli_Hifziansyah_Artikel_UAS.docx` & `.pdf` (metadata dibersihkan & PDF disinkronkan ulang).
- **PDF Pertemuan 16:** `241730042_Fadli_Hifziansyah_Checklist_P16.pdf` (diperbarui ke status jujur `7/4/1/0`), `241730042_Fadli_Hifziansyah_Status_Artikel_dan_Revisi_P16.pdf` (path diperbarui, status `NOT SUBMITTED`), `241730042_Fadli_Hifziansyah_Refleksi_P16.pdf` (dipertahankan 2 halaman, 1.052 kata).
- **Dokumentasi & Bukti CSV/MD:** `README.md`, `DATA_LEAKAGE_AUDIT.md`, `AUTHOR_CONTRIBUTIONS.md`, `SUBMISSION_STATUS.md`, `VIVA_GUIDE.md`, `REPRODUCIBILITY.md`, `REVISION_LOG.md`, `TEST_RESULTS.md`, `FINAL_AUDIT.md`, `ARTICLE_FIGURE_TRACEABILITY.csv`, `CLAIMS_EVIDENCE_MATRIX.csv`, `REFERENCE_VERIFICATION.csv`.

---

## I. Final Package (Google Classroom)

- **Folder final:** `FINAL_P16_SUBMISSION/` (`01_ARTIKEL/`, `02_ARTIFACTS/artefak-p16-github/`, `03_P16_DOCUMENTS/`, `04_EVIDENCE/`, `README.md`).
- **Arsip ZIP final:** **`241730042_Fadli_Hifziansyah_Pertemuan16_FINAL.zip`** (`107` berkas, `8.886.766` byte, `8` PDF, `4` notebook, ekstraksi teruji bersih tanpa error dan tanpa cache/duplikat).

---

## J. Remaining User Decisions

1. **Kepengarangan:** Konfirmasi persetujuan akhir dengan dosen pengampu (**Ahmad Tabrani**) sebelum unggah OJS.
2. **Pemeriksaan *similarity*:** Jalankan cek *similarity* resmi kampus (Turnitin/sejenis).
3. **Submission OJS:** Unggah naskah ke OJS *KONSTELASI* dan simpan bukti konfirmasi *submission*.
4. **Lisensi & Publikasi GitHub:** Pilih lisensi kode (`LICENSE`, misalnya MIT/Apache-2.0) sebelum `git push` `artefak-p16-github/` ke GitHub.

---

## K. GitHub Readiness & Security

- Repositori `artefak-p16-github/` telah melewati **Quality Gates A–F** (`0` path absolut lokal, `0` API key OpenAlex tersimpan, `0` email pribadi sensitif bocor di artefak, `0` token/password, `0` cache `__pycache__`/`.pytest_cache`, `.gitignore` mengecualikan `data/raw/*.csv` dan `artifacts/*.joblib`).
- **Tidak ada `git push` yang dijalankan** — repositori siap dipublikasikan setelah Anda menambahkan `LICENSE` pilihan Anda dan memeriksa kembali identitas akademik yang ingin tampil publik.
