# Audit Data Leakage, Historical Held-Out Evaluation, dan Mekanisme MLP

Dokumen ini merangkum pemeriksaan kebocoran data (*data leakage*), perlakuan terhadap partisi uji historis (*historical held-out evaluation*), perbedaan anggaran pencarian hyperparameter, serta mekanisme *early stopping* pada `MLPClassifier`.

## 1. Ringkasan Status Audit

| Dimensi Audit | Status | Temuan dan Bukti |
|---|---|---|
| Duplikasi baris identik | `PASS` | 0 baris duplikat identik pada 4.424 observasi (`reports/tables/data_quality_report.csv`, `tests/test_data.py`). |
| Tumpang tindih indeks *Dev* vs *Historical Held-Out* | `PASS` | `set(dev_idx) & set(test_idx) == set()`, total `3.539 + 885 = 4.424` (`src/student_dropout_ml/data.py::create_locked_split`, `tests/test_splits.py`). |
| Kebocoran target dan fitur temporal | `PASS` | `Target`, 6 fitur Semester Kedua, serta `Debtor` dan `Tuition fees up to date` dikeluarkan dari `FEATURES_28` (`src/student_dropout_ml/config.py`, `tests/test_data.py`). |
| Kebocoran prapemrosesan (model utama) | `PASS` (dengan catatan MLP ES) | `SimpleImputer`, `StandardScaler`, dan `OneHotEncoder(handle_unknown="ignore")` dibungkus penuh dalam `sklearn.pipeline.Pipeline` (`src/student_dropout_ml/preprocessing.py::build_preprocessor`, `tests/test_pipeline.py`). |
| Independensi partisi uji historis (`n = 885`) | `COMPROMISED (HISTORICAL HELD-OUT)` | Partisi `n = 885` pernah diakses pada Pertemuan 11–12. Tidak disebut *untouched* maupun *blind test*. |

## 2. Pemisahan Validasi Internal vs Validasi Eksternal & Historical Held-Out

1. **Validasi internal (*Development Set*, `n = 3.539`):** Seluruh perbandingan model, *5-Fold Stratified CV*, *Harmonized 5×3 Nested-CV*, kalibrasi OOF, dan *benchmark* waktu tunggal dijalankan murni pada `Development Set` (`n = 3.539`). Estimasi *Nested-CV* tetap merupakan estimasi validasi internal dari satu institusi (Polytechnic Institute of Portalegre).
2. **Evaluasi *Historical Held-Out* (`n = 885`):** Karena partisi `n = 885` pernah dievaluasi pada P11–P12 (termasuk riwayat awal munculnya kandidat `C = 0,3`), partisi ini diklasifikasikan secara konsisten sebagai **historical held-out evaluation**. Hasil pada `n = 885` tidak dipakai untuk *tuning* ulang maupun seleksi model pada tahap UAS/P16, dan hanya digunakan sebagai evaluasi deskriptif historis, studi kasus kesalahan, serta audit subkelompok Wilson 95% CI.
3. **Validasi eksternal:** Belum dilakukan karena ketiadaan kohort mahasiswa baru atau dataset institusi perguruan tinggi lain (termasuk perguruan tinggi Indonesia).

## 3. Catatan Ketidaksetaraan Anggaran Pencarian (*Search Budget*)

Pada protokol *Harmonized 5×3 Nested-CV* (`src/student_dropout_ml/models.py::get_harmonized_nested_cv_models`), seluruh lima keluarga model menggunakan skema *outer 5-fold* dan *inner 3-fold* yang sama, namun jumlah konfigurasi kandidat tidak identik:
- `LogisticRegression`: `6` kandidat (`6 × 3 × 5 = 90` *inner fit*)
- `DecisionTree`: `24` kandidat (`360` *inner fit*)
- `RandomForest`: `18` kandidat (`270` *inner fit*)
- `GradientBoosting`: `24` kandidat (`360` *inner fit*)
- `MLP (no-ES)`: `8` kandidat (`120` *inner fit*)

Oleh karena itu, proyek ini **tidak mengklaim *equal search budget***. Model dengan ruang pencarian lebih besar (seperti `GradientBoosting` dengan 24 kandidat) berpotensi memperoleh peluang eksplorasi lebih luas dibanding `LogisticRegression` (6 kandidat) atau `MLP` (8 kandidat).

## 4. Mekanisme `MLPClassifier (early_stopping=True)` dalam `Pipeline`

- *Outer validation fold* dan partisi *historical held-out* (`n = 885`) **tidak pernah** masuk ke proses prapemrosesan (`SimpleImputer`, `StandardScaler`, `OneHotEncoder`).
- Namun, pada `MLPClassifier(early_stopping=True, validation_fraction=0.10)`, pemisahan 10% validasi internal berlangsung **di dalam estimator** setelah `ColumnTransformer` di-fit pada seluruh *outer training fold*.
- Konsekuensinya: statistik penskalaan dan imputasi pada *outer training fold* turut memuat 10% subset validasi internal MLP, sehingga prapemrosesan internal MLP **tidak diklaim sepenuhnya bebas dari kontaminasi subset validasi internal**. Validasi internal tersebut adalah mekanisme penghentian khusus estimator dan bukan pengganti evaluasi *outer CV*. Pembanding `MLP (no-ES)` pada *Harmonized 5×3 Nested-CV* tetap dipertahankan untuk transparansi perbandingan.
