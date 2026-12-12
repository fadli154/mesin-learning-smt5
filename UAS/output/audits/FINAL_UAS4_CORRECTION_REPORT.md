# Laporan Akhir Tindakan Korektif `UAS(4)` (`FINAL_UAS4_CORRECTION_REPORT.md`)

**Judul Penelitian:** Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama  
**Penulis:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Target Jurnal:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (`SINTA 4`, P-ISSN `2776-3102`, E-ISSN `2776-3374`)  
**Status Naskah:** `Draf penelitian / belum disubmit`  
**Tanggal Penyelesaian:** 2026-12-12  
**Arsip Pra-Koreksi:** `UAS/output/archive/pre_correction_uas4/` (`43` berkas aktif + manifes SHA-256 `pre_correction_uas4_sha256.csv`)

---

## Ringkasan Eksekutif Status Koreksi `UAS(4)`

Seluruh perbaikan pada putaran `UAS(4)` dikerjakan dengan prinsip *generator-first* (memperbaiki skrip pembangun sumber sebelum membangun ulang artefak turunan), mempertahankan toleransi paritas numerik ketat `1e-6` tanpa pelonggaran, serta melaporkan status apa adanya menggunakan lima kategori resmi: **`PASS`**, **`PARTIAL`**, **`FAIL`**, **`NOT VERIFIABLE`**, dan **`NOT APPLICABLE`**.

---

## Jawaban Lengkap atas 14 Pertanyaan Wajib Audit Akhir

### 1. Kesalahan awal apa saja yang ditemukan pada audit `UAS(4)`?
- **Status Evaluasi Awal:** **`FAIL` pada 1 klaim numerik & beberapa celah dokumentasi/otomasi sebelum perbaikan**
- **Rincian Temuan Awal:**
  1. **Klaim SD `RandomForest (tuned)` yang keliru (`CORRECTION 01` & `13`):** Naskah menyebut `RandomForest (tuned Nested-CV)` (`SD = 0,0107` / `0,010681`) memiliki simpangan baku CV *Average Precision* terkecil di antara seluruh model pembelajar prediktif, padahal pada `tabel01_cv_all_models_summary.csv` konfigurasi `RandomForest (default, n = 200)` memiliki `SD = 0,0085` (`0,008501`).
  2. **Transparansi aliran eksekusi *notebook* (`CORRECTION 02` & `15`):** Perlu pemisahan lebih tegas di dalam `05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` antara sel yang membaca artefak CSV hasil skrip eksperimen berat, sel yang menghitung ulang metrik langsung dari data mentah, serta protokol `MLP` konfigurasi tetap ber-*early stopping* (CV utama) versus `MLP (no-ES)` (*5×3 Nested-CV*).
  3. **Provenance `C = 0,3` dan ketersediaan bukti P11–P14 di dalam paket (`CORRECTION 03` & `07`):** Paket `UAS/` merujuk sejarah P11–P14, tetapi belum membundel berkas CSV bukti ringkasan P11–P14 secara lokal di dalam `UAS/output/provenance/` dan perlu menegaskan mana berkas `.ipynb` historis yang tetap berada di luar paket.
  4. **Cakupan validator *Claim-Evidence* (`CORRECTION 04`):** Validator sebelumnya memberi label lulus seragam tanpa memisahkan status `PARTIAL` (klaim dengan keterbatasan historis) dan `MANUAL_REVIEW_REQUIRED` (klaim interpretatif kualitatif), serta belum memeriksa isi `.docx` dan urutan pembanding SD secara eksplisit.
  5. **Ketiadaan *orchestrator* satu pintu (`CORRECTION 05`):** Belum tersedia skrip `run_full_pipeline.py` yang menjalankan urutan *fail-fast* dari verifikasi data/unit test hingga pembangunan ulang gambar, tabel, *notebook* (*fresh-kernel*), `.md`, `.docx`, `.pdf` (Word COM), validator, dan pembersihan *cache*.
  6. **Kegagalan paritas `1e-6` lintas versi pustaka (`CORRECTION 06`):** Pada lingkungan audit eksternal (`Python 3.13.5` / `scikit-learn 1.8.0`), agregasi pohon `RandomForest` menghasilkan `max_diff_live = 4,656e-05 > 1e-6` terhadap artefak yang dibuat di `Python 3.14.5` / `scikit-learn 1.9.1`, sedangkan skrip verifikasi belum memiliki *preflight* pencocokan `environment.json`.
  7. **Sisa path lokal pengguna & berkas *cache* (`CORRECTION 08`, `11`, `14`):** Beberapa berkas audit Markdown masih memuat path/URI lokal komputer pengembang, dan folder kerja memerlukan pembersihan otomatis `__pycache__`, `.pytest_cache`, `.pyc`, serta `.ipynb_checkpoints` ditambah `.gitignore`.
  8. **Detail kasus `#801` & provenance `214` vs `228` koefisien (`CORRECTION 09` & `10`):** Perlu penegasan eksplisit bahwa baik penyebab maupun **waktu terjadinya *dropout*** tidak tercatat pada kasus `#801`, serta perlu laporan audit khusus yang membuktikan secara matematis asal-usul angka `214` parameter pada eksperimen tahap awal versus `228` fitur (`229` parameter termasuk intersep) pada *Development Set* final.

