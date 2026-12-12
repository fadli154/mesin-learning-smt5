# Audit Kesetaraan Perbandingan Model (`MODEL_COMPARABILITY_AUDIT.md`)

**Tanggal Audit:** 2026-12-12  
**Partisi Evaluasi:** *Development Set* (`n = 3.539`; `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`).

---

## 1. Perbandingan Dua Protokol Evaluasi

Penelitian ini memisahkan dengan tegas dua protokol eksperimen agar ketidaksamaan penyetelan pada protokol historis tidak disembunyikan:

### A. Protokol Utama 10-Model (`experiments/final/cv_10_models_summary.csv`)
| Model | Ruang Pencarian / Konfigurasi | Skema *Tuning* | Jumlah Fit Pelatihan (per *Outer Fold*) | *Preprocessing* | *Early Stopping* |
|---|---|---|---|---|---|
| `DummyClassifier (prior)` | `1` konfigurasi (`strategy='prior'`) | Tanpa *tuning* | `1` | `ColumnTransformer` | Tidak |
| `LogisticRegression (C=1,0)` | `1` konfigurasi bawaan | Tanpa *tuning* | `1` | `ColumnTransformer` | Tidak |
| `LogisticRegression (C=0,3)` | `1` konfigurasi historis P12 | Tetap (berasal dari P12) | `1` | `ColumnTransformer` | Tidak |
| `DecisionTree (default)` | `1` konfigurasi tanpa batas kedalaman | Tanpa *tuning* | `1` | `ColumnTransformer` | Tidak |
| `DecisionTree (Nested-CV)` | `24` kombinasi (`max_depth` × `min_samples_leaf`) | *Inner 3-Fold GridSearchCV* | `24 × 3 + 1 = 73` | Di dalam *inner fold* | Tidak |
| `RandomForest (default, n=200)` | `1` konfigurasi | Tanpa *tuning* | `1` | `ColumnTransformer` | Tidak |
| `RandomForest (Nested-CV)` | `18` kombinasi (`max_depth` × `leaf` × `max_features`) | *Inner 3-Fold GridSearchCV* | `18 × 3 + 1 = 55` | Di dalam *inner fold* | Tidak |
| `GradientBoosting (default)` | `1` konfigurasi (`n=100, lr=0,1, d=3`) | Tanpa *tuning* | `1` | `ColumnTransformer` | Tidak |
| `GradientBoosting (Nested-CV)` | `24` kombinasi (`n_est` × `lr` × `depth` × `leaf`) | *Inner 3-Fold GridSearchCV* | `24 × 3 + 1 = 73` | Di dalam *inner fold* | Tidak |
| `MLPClassifier ((32,) ReLU, ES)` | `1` konfigurasi historis P13 (`alpha=1e-4`) | Tetap + internal *val* `10%` | `1` | Dipelajari pada seluruh *outer train fold* sebelum split 10% | Ya (`10%`) |

**Catatan Ketidaksetaraan Protokol Utama:** Pada protokol 10-model, tiga model berbasis pohon menerima penyetelan *Nested Cross-Validation* penuh (55–73 *fit* per *outer fold*), sedangkan `LogisticRegression (C=0,3)` memakai nilai tetap P12 dan `MLPClassifier` memakai arsitektur tetap P13 dengan `early_stopping=True`. Meskipun semua model dievaluasi di atas 5 lipatan luar, fitur, dan metrik (`AP`) yang identik, anggaran pencarian *hyperparameter* antar-keluarga tidak seragam.

---

### B. Protokol Ekstensi Harmonized 5×3 Nested-CV (`experiments/harmonized_nested_cv/harmonized_cv_summary.csv`)
Untuk menguji apakah kesenjangan prosedur *tuning* mengubah peringkat model, seluruh lima keluarga algoritma disetarakan menggunakan `outer 5-fold StratifiedKFold` + `inner 3-fold StratifiedKFold(scoring="average_precision")`, dengan *preprocessing* di dalam *inner pipeline* dan `early_stopping=False` pada `MLP` (menghapus kebocoran *preprocessing* validasi internal):

