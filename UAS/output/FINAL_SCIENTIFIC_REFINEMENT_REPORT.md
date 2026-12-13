# Laporan Penyempurnaan Ilmiah Akhir & Kesiapan Pengumpulan (`FINAL_SCIENTIFIC_REFINEMENT_REPORT.md`)

**Judul Penelitian:** Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama  
**Penulis:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Target Jurnal:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (`SINTA 4`, P-ISSN `2776-3102`, E-ISSN `2776-3374`)  
**Status Naskah:** **`Draf penelitian / belum disubmit`**  
**Tanggal Laporan:** 2026-12-13  
**Arsip Cadangan Pra-Penyempurnaan:** `UAS/output/archive/pre_refinement_uas5/` (`18` berkas + manifes `pre_refinement_uas5_sha256.csv`)

---

## 1. Pembaruan Literatur Ilmiah 2023–2026 (Anti-Halusinasi)

Daftar pustaka diperbarui dari `25` menjadi **`30` rujukan terverifikasi** (`27/30 = 90,0%` artikel jurnal; `25/30 = 83,3%` terbit `2019–2026`; `11` rujukan periode `2023–2026`) melalui verifikasi DOI Crossref REST API dan pembacaan langsung naskah penuh *Open Access* di mana tersedia:

1. **`[4]` Duro, Gomes, Correia, Borges, & Bernardino (2026)**, *Computers*, 15(3), art. 164, Mar. 2026, `doi: 10.3390/computers15030164` — **`FULL_TEXT_VERIFIED`** (naskah penuh OA MDPI dibaca langsung). Mengoreksi klaim keliru ringkasan sekunder: tinjauan ini mengikuti pedoman **Kitchenham** atas **61 studi primer (2018–2025)** (bukan 63 studi maupun PRISMA), mendokumentasikan dominasi *Random Forest*, Regresi Logistik, *Decision Tree*, dan *Gradient Boosting* pada data terstruktur dibanding *deep learning*, ketergantungan dataset satu institusi, serta minimnya audit keadilan demografis.
2. **`[8]` Curbani, Zanella, & Zibetti (2026)**, *J. Appl. Res. High. Educ.*, ahead-of-print, pp. 1–18, Apr. 2026, `doi: 10.1108/JARHE-07-2025-0538` — **`ABSTRACT_REVIEWED` / `NOT_ACCESSED_FULL_TEXT`** (abstrak terstruktur JATS Emerald/Crossref diverifikasi penuh; naskah penuh berbayar tidak diklaim dibaca). Mengevaluasi 5 algoritma pada 4.394 mahasiswa teknik di Brasil di tiga tahap (pra-pendaftaran, akhir Semester Pertama, akhir Semester Ketiga) dengan validasi *out-of-time* dan penyesuaian ambang.
3. **`[12]` Realinho, Machado, Baptista, & Martins (2022)**, *Data*, 7(11), art. 146, `doi: 10.3390/data7110146` — **`FULL_TEXT_VERIFIED`**. Mengonfirmasi definisi status `Enrolled` pada batas durasi studi normal 3–4 tahun dan dominasi fitur Semester Kedua serta `Tuition fees up to date` pada *permutation importance* penuh.
4. **`[13]` Villar & de Andrade (2024)**, *Discov. Artif. Intell.*, 4(1), art. 2, Jan. 2024, `doi: 10.1007/s44163-023-00079-z` — **`FULL_TEXT_VERIFIED`** (menggantikan referensi umum lama). Mengevaluasi dataset Portalegre `4.424` mahasiswa dan secara eksplisit **meniadakan Regresi Logistik** akibat kekhawatiran multikolinearitas *VIF* tanpa regularisasi.
5. **`[16]` Arévalo-Cordovilla & Peña (2025)**, *Sci. Rep.*, 15(1), art. 29420, Aug. 2025, `doi: 10.1038/s41598-025-15388-9` — **`FULL_TEXT_VERIFIED`**. Menunjukkan pada 2.225 mahasiswa teknik di Ekuador bahwa *stacking ensemble* yang lebih kompleks tidak mengungguli dan lebih tidak stabil dibanding model dasar, serta menekankan audit keadilan lintas gender/sosial-ekonomi.
6. **`[21]` Hidayat, Afuan, & Jannah (2026)**, *J. Comput. Theor. Appl.*, 3(4), pp. 627–646, May 2026, `doi: 10.62411/jcta.15920` — **`FULL_TEXT_VERIFIED`** (20 halaman PDF OA dibaca penuh). Membuktikan validasi acak menggelembungkan *PR-AUC* dibanding validasi temporal *Leave-One-Cohort-Out (LOCO)*, memakai *Brier Score*, dan mengidentifikasi *silent dropout*.
7. **`[27]` Gutierrez-Pachas *et al.* (2023)**, *Educ. Sci.*, 13(2), art. 154, Feb. 2023, `doi: 10.3390/educsci13020154` — **`FULL_TEXT_VERIFIED`**. Membedakan klasifikasi biner statis dari pemodelan kesintasan (*survival analysis*) pada jendela pengamatan tersensor.

