# Model Card: Prototipe Skrining Dini Risiko *Dropout* Mahasiswa Akhir Semester Pertama

---

## A. Model Overview
- **Nama Model:** `LogReg-Dropout-Sem1-UAS`
- **Versi:** `3.0-UAS` (dikonsolidasi 2026-12-31 pada paket portabel `UAS/03_Data_dan_Kode/`)
- **Jenis Tugas:** Klasifikasi biner probabilistik (*Supervised Binary Classification*)
- **Tujuan:** Mengestimasi probabilitas risiko putus studi (`Dropout = 1` vs bukan `Dropout = 0`) pada mahasiswa berdasarkan informasi pendaftaran dan capaian akademik hingga akhir Semester Pertama.
- **Tanggal:** 2026-12-31
- **Penulis Penelitian:** Fadli Hifziansyah (Penulis Pertama, NIM `241730042`, Kelas `5 INF B`) dan Ahmad Tabrani (Penulis Kedua, `ahmad.tabrani@uinbanten.ac.id`), Program Studi Informatika, Universitas Islam Negeri Sultan Maulana Hasanuddin Banten

## B. Intended Use
- **Tujuan Penggunaan:** Alat bantu penelitian akademik dan prototipe skrining awal risiko *dropout* berbasis bukti empiris bebas *temporal leakage*.
- **Pengguna yang Dituju:** Peneliti *Educational Data Mining*, unit analisis akademik perguruan tinggi, serta dosen pembimbing akademik / unit konseling dalam kerangka peninjauan manusia (*human-in-the-loop*).
- **Konteks Penggunaan:** Pemeringkatan prioritas awal untuk menawarkan pendampingan belajar, bimbingan akademik, atau layanan konseling secara suportif dan sukarela setelah nilai Semester Pertama terbit.
- **Keputusan yang Dapat Didukung:** Penjadwalan konsultasi sukarela dosen wali dan alokasi sumber daya bimbingan belajar semester kedua.

## C. Out-of-Scope Use (Larangan Penggunaan)
Model **DILARANG keras** digunakan untuk:
1. Menjatuhkan sanksi akademik atau memberhentikan mahasiswa (*drop out* administratif) secara otomatis.
2. Mencabut hak beasiswa, bantuan pendidikan, atau tunjangan keuangan mahasiswa.
3. Menentukan kelulusan akhir, nilai mata kuliah, atau menolak pendaftaran ulang mahasiswa.
4. Pengambilan keputusan individual tanpa peninjauan konteks non-akademik dan wawancara langsung oleh manusia.
5. Pelabelan negatif permanen atau stigmatisasi mahasiswa di sistem informasi akademik.
6. Penerapan langsung di perguruan tinggi Indonesia atau institusi lain tanpa validasi prospektif dan kalibrasi ulang pada kohort lokal.

## D. Dataset
- **Nama:** *Predict Students' Dropout and Academic Success*
- **Sumber Resmi:** UCI Machine Learning Repository, Dataset ID `#697` (`https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success`)
- **DOI Dataset & Artikel Sumber:** `10.24432/C5MC89`; Realinho *et al.* (*Data*, 2022, 7(11), 146, DOI `10.3390/data7110146`)
- **Lisensi:** Creative Commons Attribution 4.0 International (**CC BY 4.0**)
- **Ukuran Observasi:** `4.424` baris × `37` kolom asli (`0` nilai hilang, `0` duplikasi baris identik; hash SHA-256 LF `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`).
- **Definisi Target:** Pemetaan biner `label_dropout = (Target == "Dropout").astype(int)` menghasilkan *Dropout* = `1` (`1.421` / `32,12%`) dan gabungan bukan-*Dropout* = `0` (`3.003` / `67,88%`, terdiri atas `Graduate = 2.209` [`49,93%`] dan `Enrolled = 794` [`17,95%`]).
- **Populasi:** Mahasiswa program sarjana lintas bidang studi pada *Polytechnic Institute of Portalegre*, Portugal.
- **Potensi Bias & *Right-Censoring* `Enrolled`:** Sumber publik tidak menyertakan nomor induk mahasiswa maupun tahun masuk eksplisit, hanya 10 kombinasi unik nilai makroekonomi. Sebanyak `17,95%` observasi berstatus `Enrolled` masih aktif kuliah saat pengumpulan data berakhir (*right-censored*), sehingga model memprediksi *Dropout* tercatat lawan bukan-*Dropout* hingga titik tutup data, bukan kelulusan akhir yang pasti.