---

### 2. Kesalahan mana yang telah diperbaiki sepenuhnya dan mana yang tetap berstatus keterbatasan?
- **Status:** **`PASS` untuk seluruh perbaikan teknis/naratif; `PARTIAL` / `NOT VERIFIABLE` dipertahankan secara jujur untuk keterbatasan historis & lintas-lingkungan**
- **Diperbaiki Sepenuhnya (`PASS`):**
  - Klaim SD `RandomForest` di seluruh generator, naskah `.md`/`.docx`/`.pdf`, matriks bukti (`CLM-06`, `CLM-08`), dan laporan audit.
  - Pemisahan protokol CV utama vs *5×3 Nested-CV* serta transparansi 4 kategori sel di *notebook*.
  - Pembundelan `7` CSV historis P11–P14 bebas-PII di `UAS/output/provenance/bundled_p11_p14_evidence/` beserta manifes SHA-256.
  - Validator substantif 10 kriteria berstatus 5 tingkat (`validate_claim_evidence.py`).
  - *Orchestrator* `run_full_pipeline.py` (mode `verify-and-rebuild` dan `full-rerun` + `--build-zip`).
  - *Environment preflight* pada `verify_reproduction.py` dan Bagian 9 *notebook* dengan toleransi `1e-6` tetap utuh.
  - Penjelasan ketiadaan waktu & penyebab *dropout* pada kasus `#801` serta pembuktian `214` vs `228` pada `COEFFICIENT_PROVENANCE_AUDIT.md`.
  - Penghapusan seluruh path pribadi pengguna (`0` hit pada seluruh berkas aktif) dan pembersihan seluruh *cache*.
- **Tetap Berstatus `PARTIAL` atau `NOT VERIFIABLE` secara Jujur (Tidak Diubah Menjadi `PASS` Palsu):**
  - Kemurnian *Test Set* (`n = 885`) dan sejarah pemilihan awal `C = 0,3` dari P12 tetap **`PARTIAL`** karena riwayat pemakaian lintas-pertemuan tidak dapat dihapus secara retrospektif.
  - Kesetaraan anggaran kandidat *Nested-CV* (`6` s.d. `24` kandidat) dan penghentian `MLP (no-ES)` pada `max_iter = 300` (`125` `ConvergenceWarning`) tetap **`PARTIAL`**.
  - Ketersediaan berkas `.ipynb` penuh P11–P14 di dalam paket `UAS/` berstatus **`PARTIAL`** (`7` CSV bukti utama dibundel lokal; notebook penuh P11–P14 tetap berada di folder induk luar `UAS/`).
  - Paritas numerik bit-level `<= 1e-6` pada lingkungan Python/`scikit-learn` yang berbeda versi (mis. `Python 3.13.5` / `scikit-learn 1.8.0`) berstatus **`NOT VERIFIABLE`** tanpa eksekusi ulang penuh di lingkungan tersebut.
  - Lima butir administratif penulis (`ACT-01` s.d. `ACT-05` pada `REMAINING_AUTHOR_ACTIONS.md`) tetap menunggu tanda tangan/verifikasi manusia penulis.

