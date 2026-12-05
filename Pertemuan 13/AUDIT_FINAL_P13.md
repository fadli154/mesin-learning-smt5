# Laporan Audit Final Tugas Pertemuan 13 (P13)

**Notebook yang Diaudit:** [`241730042_Fadli_Hifziansyah_P13_TugasML.ipynb`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/241730042_Fadli_Hifziansyah_P13_TugasML.ipynb)  
**Acuan Resmi:** [`04_TUGAS_P13_MLP_versus_Baseline_dan_Diagnosis_Overfitting.ipynb`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/04_TUGAS_P13_MLP_versus_Baseline_dan_Diagnosis_Overfitting.ipynb) (tidak dimodifikasi)  
**Dataset:** [`dataset-asli.csv`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/dataset-asli.csv) (`4.424` baris x `37` kolom, UCI `#697`, SHA-256 LF terverifikasi)  
**Tanggal Validasi Ulang:** 2026-12-05 (eksekusi *fresh kernel* `Python 3.14.5`, `scikit-learn 1.9.1`, `nbclient`, `execution_count` `[1..14]`, `ERR_COUNT: 0`, durasi bersih `17,8874` detik; simulasi direktori Google Colab tanpa berkas `.ipynb` lokal juga lulus `[1..14]`, `0` error)

---

## 1. Ringkasan Penyempurnaan Terbaru dan *Micro-Audit* P13

| Butir Audit | Masalah / Catatan | Perbaikan yang Diterapkan | Status |
| :--- | :--- | :--- | :---: |
| **A. Kualifikasi Pengukuran Waktu Komputasi** | Hasil waktu pengujian tunggal dapat disalahartikan bahwa MLP selalu lebih lambat di semua perangkat/lingkungan. | Ditambahkan keterangan eksplisit di Subbagian E.3, E.4, F.1, F.2, G.1, dan G.2 bahwa angka waktu berasal dari pengukuran tunggal memakai `time.perf_counter()` pada perangkat dan lingkungan tertentu (urutan kecepatan dapat berubah pada lingkungan berbeda) sehingga pengulangan beberapa kali dan penggunaan **median** dibutuhkan untuk perbandingan waktu lintas lingkungan yang lebih kuat. | **PASS** |
| **B. Penyempurnaan Kalimat Keputusan Utama (F.2 & G.2)** | Poin 1 pada F.2 tertulis *"Kinerja tidak meningkat"* padahal satu *seed* MLP sesekali sedikit melebihi LogReg. | Diubah menjadi **"Tidak ditemukan peningkatan kinerja yang konsisten dibandingkan Logistic Regression"**, konsisten dengan fakta bahwa `seed = 123` (utama) dan `seed = 42` (uji ketat) sedikit di atas LogReg pada `AP`, sementara rata-ratanya tidak memberi keunggulan konsisten. | **PASS** |
| **1. Pembagian Internal Tetap pada Uji Ketat (E.3)** | Pembagian `2.388` / `266` sebelumnya ikut berubah tiap `s_mlp`. | Dipisahkan `SPLIT_SEED = 42` dari `MLP_SEEDS = [42, 123, 2026]` sehingga `LogisticRegression(C=0.3)` dan ketiga MLP memakai matriks terpraproses `2.388` baris yang sama persis (`sidik latih = 2c3aaf872ed8c8e7`, `sidik val internal = 4eb4c58878ed6040`). | **PASS** |
| **2. Penamaan & Makna `Outer-Training AP (n=2.654)`** | Disebut `Train AP` tanpa menegaskan keikutsertaan `266` data validasi internal. | Diberi nama **`Outer-Training AP (n=2.654)`**, dijelaskan mencakup `266` baris validasi internal yang memilih *epoch* terbaik, dan tidak dijadikan satu-satunya bukti *overfitting*. | **PASS** |
| **3. Presisi Penuh Perhitungan Statistik** | Pembulatan `round(..., 4)` sebelumnya dilakukan sebelum menghitung rata-rata/SD uji ketat. | Metrik uji ketat disimpan dalam presisi penuh (`float_format="%.10f"` di CSV [`06b_perbandingan_ketat_identik_2388.csv`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/luaran_p13_final/tabel/06b_perbandingan_ketat_identik_2388.csv)), dan pembulatan 4 desimal hanya dipakai saat tampilan. | **PASS** |
| **4. Pernyataan Penggunaan AI (G.4)** | Hanya mencantumkan *Antigravity*. | Mencantumkan peran nyata **Antigravity** dan **ChatGPT** secara transparan sesuai kontribusi masing-masing. | **PASS** |
| **5. Pemolesan Label & Legenda Grafik** | Gambar 1 memakai `loss akhir`; legenda Gambar 2 Panel A menimpa titik `LogReg`. | Label Gambar 1 menjadi **`loss pada epoch penghentian`**; legenda Gambar 2 Panel A diringkas (`Outer-Training AP (n=2.654*)`) dengan penjelasan subjudul sehingga bebas tumpang-tindih. | **PASS** |
| **C. Kompatibilitas Eksekusi Google Colab (Sel 14)** | `assert nb_path_cek.is_file()` gagal di Google Colab karena berkas `.ipynb` tersimpan di Google Drive, bukan di `/content/`. | Menambahkan helper `muat_objek_notebook()` 3 tingkat: (1) cek berkas `.ipynb` lokal, (2) fallback ke `google.colab._message.blocking_request("get_ipynb")` bila berjalan di Colab, dan (3) lewati pemeriksaan teks Markdown secara bersih bila tetap tidak tersedia sambil tetap menjalankan seluruh pemeriksaan model, metrik, dan perlindungan *Test Set*. | **PASS** |
| **Audit Sebelumnya (Tetap Terjaga)** | Assertion float kaku, duplikat kesimpulan, Brier Score, skala koefisien LogReg. | Validasi runtime tanpa nilai float terkunci, kesimpulan `### G.2` dibaca langsung dari JSON `.ipynb` (`393` kata), makna Brier Score tepat, dan Panel C Gambar 3 menyertakan batasan skala. | **PASS** |