---

## 2. Perombakan *Research Gap* Berbasis Bukti

Bagian `1. Pendahuluan` dan `audits/SCIENTIFIC_AUDIT.md` (tabel sintesis 9 aspek) tidak lagi mengklaim bahwa prediksi *dropout* akhir Semester Pertama belum pernah diteliti. Naskah kini secara eksplisit mengakui penelitian akhir Semester Pertama sebelumnya (Berens *et al.* `[5]`, Kemper *et al.* `[6]`, Fernández-García *et al.* `[7]`, Curbani *et al.* `[8]`) dan menempatkan celah penelitian secara tepat pada kombinasi yang belum menyatu pada studi UCI ID 697 sebelumnya (`[12]`, `[13]`): (a) pembatasan kronologis ketat 28 fitur akhir Semester Pertama tanpa indikator Sem. 2/`Debtor`/`Tuition fees up to date`, (b) pengujian langsung Regresi Logistik berpenalti *L2* melawan ansambel pohon dan *MLP* pada matriks 228 fitur identik di dalam `Pipeline`, (c) evaluasi kalibrasi *out-of-fold* empat metrik (`Brier`, `ECE-10`, `slope`, `intercept`), serta (d) audit kesalahan spesifik terhadap penyensoran kanan (`right-censoring`) mahasiswa `Enrolled` (`17,95%`) dan ketidakpastian subkelompok Wilson 95%.

---

## 3. Penyempurnaan Abstrak Indonesia dan Inggris

- **`Abstrak` (ID):** **`196` kata isi** (`<= 200`), **`5` kata kunci** (`<= 5`).
- **`Abstract` (EN):** **`198` kata isi** (`<= 200`), **`5` kata kunci** (`<= 5`).
- Keduanya mencakup seluruh 10 unsur wajib (konteks, dataset UCI ID 697 `N = 4.424`, batas 28 fitur Sem. 1, 5 keluarga model, protokol CV utama vs *5×3 Nested-CV*, ringkasan angka *Development Set*, keseimbangan kalibrasi, konsentrasi *FP* `Enrolled` `65,79%–83,33%`, pemilihan model murni di `Dev` terpisah dari `AP = 0,8328` partisi uji historis, dan batasan pemakaian *human-in-the-loop*).

---

## 4. Penguatan Argumentasi Hasil dan Pembahasan

- **Perbandingan Non-Inferensial:** Selisih `GradientBoosting` (`0,8226 ± 0,0229`) vs `LogisticRegression (C = 0,3)` (`0,8219 ± 0,0218`) dilaporkan deskriptif (`+0,0008 ± 0,0133`; `GB` unggul `2/5` lipatan) tanpa uji signifikansi inferensial formal.
- **Kalibrasi OOF Seimbang:** Mengakui `GB` sedikit lebih rendah pada `Brier` (`0,1194` vs `0,1198`) dan `ECE-10` (`0,0121` vs `0,0165`), sementara `LogReg` lebih dekat ke garis kalibrasi ideal `(1, 0)` pada `slope` (`0,9817` vs `1,0682`) dan `intercept` (`-0,0128` vs `+0,0527`).
- **Analisis Kesalahan Observasional (`3.3`):** Menghapus klaim kausal lama ("mengungkap mengapa peningkatan kapasitas nonlinier tidak menaikkan *AP*") dan frasa "pola yang persis sama"; menjelaskan divergensi kasus perbatasan `#38` (`0,2589–0,7994`), ketiadaan data waktu maupun pemicu *dropout* pada `#801`, dan penyensoran kanan `#535`.
- **Sensitivitas Tanpa `Enrolled`:** Mengaitkan lonjakan *CV AP* ke `0,8753–0,9173` dengan perubahan definisi target, populasi evaluasi, dan pergeseran prevalensi positif (`32,12% -> 39,15%`; `Dummy AP` naik `+0,0702` dari `0,3213` ke `0,3915`).
- **Pembatas Metrik Ketat:** *Gap Train–CV* `+0,0256` dibatasi pada model pembelajar prediktif; `RF tuned SD = 0,0107` dibatasi pada tiga konfigurasi pohon ber-*Nested-CV* (mengakui `RF default SD = 0,0085`); rasio waktu `22,2×` (`0,1238` vs `2,7504` dtk) dibatasi pada median *single-fit Dev-only* di `AMD Ryzen 7 7435HS` (`Python 3.14.5 / scikit-learn 1.9.1`).

