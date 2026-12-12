# Audit Kesetaraan Perbandingan Model & Konvergensi MLP (`MODEL_COMPARABILITY_AUDIT.md`)

**Tanggal Audit:** 2026-12-12  
**Partisi Evaluasi:** *Development Set* (`n = 3.539`; `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)`).

---

## 1. Perbandingan Dua Protokol Evaluasi

| Aspek | Protokol Utama 10-Model (`cv_10_models_summary.csv`) | Keseragaman Protokol `5×3 Nested-CV` (`harmonized_cv_summary.csv`) |
|---|---|---|
| **Outer & Inner CV** | `outer 5-fold` sama; *inner 3-fold* hanya pada DT/RF/GB | Disamakan: `outer 5-fold` + `inner 3-fold` untuk semua 5 keluarga pembelajar |
| **Metrik & Preprocessing** | `average_precision`; `ColumnTransformer` dalam `Pipeline` | Disamakan: `average_precision`; `ColumnTransformer` dalam `Pipeline` |
| **Anggaran Pencarian Kandidat** | Tetap (`Dummy`/`LogReg`/`MLP ES` = 1; `DT` = 24; `RF` = 18; `GB` = 24) | **Tidak identik:** `LogReg` = `6`, `DT` = `24`, `RF` = `18`, `GB` = `24`, `MLP no-ES` = `8` |
| **Jumlah *Fit* per *Outer Fold*** | `1` hingga `73` | `19` (`LogReg`), `73` (`DT`), `55` (`RF`), `73` (`GB`), `25` (`MLP no-ES`) |

**Penegasan Keterbatasan:** Istilah keseragaman protokol *5×3 Nested Cross-Validation* berarti **skema outer/inner CV, Pipeline prapemrosesan, seed, dan metrik scoring disamakan**, dan **bukan** berarti seluruh model menerima anggaran optimasi *hyperparameter*, jumlah kandidat, maupun biaya komputasi yang identik.

---

## 2. Provenance Konfigurasi `LogisticRegression (C = 0,3)` & Hasil `5×3 Nested-CV`

- **Provenance Historis:** Konfigurasi `C = 0,3` berasal dari eksplorasi regulasi P12 yang melibatkan partisi uji historis (`n = 885`), sehingga tidak diklaim sejak awal independen dari partisi uji.
- **Bukti Internal *Development Set*:** Pada protokol `5×3 Nested-CV` yang terisolasi murni di *Development Set*, `LogisticRegression` memilih `C = 0,3` pada **4 dari 5 *outer fold*** (`C = 1,0` pada `1` *fold*) dengan `Mean CV AP = 0,8216 ± 0,0219`, praktis setara dengan `GradientBoosting (Nested-CV)` (`0,8226 ± 0,0229`, selisih `+0,0008 ± 0,0133` pada protokol utama, `GB` menang `2/5` fold vs `LogReg` `3/5` fold, tanpa uji inferensial formal).

---

## 3. Audit Terstruktur `ConvergenceWarning` & Status Penghentian MLP (`mlp_convergence_audit.csv`)

Pencatatan tanpa penindasan warning dijalankan oleh `reproducibility/scripts/audit_mlp_warnings.py` di *Development Set* (`n_jobs = 1`, nol akses `X_test`). Logika status penghentian memisahkan berhentinya pelatihan akibat mekanisme *early stopping* (`EARLY_STOPPING_TRIGGERED`) dari kondisi mencapai batas iterasi dengan peringatan konvergensi (`MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING`):

| Model | Lipatan 1–5 *Val AP* (Mean) | `ConvergenceWarning` (Inner / Outer / Total) | Status Penghentian (`termination_status`) | `n_iter` (`max_iter`) | `Train AP` Mean | `Brier` Mean | Keterbatasan |
|---|---:|---|---|---|---|---:|---|
| `MLPClassifier ((32,) ReLU, ES)` | `0,7939` (`diff vs ref = 0,0`) | **`0` / `0` / `0`** (`5` fit) | `EARLY_STOPPING_TRIGGERED` (`5/5`; bukan bukti konvergensi matematis) | `24, 35, 30, 29, 30` (`500`) | `0,8348` | `0,1303` | Penskalaan lipatan latih luar dipelajari sebelum split validasi internal `10%` |
| `MLPClassifier (5×3 Nested-CV, no-ES)` | `0,7898` (`diff vs ref = 0,0`) | **`120` inner + `5` outer = `125`** (`125` fit) | `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING` (`5/5` outer) | `300, 300, 300, 300, 300` (`300`) | `0,9955` | `0,1437` | `100%` kandidat & refit memicu `ConvergenceWarning`, *overfitting* berat; **tidak diklaim optimal** |

Temuan negatif ini dipertahankan utuh di tabel, grafik, *notebook*, *Model Card*, dan naskah sesuai prinsip integritas ilmiah.
