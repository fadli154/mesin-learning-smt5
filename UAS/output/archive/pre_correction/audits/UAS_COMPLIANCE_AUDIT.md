# Audit Kepatuhan Ketentuan UAS Pembelajaran Mesin (`UAS_COMPLIANCE_AUDIT.md`)

**Acuan Tugas Dosen:** `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` & Proyek `Pertemuan 14/241730042_Fadli_Hifziansyah_Proyek_P14`  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **LULUS (*COMPLIANT*)**

---

## Daftar Periksa Kepatuhan UAS

| No | Persyaratan Resmi UAS Dosen | Pemenuhan pada Artikel & Artefak Proyek | Status |
|---:|---|---|:---:|
| 1 | Dikerjakan individu dengan identitas & sumber data legal berlisensi jelas | Penulis tunggal Fadli Hifziansyah (`241730042`), dataset publik UCI ID `#697` (`DOI: 10.24432/C5MC89`, lisensi `CC BY 4.0`). | **PASS** |
| 2 | Bebas data pribadi, token, kata sandi, atau kredensial | Seluruh kasus error menggunakan indeks posisi anonim (`#801`, `#535`, `#117`, `#38`); `0` kredensial/token di seluruh berkas. | **PASS** |
| 3 | Pemisahan data meniru penggunaan nyata & mencegah *leakage* | Pembatasan `28` fitur murni hingga akhir Semester Pertama (`Tabel 1`), pemisahan `80% Development (3.539)` / `20% Test (885)` sebelum transformasi, seluruh prapemrosesan di dalam `Pipeline`. | **PASS** |
| 4 | Satu *baseline* + minimal tiga model kandidat dari pendekatan berbeda dibandingkan adil | `1` *baseline* (`DummyClassifier`) + `4` keluarga model (`LogisticRegression`, `DecisionTree`, ansambel pohon `RandomForest` & `GradientBoosting`, serta `MLPClassifier` = total `10` konfigurasi) pada data, *fold*, *pipeline*, dan metrik yang sama (`Tabel 2`). | **PASS** |
| 5 | Penyetelan *hyperparameter* tanpa menyentuh *Test Set* | Penyetelan dilakukan murni melalui *Nested Cross-Validation* di dalam *Development Set*; hasil per *fold*, rata-rata ± SD, dan *benchmark* waktu komputasi tersedia (`Tabel 2`, `Tabel 3`, `experiments/02_uas_cv_all_models_per_fold.csv`). | **PASS** |
| 6 | Evaluasi *Test Set* satu kali setelah model dikunci + pengungkapan riwayat | Dievaluasi satu kali setelah konfigurasi dikunci (`Tabel 4`, `Gambar 3`), disertai pengungkapan jujur bahwa partisi *Test Set* (`n = 885`) memiliki riwayat evaluasi pada P11–P12. | **PASS** |
| 7 | Analisis kesalahan (>= 3 kasus/segmen), audit subkelompok, *model card*, & batas etika | `4` kasus kesalahan lintas keluarga model (`Tabel 5`), audit `11` subkelompok demografis + `2` kelas negatif dengan selang kepercayaan Wilson 95% (`Tabel 6`, `Gambar 4`), analisis sensitivitas tanpa `Enrolled` (`Tabel 7`), serta batas larangan keputusan punitif otomatis (`Subbab 3.5`). | **PASS** |
| 8 | Keterhubungan setiap klaim artikel ke bukti & pengungkapan penggunaan AI | Dipetakan lengkap pada `04_CLAIM_EVIDENCE_MATRIX.csv` (`15` gugus klaim utama terverifikasi); bantuan *Antigravity* dan *ChatGPT* diungkapkan secara jujur pada `Subbab 3.5`, tanpa klaim palsu status penerimaan jurnal (*status naskah: draf siap kirim / belum disubmit*). | **PASS** |
