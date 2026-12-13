# Laporan Kualitas Akhir Paket Penelitian UAS (`FINAL_QUALITY_REPORT.md`)

**Penulis:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Target Jurnal:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (`SINTA 4`, P-ISSN `2776-3102`, E-ISSN `2776-3374`, status: **`Draf penelitian / belum disubmit`**)  
**Tanggal Finalisasi:** 2026-12-13

---

## 1. Ringkasan Konsolidasi Empat Belas Laporan Audit

| No | Laporan Audit | Lingkup Utama | Status Akhir |
|---:|---|---|---|
| 1 | `audits/TEST_SET_USAGE_AUDIT.md` | Audit forensik P11–P14 atas partisi uji historis `n = 885` beserta 7 berkas bukti CSV P11–P14 terbundel pada `provenance/bundled_p11_p14_evidence/` | **PARTIAL historis terdokumentasi jujur** |
| 2 | `audits/MODEL_COMPARABILITY_AUDIT.md` | Keseragaman protokol `5×3 Nested-CV`, ketidaksetaraan anggaran (`6..24`), provenance `C=0,3`, pemisahan status `EARLY_STOPPING_TRIGGERED` vs `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING`, & audit `120` inner + `5` outer = `125` peringatan MLP | **PARTIAL jujur (keterbatasan anggaran & MLP tercatat)** |
| 3 | `audits/REPRODUCIBILITY_AUDIT.md` | Paket portabel, `pytest 6/6`, `verify_reproduction.py 9/9` (*preflight* `environment.json` + paritas ketat `1e-6`), `run_full_pipeline.py` (Fase `A`–`N`), notebook 30 sel, `0` berkas cache, & `0` path absolut pribadi | **TECHNICAL_PASS (Windows 11 / Python 3.14.5 / scikit-learn 1.9.1)** |
| 4 | `audits/CLAIM_EVIDENCE_VALIDATION.md` | Pemeriksaan substantif 10 kriteria pada `17` klaim (status 5 tingkat: `11 PASS`, `4 PARTIAL`, `2 MANUAL_REVIEW_REQUIRED`, `0 NOT_VERIFIABLE`, `0 FAIL`), termasuk pengecekan `.docx`, `.md`, & cakupan pembanding SD `RandomForest` | **11 PASS / 4 PARTIAL / 2 MANUAL_REVIEW_REQUIRED** |
| 5 | `REFERENCE_AUDIT.md`, `05_REFERENCE_AUDIT.md`, & `audits/CITATION_AUDIT.md` | `30` rujukan IEEE `[1]`..`[30]` (`27/30 = 90,0%` jurnal, `25/30 = 83,3%` terbit `2019–2026`, `8` `FULL_TEXT_VERIFIED` & `22` `ABSTRACT_REVIEWED`, termasuk Duro *et al.* 2026 & Curbani *et al.* 2026) sinkron 1-ke-1 antara generator, CSV, & BibTeX | **PASS** |
| 6 | `audits/LANGUAGE_AUDIT.md` | Penerapan `anti-ai-writing` + `humanizer`, penghapusan klaim overclaim analisis kesalahan & frasa klise AI, EYD V, `196`/`198` kata isi abstrak, `0` em-dash dekoratif | **PASS (*CLEAR*)** |
| 7 | `audits/FORMATTING_AUDIT.md` | Jarak paragraf eksak `Template.docx` (`79,4 / 28,4 / 6,0 pt`), **`15` halaman Word COM**, 5 figur 300 DPI, 7 tabel 3-garis, inspeksi visual halaman 1–15 | **PASS** |
| 8 | `audits/SCIENTIFIC_AUDIT.md` | Tabel sintesis *evidence-based research gap* 9 aspek (membandingkan langsung Curbani 2026, Duro 2026, Villar & de Andrade 2024, Hidayat 2026), pemisahan seleksi `Dev` vs `Test` historis, kalibrasi berimbang, analisis kesalahan observasional, & 7 keterbatasan riset | **PASS** |
| 9 | `audits/UAS_COMPLIANCE_AUDIT.md` | Penilaian jujur 10 kriteria UAS tanpa inflasi `PASS` (`4 PASS`, `5 PARTIAL`, `0 NOT MET`, `0 NOT VERIFIABLE`, `1 N/A`) | **4 PASS / 5 PARTIAL / 1 N/A** |
| 10 | `audits/FINAL_CORRECTIVE_VALIDATION.md` | Regresi teknis `8/8`: *live Restart Kernel & Run All* pada salinan notebook, sinkronisasi generator -> MD/DOCX/PDF + 30 rujukan 1-ke-1, sapuan pola terlarang & path pribadi (`0` hit), pembatas metrik, & kebersihan folder eksperimen | **TECHNICAL_REGRESSION_PASS (bukan pengganti telaah manusia)** |
| 11 | `audits/COEFFICIENT_PROVENANCE_AUDIT.md` | Audit matematis perbedaan `214` parameter log-odds lama (`60% Train n=2.654`: `13+6+194 OHE = 213 fitur + 1 intersep`) vs `228` fitur aktif (`80% Dev n=3.539`: `13+6+209 OHE = 228 fitur + 1 intersep = 229 parameter`) | **PASS** |
| 12 | `audits/INDEPENDENT_ENVIRONMENT_VERIFICATION.md` | Analisis penyebab deviasi `max_diff_live = 4,656e-05` pada lingkungan `Python 3.13.5 / scikit-learn 1.8.0` vs paritas `0,000e+00 <= 1e-6` pada lingkungan terkunci `Python 3.14.5 / scikit-learn 1.9.1` tanpa memperlebar toleransi | **LOCKED_ENV: PASS / CROSS_ENV: NOT VERIFIABLE** |
| 13 | `audits/FINAL_UAS4_CORRECTION_REPORT.md` | Laporan pengiriman korektif `UAS(4)` yang menjawab 14 pertanyaan wajib secara jujur | **TERDOKUMENTASI LENGKAP** |
| 14 | `FINAL_SCIENTIFIC_REFINEMENT_REPORT.md` (dan `audits/FINAL_SCIENTIFIC_REFINEMENT_REPORT.md`) | Laporan penyempurnaan ilmiah akhir & kesiapan pengumpulan menjawab seluruh 13 butir wajib (literatur 2023–2026, *research gap*, abstrak, pembahasan, etika, 30 referensi, paket `UAS_Submission.zip` & `UAS_Research_Archive.zip`) | **TERDOKUMENTASI LENGKAP** |

