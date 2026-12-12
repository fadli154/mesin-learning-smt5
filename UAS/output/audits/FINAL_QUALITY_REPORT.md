# Laporan Kualitas Akhir Paket Penelitian UAS (`FINAL_QUALITY_REPORT.md`)

**Penulis:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Target Jurnal:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (`SINTA 4`, P-ISSN `2776-3102`, E-ISSN `2776-3374`, status: **`Not submitted`**)  
**Tanggal Finalisasi:** 2026-12-12

---

## 1. Ringkasan Konsolidasi Tiga Belas Laporan Audit

| No | Laporan Audit | Lingkup Utama | Status Akhir |
|---:|---|---|---|
| 1 | `audits/TEST_SET_USAGE_AUDIT.md` | Audit forensik P11–P14 atas partisi uji historis `n = 885` beserta 7 berkas bukti CSV P11–P14 terbundel pada `provenance/bundled_p11_p14_evidence/` | **PARTIAL historis terdokumentasi jujur** |
| 2 | `audits/MODEL_COMPARABILITY_AUDIT.md` | Keseragaman protokol `5×3 Nested-CV`, ketidaksetaraan anggaran (`6..24`), provenance `C=0,3`, pemisahan status `EARLY_STOPPING_TRIGGERED` vs `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING`, & audit `120` inner + `5` outer = `125` peringatan MLP | **PARTIAL jujur (keterbatasan anggaran & MLP tercatat)** |
| 3 | `audits/REPRODUCIBILITY_AUDIT.md` | Paket portabel, `pytest 6/6`, `verify_reproduction.py 9/9` (*preflight* `environment.json` + paritas ketat `1e-6`), `run_full_pipeline.py` (Fase `A`–`N`), notebook 30 sel, `0` berkas cache, & `0` path absolut pribadi | **TECHNICAL_PASS (Windows 11 / Python 3.14.5 / scikit-learn 1.9.1)** |
| 4 | `audits/CLAIM_EVIDENCE_VALIDATION.md` | Pemeriksaan substantif 10 kriteria pada `17` klaim (status 5 tingkat: `11 PASS`, `4 PARTIAL`, `2 MANUAL_REVIEW_REQUIRED`, `0 NOT_VERIFIABLE`, `0 FAIL`), termasuk pengecekan `.docx`, `.md`, & cakupan pembanding SD `RandomForest` | **11 PASS / 4 PARTIAL / 2 MANUAL_REVIEW_REQUIRED** |
| 5 | `05_REFERENCE_AUDIT.md` & `audits/CITATION_AUDIT.md` | 25 rujukan IEEE `[1]`..`[25]` (`88,0%` jurnal) beserta tabel klasifikasi `Metadata`/`Abstract`/`Full Text`/`Claim Support` | **PASS** |
| 6 | `audits/LANGUAGE_AUDIT.md` | Penerapan `anti-ai-writing` + `humanizer`, penghapusan `"balancing parity"` & klaim mutlak kebocoran/generalisasi, EYD V, `187`/`195` kata isi abstrak | **PASS (*CLEAR*)** |
| 7 | `audits/FORMATTING_AUDIT.md` | Jarak paragraf eksak `Template.docx` (`79,4 / 28,4 / 6,0 pt`), `15` halaman Word COM, 5 figur, 7 tabel | **PASS** |
| 8 | `audits/SCIENTIFIC_AUDIT.md` | Batas klaim statistik non-inferensial, koreksi SD `RandomForest` (`RF default 0,0085` vs `RF tuned 0,0107` terkecil di antara 3 pohon ber-*Nested-CV*), provenance `C=0,3`, efek prevalensi pada *AP* tanpa `Enrolled`, ketiadaan data waktu *dropout* pada `#801`, & 7 keterbatasan riset | **PASS** |
| 9 | `audits/UAS_COMPLIANCE_AUDIT.md` | Penilaian jujur 10 kriteria UAS tanpa inflasi `PASS` (`4 PASS`, `5 PARTIAL`, `0 NOT MET`, `0 NOT VERIFIABLE`, `1 N/A`) | **4 PASS / 5 PARTIAL / 1 N/A** |
| 10 | `audits/FINAL_CORRECTIVE_VALIDATION.md` | Regresi teknis `8/8`: *live Restart Kernel & Run All* pada salinan notebook, sinkronisasi generator -> MD/DOCX/PDF, ketiadaan kontradiksi protokol/provenance/path pribadi, pembatas metrik, & kebersihan folder eksperimen | **TECHNICAL_REGRESSION_PASS (bukan pengganti telaah manusia)** |
| 11 | `audits/COEFFICIENT_PROVENANCE_AUDIT.md` | Audit matematis perbedaan `214` parameter log-odds lama (`60% Train n=2.654`: `13+6+194 OHE = 213 fitur + 1 intersep`) vs `228` fitur aktif (`80% Dev n=3.539`: `13+6+209 OHE = 228 fitur + 1 intersep = 229 parameter`) | **PASS** |
| 12 | `audits/INDEPENDENT_ENVIRONMENT_VERIFICATION.md` | Analisis penyebab deviasi `max_diff_live = 4,656e-05` pada lingkungan `Python 3.13.5 / scikit-learn 1.8.0` vs paritas `0,000e+00 <= 1e-6` pada lingkungan terkunci `Python 3.14.5 / scikit-learn 1.9.1` tanpa memperlebar toleransi | **LOCKED_ENV: PASS / CROSS_ENV: NOT VERIFIABLE** |
| 13 | `audits/FINAL_UAS4_CORRECTION_REPORT.md` | Laporan pengiriman korektif `UAS(4)` yang menjawab 14 pertanyaan wajib secara jujur (`PASS`, `PARTIAL`, `FAIL`, `NOT VERIFIABLE`, `NOT APPLICABLE`) | **TERDOKUMENTASI LENGKAP** |

