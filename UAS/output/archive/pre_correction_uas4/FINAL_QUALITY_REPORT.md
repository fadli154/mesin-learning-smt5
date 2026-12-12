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
| 3 | `audits/REPRODUCIBILITY_AUDIT.md` | Paket portabel, `pytest 6/6`, `verify_reproduction.py 7/7`, `audit_mlp_warnings.py`, `validate_claim_evidence.py`, `final_corrective_validation.py`, notebook 30 sel tanpa warning suppression, & folder `experiments/` bersih dari artefak lama | **TECHNICAL_PASS (Windows 11 / Python 3.14.5 / scikit-learn 1.9.1)** |
| 4 | `audits/CLAIM_EVIDENCE_VALIDATION.md` | Pemeriksaan terprogram `17/17` klaim: path bukti, keterbacaan CSV/JSON, penempatan token angka pada blok seksi/tabel `.md` yang dirujuk, & asersi seluruh angka klaim terhadap sumber (bukan verifikasi semantik bahasa alami menyeluruh) | **PASS (cakupan terbatas terdokumentasi)** |
| 5 | `05_REFERENCE_AUDIT.md` & `audits/CITATION_AUDIT.md` | 25 rujukan IEEE `[1]`..`[25]` (`88,0%` jurnal) beserta tabel klasifikasi `Metadata`/`Abstract`/`Full Text`/`Claim Support` | **PASS** |
| 6 | `audits/LANGUAGE_AUDIT.md` | Penerapan `anti-ai-writing` + `humanizer`, penghapusan `"balancing parity"` & klaim mutlak kebocoran/generalisasi, EYD V, `187`/`195` kata isi abstrak | **PASS (*CLEAR*)** |
| 7 | `audits/FORMATTING_AUDIT.md` | Jarak paragraf eksak `Template.docx` (`79,4 / 28,4 / 6,0 pt`), `15` halaman Word COM, 5 figur, 7 tabel | **PASS** |
| 8 | `audits/SCIENTIFIC_AUDIT.md` | Batas klaim statistik non-inferensial, provenance `C=0,3` (P12, melibatkan partisi uji historis), efek prevalensi pada *AP* tanpa `Enrolled`, pembatas `gap`/`SD` di antara model pembelajar prediktif, rasio waktu *single-fit*, & 7 keterbatasan riset | **PASS** |
| 9 | `audits/UAS_COMPLIANCE_AUDIT.md` | Penilaian jujur 10 kriteria UAS tanpa inflasi `PASS` (`4 PASS`, `5 PARTIAL`, `0 NOT MET`, `0 NOT VERIFIABLE`, `1 N/A`; `UAS-08` diturunkan ke `PARTIAL` karena validator bukan pembuktian semantik menyeluruh) | **4 PASS / 5 PARTIAL / 1 N/A** |
| 10 | `audits/FINAL_CORRECTIVE_VALIDATION.md` | Regresi teknis `8/8`: *live Restart Kernel & Run All* pada salinan notebook, sinkronisasi generator -> MD/DOCX/PDF, deteksi kontradiksi protokol MLP & provenance, pembatas metrik, kebersihan folder eksperimen, & kejujuran kepatuhan | **TECHNICAL_REGRESSION_PASS (bukan pengganti telaah manusia)** |

---

## 2. Identitas Kriptografis Artefak Final (SHA-256)

| Berkas Artefak Final | Ukuran (Byte) | SHA-256 |
|---|---:|---|
| `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | `984.736` | `6ff2b09734836e72c6bc912f46695185919e13c6197070cde7c126ab898e6201` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` | `1.118.543` | `3c742207904773d51b13eaff13d3f207e0ef99b7583dc9a18d0f2ff97a9ebd19` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.pdf` | `1.090.712` | `bed60ff0cacedd1cc111db53d964a3899aaf513cfba2f1f5fbc6cb9264bec0f5` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.md` | `58.876` | `49a0790811241b1f6962a32d9403549ef3fac30aed135912bba60476540dd11d` |
| `UAS/Template.docx` *(tidak dimodifikasi)* | `214.296` | `1609d975d2daf99c76ec598ecadbebdb6fa7ff24edd7b280b86dee93f9d3a7da` |
| `dataset-asli.csv` *(akar workspace, tidak dimodifikasi)* | `533.230` | `3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae` |

---

## 3. Ringkasan Posisi Ilmiah Final

- **Pemilihan Model:** `LogisticRegression (C = 0,3)` dipertahankan di atas *Development Set* (`n = 3.539`) karena memberikan kompromi terbaik antara diskriminasi (`Mean CV AP = 0,8219 ± 0,0218` dibanding `GradientBoosting 0,8226 ± 0,0229`, selisih `+0,0008 ± 0,0133`, `GB` unggul `2/5` fold tanpa uji inferensial), kedekatan *calibration slope* (`0,9817`, berimbang dengan `GB ECE-10 0,0121` dan `Brier 0,1194`), *gap Train–CV* terkecil di antara model pembelajar prediktif (`+0,0256`), median waktu *single-fit* satu estimator terpilih `22,2×` lebih cepat di *Dev-only benchmark* (di luar biaya pencarian *Nested-CV*), dan keterjelasan *log-odds*. Kandidat `C = 0,3` berasal dari riwayat P12 yang melibatkan partisi uji historis, lalu diperiksa ulang secara internal pada *5×3 Nested-CV* (`4/5` lipatan).
- **Kelayakan Etis:** Prototipe dibatasi untuk skrining awal berbantuan manusia (`human-in-the-loop`), dan sebelum pengumpulan UAS atau submission ke OJS KONSTELASI penulis wajib menuntaskan konfirmasi pada `UAS/output/REMAINING_AUTHOR_ACTIONS.md`.