## E. Features
- **28 Fitur Terpilih (Akhir Semester Pertama):**
  - `13` fitur numerik (4 pendaftaran, 3 makroekonomi, 6 akademik Semester 1: `credited`, `enrolled`, `evaluations`, `approved`, `grade`, `without evaluations`).
  - `6` fitur biner `{0, 1}` (`Gender`, `Daytime/evening attendance`, `Displaced`, `Educational special needs`, `Scholarship holder`, `International`).
  - `9` fitur kategorikal nominal tak berurutan (`Marital status`, `Application mode`, `Course`, `Previous qualification`, `Nacionality`, pendidikan & pekerjaan orang tua).
- **Fitur yang Dikeluarkan (8 kolom):** `6` fitur akademik Semester Kedua (belum terbentuk pada titik prediksi, mencegah *temporal data leakage*) serta `2` variabel pembayaran (`Debtor`, `Tuition fees up to date`) karena ketidakjelasan cap waktu pembaruan pada dokumentasi UCI `#697`.
- Kolom `Target` asli dilarang masuk sebagai prediktor.

## F. Model Details
- **Kandidat Utama Terpilih:** `LogisticRegression(C=0.3, solver="lbfgs", max_iter=2000)` — dipertahankan sebagai model acuan **murni berdasarkan bukti *Development Set*** (`n = 3.539`: kompromi AP, stabilitas, *slope/intercept* kalibrasi, celah *Train–CV* terkecil model pembelajar, kecepatan *single-fit*, dan keterjelasan *log-odds*; skor partisi uji historis `n = 885` **tidak digunakan** sebagai dasar seleksi). Catatan provenance: `C=0,3` berasal dari eksplorasi historis P12 lalu dikonfirmasi ulang secara internal di *Development-only 5×3 Nested-CV* pada `4/5` lipatan.
- **Model Pembanding Lintas Keluarga:** `DummyClassifier(strategy="prior")`, `LogisticRegression(C=1.0)`, `DecisionTreeClassifier` (bawaan & *Nested-CV*), `RandomForestClassifier` (bawaan `n=200` & *Nested-CV*), `GradientBoostingClassifier` (bawaan & *Nested-CV*), serta `MLPClassifier((32,) ReLU, alpha=0.0001, early_stopping=True)` — dilengkapi protokol keseragaman *5×3 Nested-CV* (*outer 5-fold*, *inner 3-fold*, `Pipeline` identik, tetapi jumlah kandidat berbeda: `6` vs `24` vs `18` vs `24` vs `8` kandidat; varian `MLP ES` berstatus `EARLY_STOPPING_TRIGGERED` pada `24–35` iterasi tanpa peringatan, sedangkan `MLP no-ES` berstatus `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING` dengan `120` peringatan kandidat dalam + `5` refit luar = `125` di `max_iter=300` dan *overfit*).
- **Preprocessing dalam `Pipeline(ColumnTransformer)`:** Numerik -> `SimpleImputer(median)` + `StandardScaler()`; Biner -> `SimpleImputer(most_frequent)`; Nominal -> `SimpleImputer(most_frequent)` + `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`, menghasilkan `228` kolom fitur tertransformasi pada *Development Set* (`13` numerik + `6` biner + `209` *one-hot* nominal; total `229` parameter linear pada `LogisticRegression`). Catatan *MLP (ES)*: *outer validation* tetap terisolasi dari prapemrosesan, namun `10%` validasi internal ikut masuk saat fit prapemrosesan lipatan latih luar.
- **Ambang Evaluasi Operasional Standar:** `0,50` (ambang evaluasi deskriptif; **bukan** ambang optimal untuk kapasitas/kuota layanan konseling kampus).
- **Prosedur Validasi & Provenance:** Pembagian 80/20 berstrata (`SEED = 42`) memisahkan *Development Set* (`n = 3.539`) dan partisi uji historis (`n = 885`). Kandidat `C = 0,3` berasal dari riwayat P12 (melibatkan evaluasi partisi uji historis) sehingga tidak diklaim sejak awal murni bebas dari partisi uji; pada tahap UAS, evaluasi utama memakai *5-Fold Stratified Cross-Validation* (`inner 3-fold Nested-CV` khusus model pohon) serta protokol tambahan *5×3 Nested-CV* (`C = 0,3` terpilih di `4/5` lipatan) di *Development Set*. Rasio waktu `22,2×` (`2,7504` vs `0,1238` dtk) merujuk median *single-fit* satu estimator terpilih di *Dev-only benchmark* (di luar total pencarian *Nested-CV*).