---

## 5. Pemilihan Model Tanpa Menggunakan Informasi Partisi Uji Historis

`Artikel_Ilmiah_UAS_Final`, `05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`, `decision_log/FINAL_MODEL_SELECTION.md`, dan `model_card.md` kini secara konsisten memisahkan:
1. **Dasar Seleksi (Murni *Development Set*, `n = 3.539`):** Keseimbangan *CV AP* (`0,8219`), *calibration slope* (`0,9817`), celah *Train–CV* (`+0,0256`), kecepatan *single-fit* (`0,1238` dtk), keterjelasan *log-odds*, serta konfirmasi internal *5×3 Nested-CV* (`C = 0,3` terpilih di `4/5` lipatan).
2. **Evaluasi Deskriptif Terpisah (`n = 885`, `AP = 0,8328`):** Tidak dijadikan alasan seleksi dan diungkapkan secara jujur pernah diakses pada tahap historis P11–P12 (termasuk provenance awal kandidat `C = 0,3` pada P12).

---

## 6. Keterbatasan Penelitian dan Tata Kelola Etika

Bagian `3.5`, `4. Kesimpulan`, dan `model_card.md` memuat **7 keterbatasan metodologis** serta **larangan tegas penggunaan otomatis** untuk lima keputusan berisiko tinggi: **(1) pemberian/pencabutan beasiswa**, **(2) penjatuhan sanksi akademik**, **(3) penentuan kelulusan**, **(4) seleksi penerimaan/daftar ulang**, dan **(5) pelabelan permanen mahasiswa**. Rekomendasi tindak lanjut mencakup validasi temporal antarkohort (*out-of-time* / *LOCO*), validasi eksternal pada perguruan tinggi Indonesia, pemodelan kesintasan (*survival/competing-risk*) untuk penyensoran kanan `Enrolled`, penyesuaian ambang berbasis kapasitas konseling, dan pemantauan *drift* serta kalibrasi prospektif.

---

## 7. Audit Referensi dan Sitasi

- **`30/30` rujukan terverifikasi** (`27/30 = 90,0%` jurnal; `25/30 = 83,3%` terbit `2019–2026`).
- **Kedalaman verifikasi jujur:** **`8` `FULL_TEXT_VERIFIED`** (`[4]`, `[12]`, `[13]`, `[16]`, `[21]`, `[27]`, `[28]`, `[29]`) dan **`22` `ABSTRACT_REVIEWED` / `NOT_ACCESSED_FULL_TEXT`**.
- **Konsistensi 1-ke-1:** Terverifikasi programatis `0` sitasi yatim, `0` rujukan tidak tersitasi, urutan `[1]`..`[30]` menaik ketat, serta kecocokan 1-ke-1 antara `build_uas_manuscript.py`, `references_verified.csv`, `references.bib`, dan seluruh cerminan `REFERENCE_AUDIT.md`.

---

## 8. Verifikasi Format Manuskrip dan Inspeksi Visual

- `Artikel_Ilmiah_UAS_Final.docx` (`1.123.175` byte, SHA-256 `02a62de00c025d6997f4464f2153183296bede73be6f54aca796ff0936a24efb`).
- `Artikel_Ilmiah_UAS_Final.pdf` (`1.030.370` byte, SHA-256 `a85a69b36f6ab8691f5eeaeffc9457c4b92764095e434ff2714fed2abfbe0add`), diekspor melalui Microsoft Word 16.0 COM tepat **`15` halaman** (`<= 15`, sesuai templat *KONSTELASI*).
- `Artikel_Ilmiah_UAS_Final.md` (`61.825` byte, SHA-256 `e879037a2b8112c1e818325196cf1f92e8545ded04fd9ca6cb7b798ef709cae2`).
- Seluruh 15 halaman PDF diperiksa secara visual (`0` *overflow*, `0` tumpang tindih tabel/gambar, perbaikan karakter `~` pada Halaman 13 menjadi `"sekitar"` terverifikasi bersih, rujukan `[30]` tuntas di dasar Halaman 15).