---

### 3. Berkas apa saja yang dimodifikasi atau dibuat baru?
- **Status:** **`PASS`**
- **Berkas Generator & Skrip yang Dimodifikasi / Dibuat Baru:**
  - `UAS/output/scripts/build_uas_manuscript.py` *(dimodifikasi)*
  - `UAS/output/scripts/build_uas_notebook.py` *(dimodifikasi)*
  - `UAS/output/reproducibility/scripts/validate_claim_evidence.py` *(ditulis ulang — 10 kriteria, 5 status)*
  - `UAS/output/reproducibility/scripts/verify_reproduction.py` *(dimodifikasi — preflight `environment.json` + paritas ketat `1e-6`)*
  - `UAS/output/reproducibility/scripts/final_corrective_validation.py` *(dimodifikasi — cek cakupan SD RF, `0` path lokal pengguna pada seluruh berkas aktif, & *live fresh-kernel execution*)*
  - `UAS/output/reproducibility/scripts/run_full_pipeline.py` *(dibuat baru — orchestrator Fase `A`–`N`)*
  - `UAS/.gitignore` *(dibuat baru)*
- **Artefak Utama yang Dibangun Ulang dari Generator:**
  - `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`
  - `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.md`
  - `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx`
  - `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.pdf`
  - `UAS/output/figures/fig01..fig05` & `UAS/output/tables/tabel01..tabel09` *(dibangun ulang melalui Fase `F` pipeline)*
- **Matriks Bukti, Provenance, & Laporan Audit yang Dimodifikasi / Dibuat Baru:**
  - `UAS/output/04_CLAIM_EVIDENCE_MATRIX.csv`
  - `UAS/output/provenance/historical_experiment_provenance.md` *(dibuat baru)*
  - `UAS/output/provenance/bundled_p11_p14_evidence/` *(dibuat baru — `7` berkas CSV bukti P11–P14)*
  - `UAS/output/audits/COEFFICIENT_PROVENANCE_AUDIT.md` *(dibuat baru)*
  - `UAS/output/audits/INDEPENDENT_ENVIRONMENT_VERIFICATION.md` *(dibuat baru)*
  - `UAS/output/audits/FINAL_UAS4_CORRECTION_REPORT.md` *(dibuat baru — laporan ini)*
  - `UAS/output/audits/CLAIM_EVIDENCE_VALIDATION.md`, `UAS/output/audits/FINAL_CORRECTIVE_VALIDATION.md`, `UAS/output/audits/SCIENTIFIC_AUDIT.md`, `UAS/output/audits/TEST_SET_USAGE_AUDIT.md`, `UAS/output/audits/UAS_COMPLIANCE_AUDIT.md`, `UAS/output/audits/REPRODUCIBILITY_AUDIT.md`, `UAS/output/audits/FORMATTING_AUDIT.md`, `UAS/output/audits/FINAL_QUALITY_REPORT.md`
  - `UAS/output/01_WORKSPACE_AUDIT.md`, `UAS/output/02_SKILL_USAGE_AUDIT.md`, `UAS/output/CORRECTIVE_ACTION_LOG.md`, `UAS/output/FINAL_CORRECTION_CHANGELOG.md`, `UAS/output/README.md`, `UAS/output/model_card.md`, `UAS/output/decision_log/FINAL_MODEL_SELECTION.md`

---