---

## 2. Ringkasan Hasil Eksperimen Terverifikasi (*Fresh Kernel Run*)

### 2.1 Perbandingan Utama (`External Validation Set`, `n = 885`, ambang `t = 0,50`)

Sumber tabel: [`07_perbandingan_mlp_vs_logreg_p12_final.csv`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/luaran_p13_final/tabel/07_perbandingan_mlp_vs_logreg_p12_final.csv).

| Model | Konfigurasi & Parameter | Outer-Training AP (`n=2.654`) | ExtVal AP (`n=885`) | ROC-AUC | F1 (`@0,50`) | Brier | Pipeline Fit (dtk, uji ini) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `DummyClassifier` | `strategy='prior'` (`1` param) | `0,3214` | `0,3209` | `0,5000` | `0,0000` | `0,2179` | `0,0589` |
| `LogisticRegression` P12 | `C=0,3`, `lbfgs`, `64` iter (`214` param) | `0,8422` | **`0,8396`** | **`0,8847`** | **`0,7514`** | **`0,1140`** | `0,2093` |
| `MLPClassifier` (`seed=42`) | `(32,)` ReLU, stop ep `36` / best `20` (`6.881` param) | `0,8476` | `0,8252` | `0,8736` | `0,7301` | `0,1191` | `0,7916` |
| `MLPClassifier` (`seed=123`) | `(32,)` ReLU, stop ep `69` / best `53` (`6.881` param) | `0,8914` | `0,8410` | `0,8854` | `0,7407` | `0,1148` | `1,2108` |
| `MLPClassifier` (`seed=2026`) | `(32,)` ReLU, stop ep `42` / best `26` (`6.881` param) | `0,8589` | `0,8238` | `0,8744` | `0,7319` | `0,1178` | `0,7342` |
| **`MLPClassifier` (Mean ± SD)** | Rata-rata & SD sampel (`ddof=1`, `3` *seed*) | `0,8660 ± 0,0227` | `0,8300 ± 0,0095` | `0,8778 ± 0,0066` | `0,7342 ± 0,0057` | `0,1173 ± 0,0022` | `0,9122 ± 0,2602` |

