# Audit Data Leakage dan Riwayat Penggunaan Test Set

Dokumen ini merangkum pemeriksaan kebocoran data (*data leakage*) lintas lima dimensi (duplikasi, tumpang tindih partisi, kebocoran target/fitur temporal, kebocoran prapemrosesan, dan riwayat penggunaan partisi uji historis).

## 1. Ringkasan Status Audit

| Dimensi Audit | Status | Temuan dan Bukti |
|---|---|---|
| Duplikasi baris identik | `PASS` | 0 baris duplikat identik pada 4.424 observasi (`reports/tables/data_quality_report.csv`, `tests/test_data.py`). |
| Tumpang tindih indeks *Dev* vs *Test* | `PASS` | `set(dev_idx) & set(test_idx) == set()`, total `3.539 + 885 = 4.424` (`tests/test_splits.py`). |
| Kebocoran target dan fitur temporal | `PASS` | `Target`, 6 fitur Semester Kedua, serta `Debtor` dan `Tuition fees up to date` dikecualikan dari `FEATURES_28` (`src/student_dropout_ml/config.py`, `tests/test_data.py`). |
| Kebocoran prapemrosesan (model utama) | `PASS` (dengan catatan MLP ES) | `SimpleImputer`, `StandardScaler`, dan `OneHotEncoder` dibungkus penuh dalam `sklearn.pipeline.Pipeline` di dalam setiap lipatan CV (`src/student_dropout_ml/preprocessing.py`, `tests/test_pipeline.py`). |
| Independensi *Test Set* (`n = 885`) | `COMPROMISED (HISTORICAL REUSE)` | Partisi `n = 885` pernah dievaluasi pada Pertemuan 11 dan 12. Tidak diklaim sebagai *blind test* independen baru. |

## 2. Mekanisme Pencegahan Kebocoran Prapemrosesan

Seluruh transformasi yang mempelajari parameter dari data ditempatkan di dalam `ColumnTransformer` di dalam `Pipeline`:

1. **Fitur numerik (13 kolom):** `SimpleImputer(strategy="median")` lalu `StandardScaler()`. Nilai median, rata-rata, dan simpangan baku hanya dihitung pada lipatan latih (*training fold*).
2. **Fitur biner (6 kolom):** `SimpleImputer(strategy="most_frequent")`.
3. **Fitur kategorikal nominal (9 kolom):** `SimpleImputer(strategy="most_frequent")` lalu `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`. Kategori yang hanya muncul pada data validasi/uji diabaikan dengan aman tanpa kebocoran kamus kategori.

Pengujian otomatis pada `tests/test_pipeline.py` memverifikasi bahwa statistik `StandardScaler` di dalam `Pipeline` hanya mencerminkan himpunan latih dan tidak terpengaruh oleh perubahan ekstrem pada himpunan validasi.

### Catatan Khusus pada `MLPClassifier (early_stopping=True)`

Pada varian `MLPClassifier((32,) ReLU, early_stopping=True)` di protokol 5-Fold CV utama, *outer validation fold* tetap terisolasi penuh dari prapemrosesan. Namun, karena `early_stopping=True` bawaan `scikit-learn` memecah 10% data validasi internal di dalam langkah estimator setelah `ColumnTransformer` dijalankan pada seluruh *outer training fold*, statistik penskalaan pada *outer training fold* tersebut turut menyertakan 10% sub-himpunan validasi internal. Untuk menguji dampak mekanisme ini, protokol `Harmonized 5x3 Nested-CV` menjalankan varian `MLP (no-ES)` yang memisahkan validasi dalam dari prapemrosesan secara ketat; hasilnya tercatat secara terbuka di `reports/tables/harmonized_nested_cv_summary.csv`.

## 3. Audit Forensik Riwayat Penggunaan Test Set (`n = 885`)

Pembagian 80/20 berstrata (`random_state=42`, stratifikasi pada kolom `Target` 3 kelas) memisahkan:
- `Development Set`: 3.539 observasi (1.137 `Dropout`, 32,13%).
- `Historical Held-Out Partition`: 885 observasi (284 `Dropout`, 32,09%).

**Fakta historis yang diungkapkan secara transparan:**
1. Pada pengerjaan awal Pertemuan 11 dan 12, partisi `n = 885` telah dievaluasi untuk memeriksa performa awal model dan turut menjadi bagian dari riwayat munculnya kandidat `LogisticRegression(C=0.3)`.
2. Oleh karena itu, pada tahap UAS dan Pertemuan 16 ini, partisi `n = 885` **diklasifikasikan sebagai partisi uji historis (*compromised for independent blind testing*)** dan tidak pernah disebut sebagai *blind test* independen baru maupun validasi eksternal.
3. **Tindakan mitigasi pada tahap UAS/P16:**
   - Seluruh pemilihan model utama didasarkan pada bukti *Development Set* (`n = 3.539`) melalui 5-Fold Stratified CV, *Harmonized 5×3 Nested-CV* (`C = 0.3` terpilih ulang pada 4 dari 5 lipatan luar tanpa menyentuh `n = 885`), kalibrasi OOF, dan *benchmark* waktu khusus *Development Set* (`n_fit = 2.831, n_pred = 708`, nol akses ke `X_test`).
   - Evaluasi pada `n = 885` dilaporkan sebagai pembanding deskriptif historis, analisis kesalahan per kasus, dan audit subkelompok dengan selang kepercayaan Wilson 95%.
   - Pengujian generalisasi sejati memerlukan data kohort baru dari semester atau institusi mendatang yang belum pernah diakses sebelumnya.