### 4. Apakah skrip generator diperbaiki terlebih dahulu sebelum dokumen hasil dibangun ulang?
- **Status:** **`PASS`**
- **Bukti:** Seluruh perubahan teks artikel, catatan kaki tabel, keterangan kasus `#801`, pemisahan protokol *notebook*, serta pemeriksaan *preflight* lingkungan diterapkan langsung pada `UAS/output/scripts/build_uas_manuscript.py` dan `UAS/output/scripts/build_uas_notebook.py`. Skrip `final_corrective_validation.py` mengimpor konstanta generator secara langsung dan memverifikasi kecocokan teks generator terhadap `.md`, `.docx`, dan `.ipynb` sehingga kesalahan lama tidak dapat muncul kembali saat *rebuild*.

---

### 5. Apakah seluruh keluaran (`.md`, `.docx`, `.pdf`, `.ipynb`, tabel, dan gambar) telah dibangun ulang secara nyata?
- **Status:** **`PASS`**
- **Bukti Artefak Hasil *Rebuild* Terakhir (`run_full_pipeline.py`):**
  - `UAS/output/figures/` (`fig01`–`fig05`, `300 DPI`) & `UAS/output/tables/` (`tabel01`–`tabel09`) dibangun ulang di `PHASE_F`.
  - `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`: `987.954` byte | SHA-256 `d59f5b03ee8915197d62883950e8c4928b8ffc712008261da03e938374f36bfb` (`PHASE_G_H`).
  - `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.md`: `59.031` byte | SHA-256 `96817f0b1761650c21ab1d9e9716431b5469b0082d76720a3e33081b37b27f22` (`PHASE_I_J`).
  - `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx`: `1.121.622` byte | SHA-256 `8ea7e7811af75c9bb4bfb72ac4a29d53906fb0b258e7852a2ed6382c4fa0aafb` (`PHASE_I_J`).
  - `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.pdf`: `1.091.448` byte | SHA-256 `785392360bcc87378341adec68d74a130f9e322978393923c443e91e4f936782` (`PHASE_K`, ekspor Microsoft Word 16.0 COM tepat **`15` halaman**, seluruh halaman 1–15 diperiksa secara visual).

---

### 6. Apakah angka simpangan baku (`SD`) `RandomForest` kini konsisten dengan CSV sumber di seluruh dokumen?
- **Status:** **`PASS`**
- **Bukti Numerik terhadap `experiments/final/cv_10_models_summary.csv` & `tables/tabel01_cv_all_models_summary.csv`:**
  - `DummyClassifier (most_frequent)`: `SD CV AP = 0,000715` (`0,0007`).
  - `RandomForest (default, n = 200)`: `SD CV AP = 0,008501` (`0,0085`) — paling kecil di antara seluruh konfigurasi pembelajar prediktif pada protokol utama.
  - `RandomForest (tuned Nested-CV)`: `SD CV AP = 0,010681` (`0,0107`) — paling kecil **di antara tiga konfigurasi berbasis pohon yang menjalani penyetelan *Nested-CV* pada protokol utama** (`DecisionTree tuned = 0,023156` [`0,0232`]; `GradientBoosting tuned = 0,022870` [`0,0229`]).
  - Klaim lama yang menyebut `RandomForest (tuned)` memiliki SD terkecil di antara semua model prediktif telah dihapus seluruhnya dan dicegah muncul kembali oleh asersi eksplisit pada `validate_claim_evidence.py` (`CLM-08`) serta `final_corrective_validation.py` (Cek 5).

---

### 7. Apakah protokol *Main 5-Fold CV* dan *Harmonized 5×3 Nested-CV* telah dipisahkan secara akurat?
- **Status:** **`PASS`**
- **Bukti:** Abstrak (ID & EN), Bagian `2.3` dan `3.1` manuskrip, ringkasan `222` kata serta Bagian 6–8 *notebook*, `model_card.md`, dan `MODEL_COMPARABILITY_AUDIT.md` secara konsisten memisahkan:
  1. **Validasi silang berstrata 5 lipatan utama (`10` konfigurasi, `Tabel 2`):** `DummyClassifier`, `LogReg (C = 1,0; C = 0,3)`, `DT/RF/GB default`, dan `MLP (32, ReLU, early_stopping=True)` dievaluasi sebagai konfigurasi tetap pada 5 lipatan luar yang sama, sedangkan tiga model pohon *tuned* (`DT`, `RF`, `GB`) memakai *inner 3-fold GridSearchCV*.
  2. **Protokol seragam *5×3 Nested-CV* tambahan (`5` keluarga, `Tabel 3`):** Kelima keluarga (`LogReg`, `DT`, `RF`, `GB`, dan `MLP no-ES max_iter=300`) seluruhnya menjalani *inner 3-fold GridSearchCV* pada lipatan luar identik, dengan pengungkapan jujur atas perbedaan anggaran kandidat (`6`, `24`, `12`, `12`, `8`) dan `125` `ConvergenceWarning` pada `MLP (no-ES)`.