---

## 2. Identitas Kriptografis Artefak Final (SHA-256)

| Berkas Artefak Final | Ukuran (Byte) | SHA-256 |
|---|---:|---|
| `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | `987.954` | `d59f5b03ee8915197d62883950e8c4928b8ffc712008261da03e938374f36bfb` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` | `1.121.622` | `8ea7e7811af75c9bb4bfb72ac4a29d53906fb0b258e7852a2ed6382c4fa0aafb` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.pdf` | `1.091.448` | `785392360bcc87378341adec68d74a130f9e322978393923c443e91e4f936782` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.md` | `59.031` | `96817f0b1761650c21ab1d9e9716431b5469b0082d76720a3e33081b37b27f22` |
| `UAS/Template.docx` *(tidak dimodifikasi)* | `214.296` | `1609d975d2daf99c76ec598ecadbebdb6fa7ff24edd7b280b86dee93f9d3a7da` |
| `dataset-asli.csv` *(akar workspace, tidak dimodifikasi)* | `533.230` | `3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae` |

---

## 3. Ringkasan Posisi Ilmiah Final

- **Pemilihan Model:** `LogisticRegression (C = 0,3)` dipertahankan di atas *Development Set* (`n = 3.539`) karena memberikan kompromi terbaik antara diskriminasi (`Mean CV AP = 0,8219 ± 0,0218` dibanding `GradientBoosting 0,8226 ± 0,0229`, selisih `+0,0008 ± 0,0133`, `GB` unggul `2/5` fold tanpa uji inferensial), kedekatan *calibration slope* (`0,9817`, berimbang dengan `GB ECE-10 0,0121` dan `Brier 0,1194`), *gap Train–CV* terkecil di antara model pembelajar prediktif (`+0,0256`), median waktu *single-fit* satu estimator terpilih `22,2×` lebih cepat di *Dev-only benchmark* (di luar biaya pencarian *Nested-CV*), dan keterjelasan *log-odds*. Kandidat `C = 0,3` berasal dari riwayat P12 yang melibatkan partisi uji historis, lalu diperiksa ulang secara internal pada *5×3 Nested-CV* (`4/5` lipatan).
- **Kelayakan Etis:** Prototipe dibatasi untuk skrining awal berbantuan manusia (`human-in-the-loop`), dan sebelum pengumpulan UAS atau submission ke OJS KONSTELASI penulis wajib menuntaskan konfirmasi pada `UAS/output/REMAINING_AUTHOR_ACTIONS.md`.