---

## 9. Status Notebook, Eksperimen, dan Pengujian Reproduksibilitas

- **Integritas Eksperimen Historis:** Tidak ada penambahan algoritma baru; `UAS/Template.docx`, `dataset-asli.csv`, dan arsip `Pertemuan 11`–`14` tetap utuh.
- **Notebook Resmi UAS:** `05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` (`988.194` byte, SHA-256 `695cdd3cdb4f9dda956f17ccbcb0e926383b3134942d4a17a10243cf4c2a424c`) memiliki `30` sel (`11/11` sel kode dieksekusi dari *fresh kernel*, `0` error, `0` `TODO`).
- **Rangkaian Verifikasi Otomatis:**
  - `pytest UAS/output/reproducibility/tests/ -v`: **`6/6 PASS`**.
  - `verify_reproduction.py`: **`9/9 PASS`** (`TECHNICAL_AND_STRICT_PARITY_PASS`, `max_diff_live = 0,000e+00 <= 1e-6` pada lingkungan terkunci `Python 3.14.5 / scikit-learn 1.9.1`; berstatus **`NOT VERIFIABLE`** lintas-versi seperti `Python 3.13.5 / scikit-learn 1.8.0` karena toleransi `1e-6` tidak diperlebar).
  - `validate_claim_evidence.py`: **`11 PASS`, `4 PARTIAL`, `2 MANUAL_REVIEW_REQUIRED`, `0 NOT_VERIFIABLE`, `0 FAIL`**.
  - `final_corrective_validation.py`: **`8/8 PASS`** (termasuk eksekusi live *fresh-kernel* notebook, paritas 30 referensi 1-ke-1, sapuan pola terlarang, dan `0` path pribadi).

---

## 10. Pemisahan Paket Pengumpulan dan Arsip Penelitian

Dua arsip ZIP terpisah bebas *cache* (`__pycache__`, `.pytest_cache`, `.pyc`, `.ipynb_checkpoints`) dan bebas path pribadi disusun di akar workspace:
1. **`UAS_Submission.zip`** (paket ringkas siap unggah dosen): `Artikel_Ilmiah_UAS_Final.docx`, `Artikel_Ilmiah_UAS_Final.pdf`, `05_UAS_Notebook_Final.ipynb`, `model_card.md`, `AI_USAGE_DISCLOSURE.md`, `CONTRIBUTION_STATEMENT.md`, `references_verified.csv`, `README.md` khusus paket pengumpulan, serta `evidence/{dataset_source.md, experiment_summary.csv, claim_evidence_matrix.csv}`.
2. **`UAS_Research_Archive.zip`** (arsip penelitian lengkap): seluruh direktori `UAS/` bebas *cache* beserta kode sumber, dataset/pengunduh, eksperimen final & *Harmonized Nested-CV*, konfigurasi, figur, tabel, seluruh audit, provenance P11–P14, dan arsip historis.
- Checksum SHA-256 pasca-pengemasan disimpan di berkas eksternal `UAS_Submission.zip.sha256`, `UAS_Research_Archive.zip.sha256`, dan `UAS_Research_Archive_manifest.csv` agar tidak bersifat swa-rujuk (*self-referential*).

---

## 11. Tindakan Penulis yang Masih Tersisa

Enam butir pada `UAS/output/REMAINING_AUTHOR_ACTIONS.md` (`ACT-01` s.d. `ACT-06`) sengaja **tidak** ditandatangani atau diisi atas nama penulis: verifikasi identitas/e-mail/tanda tangan integritas, peninjauan `CONTRIBUTION_STATEMENT.md`, keputusan akhir status pengumpulan UAS/jurnal, pembacaan penuh naskah & klaim naratif, verifikasi *clean-room* pada mesin lain bila diminta dosen, serta peninjauan langsung 30 rujukan (khususnya `22` rujukan berstatus `ABSTRACT_REVIEWED` termasuk Curbani *et al.* 2026).

---

## 12. Matriks Status Jujur Penyempurnaan Akhir