---

### 8. Apakah provenance pemilihan `C = 0,3` dari Pertemuan 12 diungkapkan secara jujur?
- **Status:** **`PASS` untuk kejujuran pengungkapan & pembundelan bukti CSV; `PARTIAL` untuk kemurnian isolasi historis**
- **Bukti:** Naskah (`2.3`, `3.4`, `3.5`), *notebook* (Bagian 1, 6, 15, 18), `model_card.md`, `FINAL_MODEL_SELECTION.md`, `TEST_SET_USAGE_AUDIT.md`, dan `provenance/historical_experiment_provenance.md` menyatakan secara terbuka bahwa kandidat `C = 0,3` berasal dari pencarian Pertemuan 12 (`p12_05_lima_konfigurasi_terbaik_cv.csv`) pada skema `60/20/20` dan bahwa partisi uji `20%` (`n = 885`) pernah dievaluasi pada P11, P12, dan P14 sebelum tahap UAS. Konfirmasi ulang di dalam *Development Set* (`n = 3.539`) melalui *5×3 Nested-CV* (`C = 0,3` terpilih pada `4/5` lipatan luar) dilaporkan sebagai pemeriksaan konsistensi internal, bukan pemulihan *blind test* murni.

---

### 9. Apakah matriks *Claim-Evidence* diperiksa secara substantif tanpa menggelembungkan status `PASS`?
- **Status:** **`PASS` (`11 PASS / 4 PARTIAL / 2 MANUAL_REVIEW_REQUIRED / 0 NOT_VERIFIABLE / 0 FAIL`)**
- **Bukti:** `UAS/output/reproducibility/scripts/validate_claim_evidence.py` memeriksa 10 aspek teknis (keberadaan path bukti relatif terhadap `UAS/`, keterbacaan CSV/JSON, kelengkapan kolom/baris sumber, kecocokan angka terhitung terhadap teks klaim, validitas cakupan pembanding himpunan bagian, penempatan token di blok subbagian/tabel `.md`, serta keberadaan teks/tabel di `.docx`) dan menghasilkan `UAS/output/audits/CLAIM_EVIDENCE_VALIDATION.md`:
  - **`PASS` (`11` klaim):** `CLM-01, 02, 03, 05, 07, 08, 09, 10, 11, 12, 17`.
  - **`PARTIAL` (`4` klaim):** `CLM-04` (partisi uji historis), `CLM-06` (provenance P12 `C = 0,3`), `CLM-13` (anggaran kandidat *Nested-CV* tidak seragam `6..24`), `CLM-14` (evaluasi `n = 885` bersifat eksploratif-deskriptif).
  - **`MANUAL_REVIEW_REQUIRED` (`2` klaim):** `CLM-15` (interpretasi kualitatif kasus salah klasifikasi termasuk `#801`), `CLM-16` (kecukupan statistik audit subkelompok dengan lebar bootstrap CI95 hingga `0,4253`).
  - **`NOT_VERIFIABLE`:** `0` | **`FAIL`:** `0`.

---

