# Laporan Kualitas Akhir Paket Penelitian UAS (`FINAL_QUALITY_REPORT.md`)

**Penulis:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Target Jurnal:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (`SINTA 4`, P-ISSN `2776-3102`, E-ISSN `2776-3374`, status: **`Not submitted`**)  
**Tanggal Finalisasi:** 2026-12-12

---

## 1. Ringkasan Konsolidasi Sepuluh Laporan Audit

| No | Laporan Audit | Lingkup Utama | Status Akhir |
|---:|---|---|---|
| 1 | `audits/TEST_SET_USAGE_AUDIT.md` | Audit forensik P11–P14 atas partisi uji historis `n = 885` | **PARTIAL historis terdokumentasi jujur** |
| 2 | `audits/MODEL_COMPARABILITY_AUDIT.md` | Keseragaman protokol `5×3 Nested-CV`, ketidaksetaraan anggaran (`6..24`), provenance `C=0,3`, & audit `125` *ConvergenceWarning* MLP | **PARTIAL jujur (keterbatasan anggaran & MLP tercatat)** |
| 3 | `audits/REPRODUCIBILITY_AUDIT.md` | Paket portabel, `pytest 6/6`, `verify_reproduction.py 7/7`, `audit_mlp_warnings.py`, `validate_claim_evidence.py`, & notebook 30 sel tanpa warning suppression | **TECHNICAL_PASS (Windows 11 local env)** |
| 4 | `audits/CLAIM_EVIDENCE_VALIDATION.md` | Validasi otomatis `17/17` klaim `04_CLAIM_EVIDENCE_MATRIX.csv` (11 kolom seragam, 100% path relatif `UAS/` ditemukan) | **PASS** |
| 5 | `05_REFERENCE_AUDIT.md` & `audits/CITATION_AUDIT.md` | 25 rujukan IEEE `[1]`..`[25]` (`88,0%` jurnal) beserta tabel klasifikasi `Metadata`/`Abstract`/`Full Text`/`Claim Support` | **PASS** |
| 6 | `audits/LANGUAGE_AUDIT.md` | Penerapan `anti-ai-writing` + `humanizer`, penghapusan klaim berlebih, EYD V, `191`/`180` kata isi abstrak | **PASS (*CLEAR*)** |
| 7 | `audits/FORMATTING_AUDIT.md` | Jarak paragraf eksak `Template.docx` (`79,4 / 28,4 / 6,0 pt`), `15` halaman Word COM, 5 figur, 7 tabel | **PASS** |
| 8 | `audits/SCIENTIFIC_AUDIT.md` | Batas klaim statistik non-inferensial, kalibrasi berimbang, kasus `#117`/`#535` faktual, & 6 keterbatasan riset | **PASS** |
| 9 | `audits/UAS_COMPLIANCE_AUDIT.md` | Penilaian jujur 10 kriteria UAS tanpa inflasi `PASS` (`5 PASS`, `4 PARTIAL`, `0 NOT MET`, `0 NOT VERIFIABLE`, `1 N/A`) | **5 PASS / 4 PARTIAL / 1 N/A** |

---

## 2. Identitas Kriptografis Artefak Final (SHA-256)

| Berkas Artefak Final | Ukuran (Byte) | SHA-256 |
|---|---:|---|
| `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | `980.423` | `30d228bab8f53ac3691066394e26cfa6c83311b4b84ce8edf1b387f582822d65` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` | `1.117.617` | `1039b0c937316ee76231452378097925d3b5ac17ace8de52a48bd7a45ff6531a` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.pdf` | `1.088.802` | `7d6e5d993518b740d7bd4a1a62cf77c74f7f2ca5de733954ccee4fe1e9615a6f` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.md` | `56.987` | `fd4e55c1b686d033db63d166c432e1103eec5c06b035423a655a8fb13fd107c1` |
| `UAS/Template.docx` *(tidak dimodifikasi)* | `214.296` | `1609d975d2daf99c76ec598ecadbebdb6fa7ff24edd7b280b86dee93f9d3a7da` |
| `dataset-asli.csv` *(akar workspace, tidak dimodifikasi)* | `533.230` | `3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae` |

---

## 3. Ringkasan Posisi Ilmiah Final

- **Pemilihan Model:** `LogisticRegression (C = 0,3)` dipertahankan di atas *Development Set* (`n = 3.539`) karena memberikan kompromi terbaik antara diskriminasi (`Mean CV AP = 0,8219 ± 0,0218` dibanding `GradientBoosting 0,8226 ± 0,0229`, selisih `+0,0008 ± 0,0133`, `GB` unggul `2/5` fold tanpa uji inferensial), kedekatan *calibration slope* (`0,9817`, berimbang dengan `GB ECE-10 0,0121` dan `Brier 0,1194`), *gap* terendah (`+0,0256`), kecepatan `22,2×` lebih cepat di *Dev-only benchmark*, dan keterjelasan *log-odds*.
- **Kelayakan Etis:** Prototipe dibatasi untuk skrining awal berbantuan manusia (`human-in-the-loop`), dan sebelum pengumpulan UAS atau submission ke OJS KONSTELASI penulis wajib menuntaskan konfirmasi pada `UAS/output/REMAINING_AUTHOR_ACTIONS.md`.