---

## 2. Identitas Kriptografis Artefak Final (SHA-256)

| Berkas Artefak Final | Ukuran (Byte) | SHA-256 |
|---|---:|---|
| `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | `988.194` | `695cdd3cdb4f9dda956f17ccbcb0e926383b3134942d4a17a10243cf4c2a424c` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` | `1.123.175` | `02a62de00c025d6997f4464f2153183296bede73be6f54aca796ff0936a24efb` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.pdf` | `1.030.370` | `a85a69b36f6ab8691f5eeaeffc9457c4b92764095e434ff2714fed2abfbe0add` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.md` | `61.825` | `e879037a2b8112c1e818325196cf1f92e8545ded04fd9ca6cb7b798ef709cae2` |
| `UAS/Template.docx` *(tidak dimodifikasi)* | `214.296` | `1609d975d2daf99c76ec598ecadbebdb6fa7ff24edd7b280b86dee93f9d3a7da` |
| `dataset-asli.csv` *(akar workspace, tidak dimodifikasi)* | `533.230` | `3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae` |

---

## 3. Ringkasan Posisi Ilmiah Final

- **Pemilihan Model:** `LogisticRegression (C = 0,3)` dipertahankan murni berdasarkan bukti *Development Set* (`n = 3.539`)—tanpa memakai skor partisi uji historis (`AP = 0,8328`, `n = 885`, dilaporkan terpisah secara deskriptif)—karena kompromi antara diskriminasi (`Mean CV AP = 0,8219 ± 0,0218` dibanding `GradientBoosting 0,8226 ± 0,0229`, selisih `+0,0008 ± 0,0133`, `GB` unggul `2/5` fold tanpa uji inferensial), kedekatan *calibration slope* (`0,9817`) dan *intercept* (`-0,0128`) yang berimbang dengan `GB` pada `Brier` (`0,1194`) dan `ECE-10` (`0,0121`), *gap Train–CV* terkecil di antara model pembelajar prediktif (`+0,0256`), median waktu *single-fit* satu estimator terpilih `22,2×` lebih cepat di *Dev-only benchmark* (`0,1238` vs `2,7504` dtk, di luar total biaya pencarian *Nested-CV*), dan keterjelasan *log-odds*. Kandidat `C = 0,3` berasal dari riwayat P12 yang melibatkan partisi uji historis, lalu dikonfirmasi internal melalui *5×3 Nested-CV* (`4/5` lipatan).
- **Kelayakan Etis & Pengumpulan:** Prototipe dibatasi untuk identifikasi awal berbantuan manusia (`human-in-the-loop`), dilarang untuk keputusan otomatis terkait beasiswa, sanksi, kelulusan, penerimaan, atau pelabelan permanen mahasiswa. Sebelum pengumpulan UAS atau submission ke OJS KONSTELASI, penulis wajib menuntaskan konfirmasi pada `UAS/output/REMAINING_AUTHOR_ACTIONS.md` (`ACT-01`–`ACT-06`).