### 2.2 Perbandingan Ketat dengan Satu Pembagian Internal Tetap (`SPLIT_SEED = 42`, `n = 2.388`)

Sumber tabel (presisi penuh `%.10f`, tampilan 4 desimal): [`06b_perbandingan_ketat_identik_2388.csv`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/luaran_p13_final/tabel/06b_perbandingan_ketat_identik_2388.csv).

| Model | Seed Model | Epoch / Iterasi | ExtVal AP | ExtVal ROC-AUC | ExtVal F1 (`@0,50`) | ExtVal Brier | Train AP (`2.388`, pembaru bobot) | Akurasi Val Internal (`266`) | Waktu Fit (dtk, uji ini) |
| :--- | :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| `LogisticRegression` (`C=0,3`) | `-` (`lbfgs`) | `65` iterasi | `0,8370` | `0,8848` | `0,7486` | `0,1143` | `0,8363` | `0,8797` | `0,0842` |
| `MLPClassifier` (`32, ReLU`) | `42` | `49` (best ep `33`) | `0,8374` | `0,8831` | `0,7500` | `0,1136` | `0,8838` | `0,8835` | `1,0007` |
| `MLPClassifier` (`32, ReLU`) | `123` | `34` (best ep `18`) | `0,8275` | `0,8777` | `0,7308` | `0,1172` | `0,8489` | `0,8910` | `0,6908` |
| `MLPClassifier` (`32, ReLU`) | `2026` | `57` (best ep `41`) | `0,8324` | `0,8870` | `0,7467` | `0,1146` | `0,8900` | `0,8910` | `1,3057` |

* **Ringkasan Presisi Penuh Uji Ketat:** `LogReg ExtVal AP = 0,8370` (`0,8370383833`), sedangkan `MLP ExtVal AP` rata-rata 3 *seed* = **`0,8324 ± 0,0049`** (`2` dari `3` *seed* di bawah `LogisticRegression`, `seed = 42` sedikit di atasnya `+0,0004`). Tidak ditemukan peningkatan kinerja yang konsisten dibandingkan `LogisticRegression`.

### 2.3 Rincian Komponen Waktu Komputasi (`AMD Ryzen 7 7435HS`, `16 logical cores`, Pengukuran Tunggal Uji Ini)