## G. Performance (Pemisahan Tegas Development CV vs Test Set Historis)

### 1. Bukti Utama: *5-Fold Stratified CV* pada *Development Set* (`n = 3.539`) & *Dev-Only Timing* (`n_fit=2.831, n_pred=708`)
| Model | Mean CV AP ± SD | ROC-AUC | F1 | Recall | Precision | Specificity | Brier (OOF ECE / Slope) | Median Fit Dev-Only (dtk) |
|---|---:|---:|---:|---:|---:|---:|---|---:|
| `DummyClassifier (prior)` | `0,3213 ± 0,0007` | `0,5000` | `0,0000` | `0,0000` | `0,0000` | `1,0000` | `0,2181` (—) | `0,0393` |
| `LogisticRegression (C=0,3)` **[Terpilih]** | `0,8219 ± 0,0218` | `0,8792` | `0,7137` | `0,6402` | `0,8072` | `0,9272` | `0,1198` (ECE `0,0165`, Slope `0,9817`) | `0,1238` |
| `LogisticRegression (C=1,0)` | `0,8220 ± 0,0233` | `0,8782` | `0,7092` | `0,6420` | `0,7930` | `0,9201` | `0,1205` (—) | `0,1423` |
| `DecisionTree (Nested-CV)` | `0,7492 ± 0,0232` | `0,8334` | `0,6819` | `0,6262` | `0,7496` | `0,9005` | `0,1414` (ECE `0,0483`, Slope `0,3551`) | `0,0840` |
| `RandomForest (Nested-CV)` | `0,8145 ± 0,0107` | `0,8726` | `0,6997` | `0,6139` | `0,8141` | `0,9334` | `0,1237` (ECE `0,0251`, Slope `1,0973`) | `1,3562` (`11,0×`) |
| `GradientBoosting (Nested-CV)` | `0,8226 ± 0,0229` | `0,8793` | `0,7184` | `0,6455` | `0,8116` | `0,9288` | `0,1194` (ECE `0,0121`, Slope `1,0682`) | `2,7504` (`22,2×`) |
| `MLPClassifier ((32,) ReLU, ES)` | `0,7939 ± 0,0127` | `0,8632` | `0,6706` | `0,5787` | `0,7988` | `0,9301` | `0,1303` (ECE `0,0168`, Slope `1,0948`) | `0,6655` (`5,4×`) |

- **Keseragaman Protokol *5×3 Nested-CV* (`Dev n = 3.539`, anggaran kandidat tidak sama):** `LogReg (5×3 Nested-CV)` = `0,8216 ± 0,0219` (`C=0,3` terpilih di `4/5` fold), `GB` = `0,8226 ± 0,0229`, `RF` = `0,8145 ± 0,0107`, `MLP (no-ES)` = `0,7898 ± 0,0195` (`Train AP=0,9955`, `Brier=0,1437`, `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING` dengan `120` inner + `5` outer = `125` peringatan di `max_iter=300`, tidak diklaim optimal), `DT` = `0,7492 ± 0,0232`. Selisih *CV AP* antara `GB` dan `LogReg` (`+0,0008 ± 0,0133`, `GB` unggul `2/5` fold vs `LogReg` `3/5` fold) tidak diuji signifikansi inferensialnya, dan kualitas kalibrasi OOF kedua model berimbang (`GB` unggul tipis di `Brier` & `ECE-10`; `LogReg` lebih dekat ideal di `slope` & `intercept`).

### 2. Perbandingan Deskriptif pada Partisi Uji Historis (`n = 885`, `@0,50`)
> **Peringatan Metodologis:** Partisi ini pernah dievaluasi pada P11 dan P12, sehingga **bukan** *blind test* independen baru ataupun *external validation*.

