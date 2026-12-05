# Laporan Audit Metodologi, Kode, dan Hasil Eksperimen — Pertemuan 13 (`AUDIT_P13.md`)

**Mata Kuliah:** Pembelajaran Mesin (*Machine Learning*) — Pertemuan 13  
**Judul Tugas:** MLP versus Baseline dan Diagnosis *Overfitting*  
**Mahasiswa:** Fadli Hifziansyah (`NIM: 241730042` | Kelas `5 INF B`)  
**Dosen Pengampu:** Bapak Ahmad Tabrani  
**Berkas Utama yang Diaudit:** `Pertemuan 13/241730042_Fadli_Hifziansyah_P13_TugasML.ipynb`  
**Tanggal Eksekusi & Audit:** `2026-12-03`

---

## 1. Temuan Audit Modul Resmi & Inventarisasi Workspace

### 1.1 Audit Modul Resmi P13 (`04_TUGAS_P13_MLP_versus_Baseline_dan_Diagnosis_Overfitting.ipynb`)
Seluruh `23` sel pada modul resmi Pertemuan 13 (Seksi `1` s.d. `17`) telah diperiksa dan dipetakan penuh ke dalam struktur **Bagian A–G (butir 1–51)** pada notebook hasil akhir tanpa menimpa berkas modul asli:
- Variabel starter wajib tersedia dan terisi sesuai fungsi: `identitas` (`dict`), `SEED = 42`, `task_type = "classification"`, `mlp_estimator`, `mlp` (`Pipeline`), `perbandingan_model` (`DataFrame` log eksperimen), serta `analisis_kesalahan` (`DataFrame` $\ge 3$ kasus nyata; diisi `4` kasus pada *External Validation Set*).
- Kesimpulan Bagian G.2 berjumlah tepat **`320` kata** (diverifikasi otomatis oleh `assert 250 <= jumlah_kata_kesimpulan <= 400`).

### 1.2 Inventarisasi Berkas Proyek Lintas Pertemuan (P11 $\rightarrow$ P12 $\rightarrow$ P13)
| Berkas yang Dicari / Diperiksa | Status di Workspace | Versi Terpilih sebagai Acuan | Catatan Verifikasi |
| :--- | :--- | :--- | :--- |
| `Pertemuan 13/04_TUGAS_P13_MLP_versus_Baseline_dan_Diagnosis_Overfitting.ipynb` | **Ditemukan** (`11.841` byte) | Modul resmi P13 | Utuh, tidak diubah/ditimpa. |
| `241730042_Fadli_Hifziansyah_P11_TugasML_FINAL.ipynb` | Nama berbeda; versi terbaru adalah **`Pertemuan 11/241730042_Fadli_Hifziansyah_P11_TugasML_REVISI.ipynb`** (`909.938` byte) | `..._P11_TugasML_REVISI.ipynb` | Memuat revisi audit `Enrolled`, `28` fitur konservatif, matriks biaya eksplisit `1:4`, dan split `60/20/20` (`SEED=42`). |
| `241730042_Fadli_Hifziansyah_P12_TugasML_FINAL.ipynb` | Nama diganti pengguna menjadi **`Pertemuan 12/241730042_Fadli_Hifziansyah_P12_TugasML.ipynb`** (`1.067.551` byte) + `PERBANDINGAN_MODEL_P12.md` | `..._P12_TugasML.ipynb` | Memuat hasil final `GridSearchCV` (`best_params_ = {'clf__C': 0.3, 'clf__class_weight': None}`, `l1_ratio = 0.0`). |
| `dataset-asli.csv` | **Ditemukan** (`533.230` byte) di root, P11, P12, dan disalin identik ke `Pertemuan 13/dataset-asli.csv` | `Pertemuan 13/dataset-asli.csv` | SHA-256 raw: `3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae`; SHA-256 LF: `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`. |

---

## 2. Konsistensi Dataset, Target, 28 Fitur Konservatif, dan Pembagian Data