Sumber tabel: [`08_audit_waktu_komputasi_p13_final.csv`](file:///c:/fadli/smt5/mesin-learning/Pertemuan%2013/luaran_p13_final/tabel/08_audit_waktu_komputasi_p13_final.csv).

* `ColumnTransformer`: `fit_transform X_train = 0,0434` dtk; `transform X_val = 0,0136` dtk (`total 0,0570` dtk).
* `DummyClassifier`: `Pipeline.fit = 0,0589` dtk, evaluasi Train+Val `0,1383` dtk.
* `LogisticRegression` P12: fit murni `0,0803` dtk, `Pipeline.fit = 0,2093` dtk (`64` iterasi), evaluasi `0,0883` dtk.
* `MLPClassifier` (`3` *seed*): fit murni `0,5923`, `0,9702`, `0,6139` dtk (rata-rata `0,7255` dtk), `Pipeline.fit = 0,7916`, `1,2108`, `0,7342` dtk (rata-rata `0,9122` dtk; total `2,7366` dtk), evaluasi rata-rata `0,0941` dtk.

---

## 3. Batasan yang Tetap Diakui Secara Eksplisit

1. Pada `Pipeline` standar, `ColumnTransformer` mempelajari statistik dari seluruh `2.654` baris `X_train` sebelum `MLPClassifier` menyisihkan `10%` (`266` baris) untuk validasi internal (`early_stopping`), serta metrik henti internal memakai `Accuracy` (bukan `Average Precision`). Nilai `Outer-Training AP` MLP (`0,8660 ± 0,0227`) mencakup ke-`266` baris validasi internal tersebut.
2. Perbedaan skor antara `MLP` pada `Pipeline` standar (`0,8300 ± 0,0095`) dan perbandingan ketat (`0,8324 ± 0,0049`) tidak semata-mata mencerminkan efek urutan *preprocessing*, karena komposisi `266` baris validasi internal dan cara pembaruan bobot (`fit()` vs `partial_fit()`) juga berbeda; hasil uji ketat pun bergantung pada satu pembagian (`SPLIT_SEED = 42`).
3. Hanya satu arsitektur awal `(32,)` dengan `alpha = 0,0001` dan `learning_rate_init = 0,001` yang diuji pada P13.
4. **Pengukuran waktu komputasi berlaku khusus untuk perangkat dan lingkungan pengujian ini** (pengukuran tunggal per *run* dengan `time.perf_counter()`). Pada perangkat atau lingkungan lain (perbedaan CPU, konfigurasi BLAS/threading, dan beban sistem), urutan waktu antareksperimen dapat berubah sehingga pengulangan beberapa kali serta penggunaan nilai **median** dibutuhkan untuk kesimpulan biaya waktu lintas lingkungan yang lebih kuat.
5. `External Validation Set` (`885` baris) sudah dipakai sejak Pertemuan 11 dan 12; *Test Set* (`885` baris) pernah dievaluasi satu kali di akhir P11 dan P12, dan pada P13 kolom `Target` hanya dipakai di tahap awal untuk stratifikasi sebelum *Test Set* dibiarkan terpisah tanpa diekstrak atau dievaluasi.
6. Sebanyak `794` mahasiswa (`17,95%`) berstatus `Enrolled` (masih aktif sehingga hasil akhir studinya belum tercatat / *right-censoring*), dan fitur dibatasi hanya sampai akhir Semester Pertama.

---

## 4. Matriks Status Kepatuhan Akhir

| Kategori Audit | Kriteria | Status |
| :--- | :--- | :---: |
| Kesesuaian Panduan Dosen P13 | Memuat identitas, `SEED = 42`, `task_type = "classification"`, `mlp_estimator`, `mlp`, `perbandingan_model`, `analisis_kesalahan` (`4` kasus terindeks nyata), kesimpulan `393` kata (`250-400`), referensi, pernyataan AI lengkap (*Antigravity* & *ChatGPT*), dan checklist. | **PASS** |
| Eksekusi *Fresh Kernel* & Presisi Statistik | Seluruh `14` sel kode berjalan urut (`[1..14]`), `ERR_COUNT = 0`, tidak ada assertion float terkunci, kesimpulan divalidasi langsung dari JSON `.ipynb`, perbandingan ketat memakai `SPLIT_SEED = 42` tetap & presisi penuh. | **PASS** |
| Metodologi, *Leakage Guard*, & Kejujuran Klaim | `Pipeline` bersih untuk validasi eksternal, matriks identik terverifikasi SHA-256 pada uji ketat `2.388` baris, makna `Outer-Training AP` dan konteks waktu spesifik-lingkungan dijelaskan jujur, keputusan bernuansa (*tidak ditemukan peningkatan kinerja yang konsisten*), perlindungan *Test Set* terverifikasi. | **PASS** |
| Kualitas Visualisasi & Keterbacaan Prose | `3` gambar `300 DPI` bersih: Gambar 1 berlabel `loss pada epoch penghentian`, Gambar 2 Panel A bebas tumpang-tindih legenda, Gambar 3 Panel C mencantumkan batasan skala koefisien. | **PASS** |
