# Laporan Kualitas Akhir Paket Penelitian UAS (`FINAL_QUALITY_REPORT.md`)

**Penulis:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Target Jurnal:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (`SINTA 4`, P-ISSN `2776-3102`, E-ISSN `2776-3374`, status: **`Not submitted`**)  
**Tanggal Finalisasi:** 2026-12-12

---

## 1. Ringkasan Konsolidasi Sepuluh Laporan Audit

| No | Laporan Audit | Lingkup Utama | Status Akhir |
|---:|---|---|---|
| 1 | `audits/TEST_SET_USAGE_AUDIT.md` | Audit forensik P11–P14 atas partisi uji historis `n = 885` | **PARTIAL historis terdokumentasi jujur** |
| 2 | `audits/MODEL_COMPARABILITY_AUDIT.md` | Keseragaman protokol `5×3 Nested-CV`, ketidaksetaraan anggaran (`6..24`), provenance `C=0,3`, pemisahan status `EARLY_STOPPING_TRIGGERED` vs `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING`, & audit `120` inner + `5` outer = `125` peringatan MLP | **PARTIAL jujur (keterbatasan anggaran & MLP tercatat)** |
| 3 | `audits/REPRODUCIBILITY_AUDIT.md` | Paket portabel, `pytest 6/6`, `verify_reproduction.py 7/7`, `audit_mlp_warnings.py`, `validate_claim_evidence.py`, `final_corrective_validation.py`, & notebook 30 sel tanpa warning suppression | **TECHNICAL_PASS (Windows 11 local env)** |
| 4 | `audits/CLAIM_EVIDENCE_VALIDATION.md` | Validasi semantik otomatis `17/17` klaim `04_CLAIM_EVIDENCE_MATRIX.csv` (11 kolom seragam, 100% path relatif `UAS/`, keterbacaan CSV/JSON, anchor `Tabel 1–7`/`Gambar 4–5`/subbagian MD, & verifikasi numerik programatis) | **PASS** |
| 5 | `05_REFERENCE_AUDIT.md` & `audits/CITATION_AUDIT.md` | 25 rujukan IEEE `[1]`..`[25]` (`88,0%` jurnal) beserta tabel klasifikasi `Metadata`/`Abstract`/`Full Text`/`Claim Support` | **PASS** |
| 6 | `audits/LANGUAGE_AUDIT.md` | Penerapan `anti-ai-writing` + `humanizer`, penghapusan `"balancing parity"` & klaim mutlak kebocoran/generalisasi, EYD V, `191`/`191` kata isi abstrak | **PASS (*CLEAR*)** |
| 7 | `audits/FORMATTING_AUDIT.md` | Jarak paragraf eksak `Template.docx` (`79,4 / 28,4 / 6,0 pt`), `15` halaman Word COM, 5 figur, 7 tabel | **PASS** |
| 8 | `audits/SCIENTIFIC_AUDIT.md` | Batas klaim statistik non-inferensial, kalibrasi berimbang, kasus `#117`/`#535`/`#801` faktual, & 7 keterbatasan riset (termasuk 10 kombinasi makroekonomi/tanpa *temporal holdout*) | **PASS** |
| 9 | `audits/UAS_COMPLIANCE_AUDIT.md` | Penilaian jujur 10 kriteria UAS tanpa inflasi `PASS` (`5 PASS`, `4 PARTIAL`, `0 NOT MET`, `0 NOT VERIFIABLE`, `1 N/A`) | **5 PASS / 4 PARTIAL / 1 N/A** |
| 10 | `audits/FINAL_CORRECTIVE_VALIDATION.md` | Validasi teknis akhir (`7/7 PASS`): terminologi, pemisahan CV, pembagian warning MLP (`120+5`), rasio benchmark `Dev-only` `22,2×`, & sinkronisasi artefak | **PASS** |

---

## 2. Identitas Kriptografis Artefak Final (SHA-256)

| Berkas Artefak Final | Ukuran (Byte) | SHA-256 |
|---|---:|---|
| `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | `982.948` | `d2fd1dcc54ccb7c0ebdb0fb647c749b7d219a2c133d1a52223ffa079a132542b` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` | `1.118.086` | `30862fcdd185c97e761b9d0ed79d9268f3172f5ac74cddd76b96a65199fb9488` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.pdf` | `1.090.289` | `f67a426d98be9a9eeb7ebf849f83066d3592ea9d7e603a311a4bd407e08f7392` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.md` | `57.905` | `5399f103a42bea3494f32d08efee4e4d9f40d94b79e2f216419c9b2b796379e4` |
| `UAS/Template.docx` *(tidak dimodifikasi)* | `214.296` | `1609d975d2daf99c76ec598ecadbebdb6fa7ff24edd7b280b86dee93f9d3a7da` |
| `dataset-asli.csv` *(akar workspace, tidak dimodifikasi)* | `533.230` | `3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae` |

---

## 3. Ringkasan Posisi Ilmiah Final

- **Pemilihan Model:** `LogisticRegression (C = 0,3)` dipertahankan di atas *Development Set* (`n = 3.539`) karena memberikan kompromi terbaik antara diskriminasi (`Mean CV AP = 0,8219 ± 0,0218` dibanding `GradientBoosting 0,8226 ± 0,0229`, selisih `+0,0008 ± 0,0133`, `GB` unggul `2/5` fold tanpa uji inferensial), kedekatan *calibration slope* (`0,9817`, berimbang dengan `GB ECE-10 0,0121` dan `Brier 0,1194`), *gap* terendah (`+0,0256`), kecepatan `22,2×` lebih cepat di *Dev-only benchmark*, dan keterjelasan *log-odds*.
- **Kelayakan Etis:** Prototipe dibatasi untuk skrining awal berbantuan manusia (`human-in-the-loop`), dan sebelum pengumpulan UAS atau submission ke OJS KONSTELASI penulis wajib menuntaskan konfirmasi pada `UAS/output/REMAINING_AUTHOR_ACTIONS.md`.