| Model Harmonized 5×3 Nested-CV | Ruang Pencarian *Hyperparameter* (Kandidat) | Fit / *Fold* | Parameter Terpilih per *Outer Fold* (1–5) | Mean Train AP | Mean CV AP ± SD | Mean CV ROC-AUC | Mean CV Brier |
|---|---|---:|---|---:|---:|---:|---:|
| `DummyClassifier (prior)` | `1` (referensi) | `1` | — | `0,3213` | `0,3213 ± 0,0007` | `0,5000` | `0,2181` |
| `LogisticRegression (Harmonized)` | `C in {0,03, 0,1, 0,3, 1,0, 3,0, 10,0}` (`6`) | `19` | `0,3` (4×), `1,0` (1×) | `0,8487` | `0,8216 ± 0,0219` | `0,8790` | `0,1200` |
| `DecisionTree (Harmonized)` | `24` kombinasi (`depth` × `leaf`) | `73` | `depth in {8, None}`, `leaf in {20, 40}` | `0,8295` | `0,7492 ± 0,0232` | `0,8334` | `0,1414` |
| `RandomForest (Harmonized)` | `18` kombinasi (`depth` × `leaf` × `max_features`) | `55` | `max_features=0,3`, `depth in {12, None}`, `leaf in {2, 5}` | `0,9549` | `0,8145 ± 0,0107` | `0,8726` | `0,1237` |
| `GradientBoosting (Harmonized)` | `24` kombinasi (`n_est` × `lr` × `depth` × `leaf`) | `73` | `n=200, lr=0,1, d=2, leaf=5` (5×) | `0,8782` | `0,8226 ± 0,0229` | `0,8793` | `0,1194` |
| `MLPClassifier (Harmonized, no-ES)` | `hidden in {(32,), (64,)}`, `alpha in {1e-4..0,1}` (`8`) | `25` | `alpha=0,1` (5×), `hidden in {(32,), (64,)}` | `0,9955` | `0,7898 ± 0,0195` | `0,8510` | `0,1437` |

---

## 2. Temuan Kritis Harmonisasi & Kejelasan Interpretasi
1. **Validitas Pemilihan `C = 0,3` pada Regresi Logistik:** Di dalam `Nested-CV` yang terisolasi murni pada *Development Set*, `LogisticRegression` memilih `C = 0,3` pada **4 dari 5 *outer fold*** dan menghasilkan `Mean CV AP = 0,8216 ± 0,0219`, praktis identik dengan konfigurasi tetap `C = 0,3` (`0,8219 ± 0,0218`).
2. **Perilaku `MLPClassifier` Tanpa *Early Stopping* (`no-ES`):** Menghapus `early_stopping=True` menghilangkan ketergantungan validasi internal pada statistik *preprocessing* lipatan luar, namun memicu `ConvergenceWarning` pada `max_iter = 300` serta *overfitting* berat (`Mean Train AP = 0,9955` berbanding `Mean CV AP = 0,7898 ± 0,0195`; `Brier Score = 0,1437`, lebih buruk dibanding varian `ES` `0,1303`). Hal ini menunjukkan bahwa *early stopping* pada arsitektur `MLP` dangkal berfungsi sebagai regularisator yang diperlukan, dan hasil `harmonized_nested_cv/` dilaporkan terpisah dari protokol 10-model utama tanpa mencampur angka keduanya.
3. **Kesetaraan Peringkat Lintas Protokol:** Baik pada protokol 10-model maupun *Harmonized Nested-CV*, peringkat lima keluarga algoritma tetap konsisten: `GradientBoosting` dan `LogisticRegression` berada di posisi teratas dengan selisih sangat tipis (`~0,001` AP), diikuti `RandomForest`, `MLPClassifier`, dan `DecisionTree`.