### 10. Apakah *orchestrator* `run_full_pipeline.py` berhasil dijalankan dan mencatat tahap secara jujur?
- **Status:** **`PASS`**
- **Bukti:** Eksekusi `python UAS\output\reproducibility\scripts\run_full_pipeline.py --mode verify-and-rebuild` selesai dengan `exit code 0` dalam `237,31` detik:
  - `PHASE_A1` (verifikasi lingkungan), `PHASE_A2` (SHA-256 dataset mentah), `PHASE_A3` (`pytest` `6/6 passed`): **`EXECUTED_PASS`**.
  - `PHASE_B` s.d. `PHASE_E` (artefak CV 10 model, *Dev-only timing benchmark*, *5×3 Nested-CV*, dan audit terminasi MLP): dicatat secara jujur sebagai **`REUSE_OF_VERIFIED_ARTIFACTS`** pada mode `verify-and-rebuild` (seluruh artefak tersebut sebelumnya dihasilkan dari kode sumber yang sama pada lingkungan terkunci, dan pengguna dapat menjalankan `--mode full-rerun` untuk mengeksekusi ulang seluruh perhitungan dari nol).
  - `PHASE_F` (build 5 gambar & 9 tabel), `PHASE_G_H` (build + eksekusi *fresh-kernel notebook*), `PHASE_I_J` (build `.md` & `.docx`), `PHASE_K` (ekspor PDF `15` halaman via Microsoft Word COM), `PHASE_L` (`validate_claim_evidence.py`), `PHASE_M` (`final_corrective_validation.py` `8/8`), `PHASE_N` (pembersihan *cache*): **`EXECUTED_PASS`**.

---

### 11. Lingkungan komputasi eksak apa yang digunakan, dan bagaimana status reproduksi lintas-lingkungan?
- **Status:** **`PASS` pada lingkungan pengembang terkunci; `NOT VERIFIABLE` untuk paritas ketat `1e-6` lintas versi pustaka tanpa *full rerun***
- **Spesifikasi Lingkungan Terverifikasi (`UAS/output/reproducibility/environment.json`):**
  - Sistem Operasi: `Windows 11` (`Windows-11-10.0.26200-SP0`, `AMD64`)
  - Prosesor: `AMD Ryzen 7 7435HS` (`16` *logical cores*)
  - Python: `3.14.5`
  - Pustaka Inti: `scikit-learn 1.9.1`, `numpy 2.4.4`, `scipy 1.17.1`, `pandas 3.0.6`, `matplotlib 3.10.8`, `joblib 1.5.3`, `python-docx 1.2.0`, `nbclient 0.10.4`, `pytest 9.0.2`
  - Paritas pada lingkungan terkunci (`verify_reproduction.py`): `max_diff_live = 0,000e+00 <= 1,0e-06` (**`9/9 PASS`**).
  - Paritas pada lingkungan berbeda (mis. `Python 3.13.5` / `scikit-learn 1.8.0`): *preflight* mengembalikan **`NOT_VERIFIABLE_ENVIRONMENT_MISMATCH`** tanpa melonggarkan ambang `1e-6`, didokumentasikan pada `audits/INDEPENDENT_ENVIRONMENT_VERIFICATION.md`.

---

### 12. Apakah eksekusi *notebook* dari *fresh kernel* berhasil dijalankan tanpa error?
- **Status:** **`PASS`**
- **Bukti:** `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` dibangun ulang dari `build_uas_notebook.py`, dijalankan dari *fresh kernel* melalui `nbclient` pada `PHASE_G_H` (`30` sel total, `11` sel kode bernomor urut `[1]..[11]`, `0` output error, `0` penanda `TODO`, `0` penekanan peringatan konvergensi), kemudian diuji ulang sekali lagi dengan mengosongkan seluruh output salinan sementara dan menjalankan *Restart Kernel & Run All* secara live di dalam `final_corrective_validation.py` (Cek 1: **`PASS`**).

---