| No | Area Evaluasi | Status Jujur | Ringkasan Bukti & Alasan |
|---:|---|:---:|---|
| 1 | Pembaruan literatur 2023–2026 (Duro 2026, Curbani 2026, dkk.) | **PASS** | `30` rujukan terverifikasi (`90,0%` jurnal, `8` `FULL_TEXT_VERIFIED`, `22` `ABSTRACT_REVIEWED`), 1-ke-1 dengan generator/CSV/BibTeX |
| 2 | Perombakan *research gap* berbasis bukti | **PASS** | Tabel sintesis 9 aspek di `SCIENTIFIC_AUDIT.md` & Pendahuluan mengakui horizon Sem. 1 sudah diteliti (`[5]`–`[8]`) |
| 3 | Abstrak Indonesia & Inggris | **PASS** | `196` kata ID / `198` kata EN (`<= 200`), `5/5` kata kunci, 10 unsur wajib, pemisahan seleksi `Dev` vs `Test` historis |
| 4 | Hasil, pembahasan, kalibrasi, & analisis kesalahan | **PASS** | Non-inferensial, kalibrasi berimbang, overclaim `3.3` dihapus, prevalensi `Enrolled` & pembatas `SD`/`gap`/waktu tepat |
| 5 | Kebersihan historis *Test Set* (`n = 885`) sebagai *blind test* murni | **PARTIAL** | Seleksi tahap UAS murni memakai `Dev`, namun riwayat akses P11–P12 (termasuk kandidat awal `C = 0,3` P12) tak dapat dipulihkan retrospektif |
| 6 | Kesetaraan penuh anggaran pencarian *Nested-CV* & konvergensi `MLP (no-ES)` | **PARTIAL** | Anggaran kandidat tidak sama (`6..24`) dan `MLP (no-ES)` mencatat `125` peringatan konvergensi pada `max_iter = 300` |
| 7 | Tata kelola etika & 7 keterbatasan penelitian | **PASS** | 5 larangan keputusan otomatis eksplisit & 5 rekomendasi riset lanjutan tersinkronkan pada naskah & `model_card.md` |
| 8 | Format DOCX/PDF `Template.docx` & inspeksi visual | **PASS** | Tepat `15` halaman Word COM, 5 figur 300 DPI, 7 tabel 3-garis, `0` cacat visual halaman 1–15 |
| 9 | Reproduksibilitas lingkungan terkunci (`Py 3.14.5 / sklearn 1.9.1`) | **PASS** | `pytest 6/6`, `verify_reproduction.py 9/9` (`max_diff = 0,0`), `final_corrective_validation.py 8/8` (termasuk live fresh-kernel) |
| 10 | Reproduksibilitas *bit-level* lintas-versi pustaka | **NOT VERIFIABLE** | Deviasi minor `4,656e-05` pada `Python 3.13.5 / sklearn 1.8.0`; toleransi ketat `1e-6` sengaja dipertahankan |
| 11 | Verifikasi semantik bahasa alami otomatis 100% klaim | **PARTIAL** | `validate_claim_evidence.py`: `11 PASS / 4 PARTIAL / 2 MANUAL_REVIEW_REQUIRED / 0 FAIL`; telaah penulis manusia tetap diperlukan |
| 12 | Pengemasan terpisah `UAS_Submission.zip` & `UAS_Research_Archive.zip` | **PASS** | Kedua arsip dibangun terpisah, bebas cache, `0` path pribadi, checksum `.sha256` eksternal |
| 13 | Tanda tangan integritas, kontribusi penulis, & proses submission jurnal | **PARTIAL** / **NOT APPLICABLE** | `ACT-01`–`ACT-06` menunggu konfirmasi langsung mahasiswa (`PARTIAL`); proses editorial OJS *KONSTELASI* berstatus `NOT APPLICABLE` (`Draf penelitian / belum disubmit`) |

---

## 13. Keputusan Kesiapan Pengumpulan

1. **Kesiapan Pengumpulan UAS:** Secara teknis, metodologis, dan dokumenter, paket **`UAS_Submission.zip`** dan arsip **`UAS_Research_Archive.zip`** siap untuk **tinjauan akhir dan pengesahan langsung mahasiswa** guna menuntaskan `ACT-01`–`ACT-06` pada `UAS/output/REMAINING_AUTHOR_ACTIONS.md` sebelum diunggah kepada dosen.
2. **Kesiapan Submission Jurnal (SINTA 4 *KONSTELASI*):** Naskah telah memenuhi struktur, batas halaman (`15` halaman), abstrak (`<= 200` kata), dan komposisi rujukan (`30` rujukan, `90,0%` jurnal) templat *KONSTELASI*, dengan status jujur **`Draf penelitian / belum disubmit`**. Sebelum benar-benar diajukan ke OJS, penulis disarankan membaca langsung teks penuh rujukan kunci berbayar (terutama Curbani *et al.* 2026 bila akses perpustakaan tersedia) dan meninjau ulang seluruh pernyataan pribadi penulis.