- **Dataset:** *Predict Students' Dropout and Academic Success* (UCI ID `#697`; DOI Dataset: `10.24432/C5MC89`; Realinho et al., 2022, DOI: `10.3390/data7110146`; Lisensi `CC BY 4.0`). Terdiri atas **`4.424` baris $\times$ `37` kolom asli** (`36` prediktor + `Target`), `0` *missing values*, dan `0` baris duplikat.
- **Target Biner:** Kelas positif `1 = Dropout` (`1.421`; `32,12%`) vs. kelas negatif `0 = Enrolled + Graduate` (`3.003`; `67,88%`), didefinisikan secara akurat sebagai **status yang tidak dilabeli `Dropout` pada *endpoint* pengamatan** (dengan pengakuan sensor kanan / *right-censoring* pada `794` mahasiswa `Enrolled`).
- **28 Fitur Konservatif Akhir Semester Pertama:** `13` fitur numerik (`SimpleImputer(median)` + `StandardScaler()`), `6` fitur biner `{0,1}` (`SimpleImputer(most_frequent)`), dan `9` fitur kategorikal nominal (`SimpleImputer(most_frequent)` + `OneHotEncoder(handle_unknown='ignore', sparse_output=False)` berformat **array *dense***). Enam fitur Semester Kedua dan dua fitur pembayaran (`Debtor`, `Tuition fees up to date`) tetap dikeluarkan. Pada `X_train` ($n = 2.654$), `ColumnTransformer` menghasilkan tepat **`213` kolom array *dense***.
- **Pembagian Data & Perlindungan *Test Set*:** Reproduksi deterministik `60/20/20` (`SEED = 42`): `Training Set = 2.654` (`Dropout = 853` [`32,14%`]), `External Validation Set = 885` (`Dropout = 284` [`32,09%`]), dan `Test Set = 885`. Kolom `Target` hanya dipakai di awal untuk pemetaan kelas dan stratifikasi; setelah partisi terbentuk, **fitur dan label `Test Set` sama sekali tidak dibuka atau dievaluasi pada Pertemuan 13** (terverifikasi `assert "X_test" not in globals()`). Dicatat pula secara jujur bahwa partisi *Test Set* yang sama pernah dievaluasi satu kali pada tahap akhir P11 dan P12.

---

## 3. Spesifikasi Arsitektur MLP dan Perhitungan Parameter Aktual

- **Model & Pipeline:** `Pipeline([("preprocessor", preprocessor_p11), ("mlp", MLPClassifier(...))])` dengan objek `Pipeline` segar (*fresh instance*) untuk setiap *seed*.
- **Konfigurasi Awal:** `hidden_layer_sizes=(32,)`, `activation="relu"`, `solver="adam"`, `alpha=0.0001`, `batch_size=200`, `learning_rate_init=0.001`, `max_iter=500`, `shuffle=True`, `early_stopping=True`, `validation_fraction=0.10` (`266` baris internal holdout; `2.388` baris pelatihan aktif $\rightarrow$ `12` *mini-batch* per *epoch*), `n_iter_no_change=15`, `tol=1e-4`, `out_activation_='logistic'`.
- **Jumlah Parameter Terlatih Aktual:**
  - `coefs_[0]`: `213 × 32 = 6.816` bobot; `intercepts_[0]`: `32` bias
  - `coefs_[1]`: `32 × 1 = 32` bobot; `intercepts_[1]`: `1` bias
  - **Total = `6.881` parameter** (`32,15×` lipat `LogisticRegression` yang hanya memiliki `213 + 1 = 214` parameter).

---

## 4. Hasil Eksperimen Tiga *Random Seed* (`MLP_SEEDS = [42, 123, 2026]`)

*Catatan konvensi: Simpangan baku antar-seed dihitung menggunakan standar deviasi sampel `np.std(..., ddof=1)` atas 3 run dengan partisi data tetap (bukan simpangan baku cross-validation).*