### 13. Apakah paket aktif dan arsip ZIP final bebas dari berkas *cache* serta path pribadi pengguna?
- **Status:** **`PASS`**
- **Bukti Pemeriksaan Kebersihan:**
  - Pemindaian otomatis Cek 6 pada `final_corrective_validation.py` terhadap seluruh berkas teks aktif di bawah `UAS/` (di luar `archive/`): **`local_path_hits = 0`** (`0` kemunculan URI skema berkas lokal, direktori profil pengguna Windows, maupun path absolut komputer pengembang).
  - Pembersihan otomatis `clean_caches()` dan pengemasan `build_clean_zip()` memastikan **`0` direktori `__pycache__`**, **`0` direktori `.pytest_cache`**, **`0` berkas `.pyc`/`.pyo`**, dan **`0` direktori `.ipynb_checkpoints`** baik di dalam pohon direktori `UAS/` maupun di dalam arsip ZIP final `UAS_Final_Clean.zip` (rincian jumlah berkas dan SHA-256 arsip ZIP tercatat pada tanda terima eksternal `UAS_Final_Clean.zip.sha256` di akar *workspace* agar tidak menimbulkan perubahan hash swarujuk di dalam arsip).

---

### 14. Keterbatasan ilmiah dan teknis apa yang masih tersisa dan wajib diketahui pemeriksa?
- **Status:** **`PARTIAL` / `TERDOKUMENTASI TRANSPARAN`**
- **Daftar Keterbatasan Aktual yang Dipertahankan Tanpa Disembunyikan:**
  1. **Riwayat pemakaian partisi uji `n = 885` & provenance `C = 0,3`:** Partisi uji `20%` pernah dievaluasi pada P11, P12, dan P14 serta terlibat saat memilih kandidat `C = 0,3` pada P12; oleh sebab itu seluruh metrik `n = 885` diposisikan sebagai evaluasi eksploratif-deskriptif dan keputusan model utama bertumpu pada evaluasi *Development Set* (`n = 3.539`).
  2. **Right-censoring kelas `Enrolled` (`17,95%`):** Mahasiswa berstatus aktif pada titik potong data dikelompokkan sebagai non-*dropout* (`0`) meskipun hasil akhir studinya belum teramati; selain itu dataset UCI `#697` tidak mencatat penyebab maupun waktu spesifik terjadinya *dropout* (seperti terlihat pada kasus `#801`).
  3. **Ketidaksetaraan ruang pencarian *Nested-CV* & batas iterasi `MLP (no-ES)`:** Anggaran kandidat pada protokol *5×3 Nested-CV* berkisar `6` hingga `24` kombinasi karena kendala komputasi CPU, dan `MLP (no-ES)` mencapai batas `max_iter = 300` dengan `125` `ConvergenceWarning` (`120` *inner* + `5` *outer*).
  4. **Ketiadaan uji inferensial formal & ketiadaan validasi eksternal/temporal:** Selisih *Mean CV AP* antara `GradientBoosting` (`0,8226`) dan `LogisticRegression (C = 0,3)` (`0,8219`) sebesar `+0,0008` tidak diuji dengan uji signifikansi inferensial; indikator makroekonomi hanya memiliki `10` kombinasi unik tanpa kolom tahun kohort sehingga *temporal holdout* maupun generalisasi lintas-institusi belum teruji.
  5. **Berkas `.ipynb` historis P11–P14 di luar paket `UAS/`:** Tujuh CSV bukti ringkasan P11–P14 telah dibundel di `UAS/output/provenance/bundled_p11_p14_evidence/`, namun berkas notebook penuh P11–P14 berada di folder pertemuan induk di luar `UAS/`.
  6. **Ketergantungan platform untuk ekspor PDF eksak & paritas bit-level:** Ekspor PDF `15` halaman yang persis mengikuti mesin tata letak `Template.docx` menggunakan Microsoft Word 16.0 COM di Windows, dan paritas float ketat `<= 1e-6` terikat pada `Python 3.14.5` / `scikit-learn 1.9.1`.
  7. **Tindakan verifikasi manusia penulis (`ACT-01` s.d. `ACT-05`):** Konfirmasi alamat surel korespondensi, persetujuan pernyataan integritas akademik & AI, pemeriksaan visual pra-unggah, serta keputusan pengumpulan/submission tetap merupakan tanggung jawab penulis pada `UAS/output/REMAINING_AUTHOR_ACTIONS.md`.