`LogisticRegression (C=0,3)`: `AP = 0,8328`, `ROC-AUC = 0,8938`, `Precision = 0,8257`, `Recall = 0,6338`, `Specificity = 0,9368`, `F1 = 0,7171`, `Brier = 0,1161` (`TP=180, FP=38, TN=563, FN=104`). Pembanding: `MLP` (`AP 0,8237`, `Precision 0,8500`, `Specificity 0,9501`), `GradientBoosting` (`AP 0,8212`), `RandomForest` (`AP 0,7926`), `DecisionTree` (`AP 0,7630`), `Dummy` (`AP 0,3209`).

## H. Error Analysis
- **Dominasi *False Positive* pada `Enrolled`:** Antara `65,79%` (`25/38`, `LogReg C=0,3`) hingga `83,33%` (`35/42`, `GB`) *False Positive* di partisi uji historis berasal dari mahasiswa `Enrolled` (*FPR* `15,72%` vs `2,94%` pada `Graduate`).
- **Keterbatasan Representasi Fitur (4 Kasus Anonim):** Kasus `#801` (mahasiswa tercatat `Dropout` pada akhir periode pengamatan meskipun melulusi `8/8` mata kuliah Semester 1 dengan nilai `12,83`) lolos sebagai *False Negative* berdasarkan fitur Semester 1 di seluruh 5 keluarga algoritma (`P = 0,0000–0,0694`); baik waktu terjadinya *dropout* maupun penyebabnya tidak dapat ditentukan dari data yang tersedia. Sebaliknya, `#535` (*Enrolled*, ambil `6`, lulus `0`, nilai `0,00`) merupakan *False Positive* menurut definisi target operasional di bawah *right-censoring* (`P = 0,9168–0,9660`; hasil akhir studi belum teramati), dan `#117` (ambil `5`, lulus `0`, nilai `0,00` di Semester 1, namun tercatat `Graduate`) menunjukkan perkembangan akademik setelah Semester 1 tidak terekam di fitur. Sementara `#38` (`6/7` lulus, *Dropout*) memperlihatkan ketidakpastian di sekitar ambang `0,50` (`0,2589–0,7994`).
- **Risiko Interpretasi:** Koefisien `LogReg` (`Curricular units 1st sem (approved)` β = `-2,3337`, `(enrolled)` β = `+0,8832`, `Scholarship holder` β = `-0,5770`) bersifat asosiatif pada skala terstandarisasi/biner dan tidak menyiratkan sebab-akibat.

## I. Subgroup Evaluation (`Test Historis n = 885`, Ambang `0,50`, 95% Wilson CI)
Sumber: `tables/tabel06_audit_subkelompok_wilson_95ci.csv`

| Subkelompok | `n_total` (`pos` / `neg`) | Recall `[Wilson 95% CI]` | FPR `[Wilson 95% CI]` | Status Bukti |
|---|---:|---|---|---|
| `Gender: Perempuan` | `570` (`139` / `431`) | `0,5540 [0,4710; 0,6340]` | `0,0510 [0,0339; 0,0761]` | `SCREENING_OK` |
| `Gender: Laki-laki` | `315` (`145` / `170`) | `0,7103 [0,6318; 0,7780]` | `0,0941 [0,0588; 0,1474]` | `SCREENING_OK` |
| `Scholarship holder: 0 (Tidak)` | `680` (`265` / `415`) | `0,6566 [0,5976; 0,7112]` | `0,0843 [0,0613; 0,1150]` | `SCREENING_OK` |
| `Scholarship holder: 1 (Ya)` | `205` (`19` / `186`) | `0,3158 [0,1536; 0,5399]` | `0,0161 [0,0055; 0,0463]` | `INSUFFICIENT_EVIDENCE` |
| `Displaced: 0 (Tidak)` | `401` (`149` / `252`) | `0,6913 [0,6131; 0,7599]` | `0,0714 [0,0457; 0,1101]` | `SCREENING_OK` |
| `Displaced: 1 (Ya)` | `484` (`135` / `349`) | `0,5704 [0,4861; 0,6508]` | `0,0573 [0,0374; 0,0869]` | `SCREENING_OK` |
| `Usia <= 20 tahun` | `490` (`107` / `383`) | `0,5047 [0,4114; 0,5976]` | `0,0418 [0,0259; 0,0668]` | `SCREENING_OK` |
| `Usia 21–25 tahun` | `180` (`58` / `122`) | `0,6552 [0,5267; 0,7644]` | `0,0492 [0,0227; 0,1032]` | `SCREENING_OK` |
| `Usia > 25 tahun` | `215` (`119` / `96`) | `0,7395 [0,6540; 0,8100]` | `0,1667 [0,1053; 0,2537]` | `SCREENING_OK` |
| `Internasional: 1 (Ya)` | `24` (`9` / `15`) | `0,4444 [0,1888; 0,7333]` | `0,0000 [0,0000; 0,2039]` | `INSUFFICIENT_EVIDENCE` |