| Seed | Epoch Stop (`n_iter_`) | Epoch Puncak Internal | Train Loss Akhir / Ep Puncak | Internal Val Acc (Best / Akhir) | Train AP | External Val AP | Gap AP (`Train - Val`) | ExtVal ROC-AUC | ExtVal F1 (`@0.50`) | ExtVal Acc (`@0.50`) | Fit Time (detik) | Convergence Warning |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | :---: |
| **`42`** | `36` | `20` | `0,3178` / `0,3592` | `0,8421` / `0,8346` | `0,8476` | `0,8252` | `+0,0224` | `0,8736` | `0,7301` | `0,8429` | `0,3858` | Tidak (`0`) |
| **`123`** | `69` | `53` | `0,2745` / `0,2969` | `0,8571` / `0,8459` | `0,8914` | `0,8410` | `+0,0504` | `0,8854` | `0,7407` | `0,8418` | `0,7625` | Tidak (`0`) |
| **`2026`** | `42` | `26` | `0,3113` / `0,3441` | `0,8308` / `0,8045` | `0,8589` | `0,8238` | `+0,0351` | `0,8744` | `0,7319` | `0,8452` | `0,4488` | Tidak (`0`) |
| **Mean ± SD (`ddof=1`)** | **`49,0 ± 17,6`** | **`33,0 ± 17,6`** | **`0,3012 ± 0,0233`** *(akhir)* | **`0,8434 ± 0,0132`** *(best)* | **`0,8660 ± 0,0227`** | **`0,8300 ± 0,0095`** | **`+0,0360 ± 0,0140`** | **`0,8778 ± 0,0066`** | **`0,7342 ± 0,0057`** | **`0,8433 ± 0,0017`** | **`0,5323 ± 0,2018`** | **0 Warning** |

---

## 5. Perbandingan terhadap Baseline Klasik Pertemuan 12 & Diagnosis *Overfitting*

| Model (Evaluasi pada Split `60/20/20` Identik) | Parameter | Train AP | External Val AP | Gap AP | ExtVal ROC-AUC | Precision (`@0.50`) | Recall (`@0.50`) | Specificity (`@0.50`) | F1 (`@0.50`) | Brier | Waktu Fit (detik) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **1. `DummyClassifier(strategy='prior')`** | `1` | `0,3214` | `0,3209` | `+0,0005` | `0,5000` | `0,0000` | `0,0000` | `1,0000` | `0,0000` | `0,2179` | `0,0268` |
| **2. `LogisticRegression P12 (C=0.3, None)`** | **`214`** | `0,8422` | **`0,8396`** | **`+0,0026`** | **`0,8847`** | **`0,8148`** | **`0,6972`** | **`0,9251`** | **`0,7514`** | **`0,1140`** | **`0,0753`** |
| **3. `MLPClassifier (32, ReLU)` — Mean ± SD** | `6.881` | `0,8660 ± 0,0227` | `0,8300 ± 0,0095` | `+0,0360 ± 0,0140` | `0,8778 ± 0,0066` | `0,8063 ± 0,0223` | `0,6749 ± 0,0255` | `0,9229 ± 0,0142` | `0,7342 ± 0,0057` | `0,1173 ± 0,0022` | `0,5323 ± 0,2018` *(Total 3 seed: `1,5970`)* |

- **Diagnosis *Overfitting*:** *Overfitting* ekstrem berhasil ditahan oleh `early_stopping=True` (yang mengembalikan `_best_coefs` dari *epoch* puncak `20`, `53`, dan `26`), namun tetap terdapat **indikasi *overfitting* tingkat sedang (*moderate evidence*)** dibandingkan `LogisticRegression`: (1) `loss_curve_` terus turun monotonik saat `validation_scores_` mendatar/turun pada ke-15 *epoch* toleransi, (2) rata-rata *gap* `Train − External Val AP` MLP (`+0,0360`, puncak `+0,0504` di `seed=123`) **`~13,8×` lebih lebar** daripada `LogisticRegression` (`+0,0026`), dan (3) probabilitas individu di *External Validation Set* berayun tajam antar-*seed* hingga `SD = 0,2368` (`OBS_3056`).
- **Waktu Komputasi & Perangkat:** Diukur pada `AMD Ryzen 7 7435HS` (`8` core fisik / `16` logical cores, RAM `11,69 GiB`, Windows 11, Python `3.14.5`, Scikit-learn `1.9.1`). Satu fit MLP rata-rata memerlukan `0,5323` detik (`~7,07×` `LogisticRegression` `0,0753` detik), dan protokol wajib 3 *seed* memerlukan `1,5970` detik (`~21,22×`); eksekusi bersih seluruh notebook selesai dalam `7,0940` detik.
- **Keputusan untuk Artikel UAS:** **Opsi C — `MLP hanya layak sebagai eksperimen pembanding`**, sedangkan `LogisticRegression(C=0.3, class_weight=None)` dipertahankan sebagai **model utama** artikel ilmiah UAS.

