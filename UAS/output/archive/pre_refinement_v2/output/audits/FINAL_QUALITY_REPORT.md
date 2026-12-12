# Laporan Kualitas Akhir Paket Penelitian UAS (`FINAL_QUALITY_REPORT.md`)

**Penulis:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Target Jurnal:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (`SINTA 4`, P-ISSN `2776-3102`, E-ISSN `2776-3374`, status: **`Not submitted`**)  
**Tanggal Finalisasi:** 2026-12-12

---

## 1. Ringkasan Eksekutif

Seluruh paket artefak UAS di `UAS/` telah diaudit ulang secara forensik, diperbaiki terhadap seluruh temuan kritis pra-koreksi (yang tersimpan utuh pada `UAS/output/archive/pre_correction/`), dieksekusi ulang secara terprogram di atas dataset UCI `#697`, dan disinkronkan antara kode portabel, notebook resmi, 9 tabel CSV, 5 figur berwarna 300 DPI, naskah Word/PDF 15 halaman, serta 9 laporan audit.

---

## 2. Konsolidasi Sembilan Berkas Audit

| No | Laporan Audit | Lingkup Utama | Status Akhir |
|---:|---|---|---|
| 1 | `audits/TEST_SET_USAGE_AUDIT.md` | Pemindaian historis P11–P14 terhadap `X_test`/`y_test` (`n = 885`) | **PARTIAL historis terdokumentasi jujur** |
| 2 | `audits/MODEL_COMPARABILITY_AUDIT.md` | Kesetaraan tuning, CV utama 10-model, dan *Harmonized 5×3 Nested-CV* | **PASS** |
| 3 | `audits/REPRODUCIBILITY_AUDIT.md` | Paket portabel `reproducibility/`, `pytest` (`6/6`), `verify_reproduction.py` (`7/7`), dan eksekusi notebook bersih (`30` sel, `0` error) | **TECHNICAL_PASS** |
| 4 | `05_REFERENCE_AUDIT.md` & `audits/CITATION_AUDIT.md` | 25 pustaka IEEE terurut `[1]`..`[25]`, `88,0%` jurnal, pembedaan metadata penerbit vs sumber penuh (`[8]`, `[23]`, `[24]`) | **PASS** |
| 5 | `audits/LANGUAGE_AUDIT.md` | Penerapan `anti-ai-writing` & `humanizer`, EYD V, koma desimal, `196`/`200` kata isi abstrak | **PASS (*CLEAR*)** |
| 6 | `audits/FORMATTING_AUDIT.md` | Kesesuaian `UAS/Template.docx` (*15 halaman*, 5 figur, 7 tabel bebas border vertikal, inspeksi PDF lengkap) | **PASS** |
| 7 | `audits/SCIENTIFIC_AUDIT.md` | Pencegahan kebocoran data, `228` kolom pasca-encoding, benchmark `Dev-only`, kalibrasi OOF, koefisien LogReg, dan batas klaim | **PASS** |
| 8 | `audits/UAS_COMPLIANCE_AUDIT.md` | Kepatuhan 10 kriteria UAS (`8 PASS`, `1 PARTIAL [UAS-05]`, `0 NOT MET`, `1 NOT APPLICABLE [UAS-10]`) | **8 PASS / 1 PARTIAL / 1 N/A** |

---

## 3. Identitas Kriptografis Artefak Final (SHA-256)

| Berkas Artefak Final | Ukuran (Byte) | SHA-256 |
|---|---:|---|
| `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | `965.300` | `150f32f44acebd86428a10de9467b10e1879b124f985a572ac727fc00112c0f1` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` | `1.117.436` | `aa06f8d5580e99384d47c7423761fda4d40cd103a052ab0ad9efba0d6e92708a` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.pdf` | `1.088.242` | `73fbc668747776c656284203ae41d4fa5cac5f285c047780bc90e0c3c83be935` |
| `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.md` | `56.703` | `ad91b4682d90994518bfd57e42c66f7d5c108ef3d0e8e5a91b1d399dd50cb28d` |
| `UAS/Template.docx` *(tidak dimodifikasi)* | `214.296` | `1609d975d2daf99c76ec598ecadbebdb6fa7ff24edd7b280b86dee93f9d3a7da` |
| `dataset-asli.csv` *(akar workspace, tidak dimodifikasi)* | `533.230` | `3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae` |

---

## 4. Ringkasan Bukti Kunci Penelitian

- **Keputusan Model Acuan (`decision_log/FINAL_MODEL_SELECTION.md`):** `LogisticRegression (C = 0,3)` dipilih di atas *Development Set* (`n = 3.539`) karena mencapai `Mean CV AP = 0,8219 ± 0,0218` yang praktis setara dengan `GradientBoosting (Nested-CV)` (`0,8226 ± 0,0229`, selisih `+0,0008 ± 0,0133`), namun memiliki kesenjangan *Train–CV* terendah (`+0,0256`), kalibrasi OOF paling mendekati garis ideal (`ECE-10 = 0,0165`, *slope* `0,9817`, `Brier = 0,1198`), waktu fit *Dev-only* `22,2×` lebih cepat (`0,1238 detik` vs `2,7504 detik`), dan koefisien *log-odds* yang dapat ditafsirkan langsung.
- **Relevansi Etis & Batas Penggunaan:** Karena `65,79%–83,33%` positif palsu pada partisi uji historis (`n = 885`) merupakan mahasiswa `Enrolled` yang tersensor kanan dan subkelompok kecil (`Beasiswa = 1`, `n_pos = 19`; `Internasional = 1`, `n = 24`) memiliki interval Wilson 95% yang lebar, sistem hanya dibenarkan sebagai **prototipe pendukung keputusan berbasis manusia (*human-in-the-loop*)** untuk pendampingan akademik suportif.
