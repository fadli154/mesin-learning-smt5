# Laporan Audit Final Tugas Pertemuan 13 (P13)

**Notebook yang Diaudit:** [`241730042_Fadli_Hifziansyah_P13_TugasML.ipynb`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/241730042_Fadli_Hifziansyah_P13_TugasML.ipynb)  
**Acuan Resmi:** [`04_TUGAS_P13_MLP_versus_Baseline_dan_Diagnosis_Overfitting.ipynb`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/04_TUGAS_P13_MLP_versus_Baseline_dan_Diagnosis_Overfitting.ipynb) (tidak dimodifikasi)  
**Dataset:** [`dataset-asli.csv`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/dataset-asli.csv) (`4.424` baris x `37` kolom, UCI `#697`, SHA-256 LF terverifikasi)  
**Tanggal Validasi Ulang:** 2026-12-05 (eksekusi *fresh kernel* `Python 3.14.5`, `scikit-learn 1.9.1`, `nbclient`, `execution_count` `[1..14]`, `ERR_COUNT: 0`, durasi bersih `18,1985` detik)

---

## 1. Ringkasan Perbaikan *Micro-Audit* P13 dan Revisi Sebelumnya

| Butir Audit | Masalah Sebelumnya | Perbaikan yang Diterapkan | Status |
| :--- | :--- | :--- | :--- |
| **1. Pembagian Internal Tetap pada Perbandingan Ketat (Subbagian E.3)** | `train_test_split()` memakai `random_state=s_mlp` sehingga sampel `2.388` / `266` ikut berubah tiap *seed*. | Dipisahkan `SPLIT_SEED = 42` dari `MLP_SEEDS = [42, 123, 2026]`. `ColumnTransformer` (`prep_ketat`) dipelajari satu kali dari `2.388` baris latih (`209` kolom), lalu matriks yang persis sama (`sidik latih = 2c3aaf872ed8c8e7`, `sidik val internal = 4eb4c58878ed6040`) dipakai oleh `LogisticRegression(C=0.3)` maupun ketiga *run* `MLPClassifier(partial_fit + early stopping manual)` dengan pemulihan checkpoint bobot terbaik. | **PASS** |
| **2. Penamaan & Makna `Outer-Training AP (n=2.654)`** | Disebut `Train AP` sehingga berisiko dianggap AP murni pada `2.388` sampel pembaru bobot MLP. | Diberi nama **`Outer-Training AP (n=2.654)`**, dijelaskan eksplisit bahwa nilainya mencakup `266` baris validasi internal yang memilih *epoch* terbaik, tidak dipakai sebagai satu-satunya bukti *overfitting*, dan dipasangkan dengan diagnosis kurva *training loss* + *internal validation accuracy*. | **PASS** |
| **3. Presisi Penuh Perhitungan Statistik** | Nilai AP dibulatkan `round(..., 4)` sebelum menghitung rata-rata dan simpangan baku pada uji ketat. | Seluruh metrik disimpan dalam tipe `float` presisi penuh untuk menghitung `mean` dan `std(ddof=1)`, disimpan dengan format `%.10f` di [`06b_perbandingan_ketat_identik_2388.csv`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/luaran_p13_final/tabel/06b_perbandingan_ketat_identik_2388.csv), dan hanya dibulatkan `4` desimal saat ditampilkan di tabel/grafik. | **PASS** |
| **4. Pernyataan Penggunaan AI (Bagian G.4)** | Hanya mencantumkan *Antigravity*. | Diperbarui agar mencantumkan **Antigravity** dan **ChatGPT** secara jujur sesuai peran nyata masing-masing dalam penyusunan kode/eksekusi vs. tinjauan metodologi dan kejelasan penulisan. | **PASS** |
| **5. Pemolesan Label & Legenda Grafik** | Gambar 1 memakai istilah `loss akhir`; legenda Panel A Gambar 2 menutupi titik `LogReg P12 (C=0.3)`. | Label Gambar 1 diubah menjadi **`loss pada epoch penghentian`**. Pada Gambar 2 Panel A, legenda dipersingkat (`Outer-Training AP (n=2.654*)`) dengan penjelasan di subjudul (`*MLP: termasuk 266 val internal`) sehingga bersih dan tidak menimpa titik data. | **PASS** |
| **Audit Sebelumnya (Tetap Terjaga)** | Assertion float kaku, duplikat kesimpulan `teks_kesimpulan_g2`, rekonstruksi RNG, Brier Score, istilah teknis padat, skala koefisien LogReg. | Seluruhnya tetap bersih: validasi runtime tanpa angka float terkunci, pemeriksaan `### G.2 Kesimpulan` langsung dari JSON `.ipynb` (`373` kata), Brier Score dijelaskan tepat, dan Panel C Gambar 3 mencantumkan batasan skala numerik vs. biner/*one-hot*. | **PASS** |

---

## 2. Ringkasan Hasil Eksperimen Terverifikasi (*Fresh Kernel Run*)

### 2.1 Perbandingan Utama (`External Validation Set`, `n = 885`, ambang `t = 0,50`)

Sumber tabel: [`07_perbandingan_mlp_vs_logreg_p12_final.csv`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/luaran_p13_final/tabel/07_perbandingan_mlp_vs_logreg_p12_final.csv).

| Model | Konfigurasi & Parameter | Outer-Training AP (`n=2.654`) | ExtVal AP (`n=885`) | ROC-AUC | F1 (`@0,50`) | Brier | Pipeline Fit (dtk) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `DummyClassifier` | `strategy='prior'` (`1` param) | `0,3214` | `0,3209` | `0,5000` | `0,0000` | `0,2179` | `0,0465` |
| `LogisticRegression` P12 | `C=0,3`, `lbfgs`, `64` iter (`214` param) | `0,8422` | **`0,8396`** | **`0,8847`** | **`0,7514`** | **`0,1140`** | **`0,1628`** |
| `MLPClassifier` (`seed=42`) | `(32,)` ReLU, stop ep `36` / best `20` (`6.881` param) | `0,8476` | `0,8252` | `0,8736` | `0,7301` | `0,1191` | `0,4711` |
| `MLPClassifier` (`seed=123`) | `(32,)` ReLU, stop ep `69` / best `53` (`6.881` param) | `0,8914` | `0,8410` | `0,8854` | `0,7407` | `0,1148` | `1,4009` |
| `MLPClassifier` (`seed=2026`) | `(32,)` ReLU, stop ep `42` / best `26` (`6.881` param) | `0,8589` | `0,8238` | `0,8744` | `0,7319` | `0,1178` | `0,5452` |
| **`MLPClassifier` (Mean ± SD)** | Rata-rata & SD sampel (`ddof=1`, `3` *seed*) | `0,8660 ± 0,0227` | `0,8300 ± 0,0095` | `0,8778 ± 0,0066` | `0,7342 ± 0,0057` | `0,1173 ± 0,0022` | `0,8057 ± 0,5168` |

### 2.2 Perbandingan Ketat dengan Satu Pembagian Internal Tetap (`SPLIT_SEED = 42`, `n = 2.388`)

Sumber tabel (presisi penuh `%.10f`, tampilan 4 desimal): [`06b_perbandingan_ketat_identik_2388.csv`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/luaran_p13_final/tabel/06b_perbandingan_ketat_identik_2388.csv).

| Model | Seed Model | Epoch / Iterasi | ExtVal AP | ExtVal ROC-AUC | ExtVal F1 (`@0,50`) | ExtVal Brier | Train AP (`2.388`, pembaru bobot) | Akurasi Val Internal (`266`) | Waktu Fit (dtk) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `LogisticRegression` (`C=0,3`) | `-` (`lbfgs`) | `65` iterasi | `0,8370` | `0,8848` | `0,7486` | `0,1143` | `0,8363` | `0,8797` | `0,1033` |
| `MLPClassifier` (`32, ReLU`) | `42` | `49` (best ep `33`) | `0,8374` | `0,8831` | `0,7500` | `0,1136` | `0,8838` | `0,8835` | `1,3000` |
| `MLPClassifier` (`32, ReLU`) | `123` | `34` (best ep `18`) | `0,8275` | `0,8777` | `0,7308` | `0,1172` | `0,8489` | `0,8910` | `0,9811` |
| `MLPClassifier` (`32, ReLU`) | `2026` | `57` (best ep `41`) | `0,8324` | `0,8870` | `0,7467` | `0,1146` | `0,8900` | `0,8910` | `1,3379` |

* **Ringkasan Presisi Penuh Uji Ketat:** `LogReg ExtVal AP = 0,8370` (`0,8370383833`), sedangkan `MLP ExtVal AP` rata-rata 3 *seed* = **`0,8324 ± 0,0049`** (`2` dari `3` *seed* di bawah `LogisticRegression`, `seed = 42` sedikit di atasnya `+0,0004`). Dengan selisih rata-rata (`0,0046`) yang sebanding dengan simpangan baku antar-*seed* (`0,0049`), MLP tidak memberi keunggulan yang konsisten atas `LogisticRegression`.

### 2.3 Rincian Komponen Waktu Komputasi (`AMD Ryzen 7 7435HS`, `16 logical cores`)

Sumber tabel: [`08_audit_waktu_komputasi_p13_final.csv`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/luaran_p13_final/tabel/08_audit_waktu_komputasi_p13_final.csv).

* `ColumnTransformer`: `fit_transform X_train = 0,0643` dtk; `transform X_val = 0,0272` dtk (`total 0,0915` dtk).
* `DummyClassifier`: `Pipeline.fit = 0,0465` dtk, evaluasi Train+Val `0,0807` dtk.
* `LogisticRegression` P12: fit murni `0,1197` dtk, `Pipeline.fit = 0,1628` dtk (`64` iterasi), evaluasi `0,0764` dtk.
* `MLPClassifier` (`3` *seed*): rata-rata fit murni `0,9282` dtk (`0,6096`, `1,1814`, `0,9935`), rata-rata `Pipeline.fit = 0,8057` dtk (`0,4711`, `1,4009`, `0,5452`; total `2,4172` dtk), evaluasi rata-rata `0,0619` dtk.

---

## 3. Batasan yang Tetap Diakui Secara Eksplisit

1. Pada `Pipeline` standar, `ColumnTransformer` mempelajari statistik dari seluruh `2.654` baris `X_train` sebelum `MLPClassifier` menyisihkan `10%` (`266` baris) untuk validasi internal (`early_stopping`), serta metrik henti internal memakai `Accuracy` (bukan `Average Precision`). Nilai `Outer-Training AP` MLP (`0,8660 ± 0,0227`) mencakup ke-`266` baris validasi internal tersebut.
2. Perbedaan skor antara `MLP` pada `Pipeline` standar (`0,8300 ± 0,0095`) dan perbandingan ketat (`0,8324 ± 0,0049`) tidak semata-mata mencerminkan efek urutan *preprocessing*, karena komposisi `266` baris validasi internal dan cara pembaruan bobot (`fit()` vs `partial_fit()`) juga berbeda; hasil uji ketat pun bergantung pada satu pembagian (`SPLIT_SEED = 42`).
3. Hanya satu arsitektur awal `(32,)` dengan `alpha = 0,0001` dan `learning_rate_init = 0,001` yang diuji pada P13.
4. `External Validation Set` (`885` baris) sudah dipakai sejak Pertemuan 11 dan 12; *Test Set* (`885` baris) pernah dievaluasi satu kali di akhir P11 dan P12, dan pada P13 kolom `Target` hanya dipakai di tahap awal untuk stratifikasi sebelum *Test Set* dibiarkan terpisah tanpa diekstrak atau dievaluasi.
5. Sebanyak `794` mahasiswa (`17,95%`) berstatus `Enrolled` (masih aktif sehingga hasil akhir studinya belum tercatat / *right-censoring*), dan fitur dibatasi hanya sampai akhir Semester Pertama.

---

## 4. Matriks Status Kepatuhan Akhir

| Kategori Audit | Kriteria | Status |
| :--- | :--- | :---: |
| Kesesuaian Panduan Dosen P13 | Memuat identitas, `SEED = 42`, `task_type = "classification"`, `mlp_estimator`, `mlp`, `perbandingan_model`, `analisis_kesalahan` (`4` kasus terindeks nyata), kesimpulan `373` kata (`250-400`), referensi, pernyataan AI lengkap (*Antigravity* & *ChatGPT*), dan checklist. | **PASS** |
| Eksekusi *Fresh Kernel* & Presisi Statistik | Seluruh `14` sel kode berjalan urut (`[1..14]`), `ERR_COUNT = 0`, tidak ada assertion float terkunci, kesimpulan divalidasi langsung dari JSON `.ipynb`, perbandingan ketat memakai `SPLIT_SEED = 42` tetap & presisi penuh. | **PASS** |
| Metodologi, *Leakage Guard*, & Kejujuran Klaim | `Pipeline` bersih untuk validasi eksternal, matriks identik terverifikasi SHA-256 pada uji ketat `2.388` baris, makna `Outer-Training AP` dijelaskan jujur, kesimpulan bernuansa (rata-rata MLP tidak mengungguli LogReg meski `seed 123` / ketat `seed 42` sedikit lebih tinggi), perlindungan *Test Set* terverifikasi. | **PASS** |
| Kualitas Visualisasi & Keterbacaan Prose | `3` gambar `300 DPI` bersih: Gambar 1 berlabel `loss pada epoch penghentian`, Gambar 2 Panel A bebas tumpang-tindih legenda, Gambar 3 Panel C mencantumkan batasan skala koefisien. | **PASS** |