---

## 6. Keterbatasan yang Dicatat Secara Transparan

1. Hanya satu arsitektur awal MLP (`hidden_layer_sizes=(32,)`, `alpha=1e-4`, `lr=1e-3`) yang dievaluasi sesuai ruang lingkup diagnostik P13 (belum menguji variasi `alpha` besar atau arsitektur lain).
2. Di dalam `Pipeline([("preprocessor", ...), ("mlp", ...)])`, `ColumnTransformer` di-*fit* pada seluruh `2.654` baris `X_train` sebelum `MLPClassifier` memisahkan `10%` (`266` baris) *internal validation split*, dan metrik henti internal bawaan `MLPClassifier` adalah `Accuracy` (`score()`), bukan `Average Precision`. Evaluasi eksternal tetap bersih 100% karena menggunakan `External Validation Set` ($n = 885$).
3. Subkelas `Enrolled` mengalami *right-censoring*, dan horison fitur dibatasi ketat hingga akhir Semester Pertama.
4. Partisi `Test Set` ($n = 885$) dijaga tidak dibuka sama sekali pada P13, namun secara historis pernah dievaluasi satu kali pada tahap akhir P11 dan P12.

---

## 7. Status Pemenuhan Seluruh Luaran Wajib

| No | Komponen Luaran Wajib (Instruksi Dosen, Modul P13, & Master Prompt) | Status | Lokasi Bukti |
| ---: | :--- | :---: | :--- |
| 1 | Notebook `.ipynb` lengkap, *reproducible*, `execution_count = 1..13`, `0` error | **Selesai & Terverifikasi** | `Pertemuan 13/241730042_Fadli_Hifziansyah_P13_TugasML.ipynb` |
| 2 | `Pipeline` prapemrosesan (`StandardScaler` + `OneHotEncoder`) + `MLPClassifier` | **Selesai & Terverifikasi** | Bagian C.7 & D.2 (Sel Kode 4 & 5) |
| 3 | Kurva `loss_curve_` & `validation_scores_` (*Internal Val Accuracy*) 3 *seed* | **Selesai & Terverifikasi** | Bagian E.2 & `luaran_p13/grafik/01_kurva_loss_dan_validasi_internal_mlp_3seed.png` |
| 4 | Tabel hasil 3 *random seed* (`42, 123, 2026`) + Ringkasan `Mean ± SD (ddof=1)` | **Selesai & Terverifikasi** | Bagian E.1 & `luaran_p13/tabel/05_*.csv`, `06_*.csv` |
| 5 | Tabel & kurva perbandingan adil MLP vs `LogisticRegression` P12 (`C=0.3`) | **Selesai & Terverifikasi** | Bagian E.4 & `luaran_p13/grafik/02_*.png`, `luaran_p13/tabel/07_*.csv` |
| 6 | Catatan waktu komputasi aktual (`perf_counter`) & analisis interpretabilitas | **Selesai & Terverifikasi** | Bagian E.4–E.5 & `luaran_p13/grafik/03_*.png`, `luaran_p13/tabel/08_*.csv`, `09_*.csv` |
| 7 | Diagnosis konvergensi, *early stopping*, dan *overfitting* | **Selesai & Terverifikasi** | Bagian E.3 |
| 8 | Analisis kesalahan nyata pada *External Validation Set* (`4` kasus $\ge 3$ wajib) | **Selesai & Terverifikasi** | Bagian E.6 & `luaran_p13/tabel/10_*.csv`, `11_*.csv` |
| 9 | Keputusan kelayakan MLP untuk artikel UAS (`Opsi C`) + 5 Latihan Analitis | **Selesai & Terverifikasi** | Bagian F.1–F.3 & Bagian G.1 (`luaran_p13/tabel/12_*.csv`) |
| 10 | Kesimpulan `320` kata (`250–400` kata), referensi valid, & AI disclosure | **Selesai & Terverifikasi** | Bagian G.2–G.5 |