*Catatan Fairness:* Perbedaan Recall dan FPR antarkelompok (seperti usia `<= 20` vs `> 25`, atau gender) mencerminkan interaksi antara perbedaan prevalensi dasar *Dropout* historis dan satu ambang potong tetap `0,50`; ini adalah sinyal risiko deskriptif yang memerlukan audit lanjutan, bukan bukti diskriminasi kausal maupun jaminan keadilan agregat.

## J. Ethical Considerations
- **Stigmatisasi & Kesalahan Prediksi:** Melabeli mahasiswa berprestasi awal rendah (`#117`) sebagai "berisiko tinggi" dapat menimbulkan kecemasan atau perlakuan merugikan bila diakses tanpa prosedur konseling yang empatik; sebaliknya *False Negative* (`#801`) menunjukkan model tidak boleh dijadikan satu-satunya pintu akses bantuan.
- **Privasi & Pengawasan Manusia:** Dataset publik teranonimkan (`0` PII), tetapi integrasi sistem kampus nyata wajib mematuhi tata kelola akses terbatas dan selalu menuntut persetujuan/tinjauan manusia (*human-in-the-loop*).

## K. Monitoring and Maintenance (Rencana Konseptual — Belum Dijalankan)
> *Status saat ini: Model **belum di-deploy** di lingkungan produksi kampus dan belum ada pemantauan langsung yang berjalan.*

Jika prototipe diuji pada kohort mahasiswa baru di masa depan, diperlukan:
1. Pemeriksaan integritas skema & distribusi 28 fitur Semester Pertama di setiap akhir semester (*data drift*).
2. Pemantauan *label shift* rasio `Dropout`, `Enrolled`, dan `Graduate` seiring waktu.
3. Audit berkala kalibrasi (`Brier Score`, `ECE-10`) dan metrik subkelompok beserta Wilson 95% CI.
4. Validasi eksternal prospektif antarkohort sebelum penetapan ambang berbasis kapasitas konseling.
5. **Kriteria Penghentian (*Rollback*):** Hentikan penggunaan sementara bila `CV/cohort AP` turun di bawah batas manfaat operasional, terjadi deviasi kalibrasi tajam (`ECE > 0,05`), atau disparitas kesalahan antarkelompok memburuk tanpa mekanisme mitigasi.

## L. Limitations
1. Penggunaan berulang partisi uji historis (`n = 885`) sejak P11–P12 serta ketiadaan validasi eksternal lintas institusi/angkatan baru.
2. Penyensoran kanan kelas `Enrolled` (`17,95%`) yang mendominasi *False Positive* (`65,79%–83,33%`).
3. Eksklusi konservatif `Debtor` dan `Tuition fees up to date` karena ketiadaan cap waktu di sumber data.
4. Pada `Pipeline` `MLPClassifier (ES)` utama, pemisahan `10%` validasi internal berlangsung setelah statistik `ColumnTransformer` dipelajari pada *outer training fold* dan penghentian pada `24–35` iterasi hanya berstatus `EARLY_STOPPING_TRIGGERED` (bukan konvergensi matematis); varian `MLP Harmonized no-ES` yang memisahkan validasi internal dari prapemrosesan justru berstatus `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING` di `max_iter=300` (`125` peringatan) dan *overfit*.
5. Spesifisitas waktu pelatihan terhadap perangkat uji (`AMD Ryzen 7 7435HS`), kekhususan konteks sistem pendidikan tinggi Portugal, dan ketiadaan *temporal holdout* (dataset hanya memuat `10` kombinasi unik indikator makroekonomi tanpa penanda kohort).
