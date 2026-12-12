# Audit Provenance 214 Parameter vs 228 Koefisien (`COEFFICIENT_PROVENANCE_AUDIT.md`)

**Tanggal Audit:** 2026-12-12  
**Status:** **TERJELASKAN SECARA EMPIRIS & DIPISAHKAN TEGAS**

---

## 1. Temuan yang Diinvestigasi

1. **Artefak Historis Tahap 1 (Diarsipkan):**
   - `UAS/output/archive/legacy_experiments_stage1_root/01_uas_cv_all_models_summary.csv` (serta salinan bekunya di `UAS/output/experiments/original/01_uas_cv_all_models_summary.csv`) memuat kolom teks `interpretability` berisi string:
     - `LogisticRegression (C=1.0, default)` -> `"Tinggi (214 param log-odds)"`
     - `LogisticRegression (C=0.3, P12)` -> `"Tinggi (214 param log-odds L2)"`
2. **Artefak Final Aktif (Digunakan Manuskrip & Notebook):**
   - `UAS/output/experiments/final/logreg_coefficients_dev.csv` (dan `UAS/output/tables/tabel08_interpretabilitas_koefisien_logreg.csv`) berisi tepat **`228` baris koefisien** (`beta_log_odds`) ditambah `1` nilai `intercept_log_odds` (`-1.174450044887638`), yaitu **`229` parameter model linear**.

---

## 2. Pembuktian Matematis & Penelusuran Kode Sumber

Pemeriksaan forensik terhadap kode `ColumnTransformer` (`13` fitur numerik + `6` fitur biner + `9` fitur kategorikal nominal dengan `OneHotEncoder(handle_unknown="ignore", sparse_output=False)`) membuktikan bahwa **kedua angka bukan rekayasa dan tidak saling menyalahkan**, melainkan berasal dari **ukuran partisi pelatihan yang berbeda** ketika `OneHotEncoder` mempelajari kategori nominal langka:

### A. Rincian Jumlah Kategori Unik per Fitur Nominal (`SEED = 42`)

| Fitur Kategorikal Nominal | Partisi Latih `60%` P11–P13 (`n = 2.654`) | Lipatan Luar ke-5 CV `Dev` (`n = 2.832`) | Seluruh *Development Set* `80%` (`n = 3.539`) |
|---|---:|---:|---:|
| `Marital status` | `6` | `6` | `6` |
| `Application mode` | `15` | `17` | `18` |
| `Course` | `17` | `17` | `17` |
| `Previous qualification` | `16` | `17` | `17` |
| `Nacionality` | `17` | `17` | `19` |
| `Mother's qualification` | `26` | `25` | `28` |
| `Father's qualification` | `31` | `28` | `32` |
| `Mother's occupation` | `29` | `28` | `31` |
| `Father's occupation` | `37` | `40` | `41` |
| **Total Indikator *One-Hot* Nominal** | **`194`** | **`195`** | **`209`** |
| **Ditambah `13` Numerik + `6` Biner = Kolom Fitur (`X_transformed`)** | **`213` kolom** | **`214` kolom** | **`228` kolom** |
| **Ditambah `1` *Intercept* (`beta_0`) = Total Parameter Linear** | **`214` parameter** | **`215` parameter** | **`229` parameter** |

*(Catatan variasi antar-lipatan pada `5-Fold StratifiedKFold` di `Development Set`: Fold 1 = `219` kolom, Fold 2 = `215` kolom, Fold 3 = `217` kolom, Fold 4 = `220` kolom, Fold 5 = `214` kolom; kategori langka yang hanya muncul di lipatan validasi ditangani secara aman oleh `handle_unknown="ignore"`).*

### B. Asal String `"Tinggi (214 param log-odds)"`

- Pada proyek sebelumnya (`Pertemuan 11`–`13`), partisi pelatihan berukuran `60%` (`n = 2.654`), yang menghasilkan `213` bobot fitur + `1` *intercept* = **`214` parameter *log-odds***.
- Ketika skrip Pertemuan 14 (`scripts/run_experiments.py` baris 119–120) dan skrip ekstensi tahap 1 UAS (`run_uas_ensemble_extension.py`) ditulis, kamus keterangan teks `interp_map` menyalin label string statis `"Tinggi (214 param log-odds)"` tersebut tanpa menghitung ulang `len(coef_)` secara dinamis pada *Development Set* `80%` (`n = 3.539`).
- Sebaliknya, berkas aktif `UAS/output/experiments/final/logreg_coefficients_dev.csv` melakukan `Pipeline.fit(X_dev, y_dev)` secara aktual pada seluruh *Development Set* (`n = 3.539`), mengekstrak `get_feature_names_out()`, dan menghasilkan tepat **`228` baris koefisien fitur** (`13 + 6 + 209 = 228`) ditambah `1` *intercept* (`total 229 parameter`).

---

## 3. Keputusan Tata Kelola Artefak

1. **Tidak Ada Pemalsuan/Pengubahan Nilai Historis:** Kedua berkas historis tetap dipertahankan apa adanya tanpa mengubah baris maupun angkanya.
2. **Pemisahan Direktori & Penandaan Provenance:**
   - **Sumber Aktif Naskah & Notebook Final:** `UAS/output/experiments/final/logreg_coefficients_dev.csv` dan `UAS/output/tables/tabel08_interpretabilitas_koefisien_logreg.csv` (`228` koefisien fitur pada *Development Set* `n = 3.539`).
   - **Arsip Historis (Tidak Digunakan untuk Klaim Final):** `UAS/output/archive/legacy_experiments_stage1_root/01_uas_cv_all_models_summary.csv` dan `UAS/output/experiments/original/01_uas_cv_all_models_summary.csv` (dilengkapi `README_HISTORICAL_ARCHIVE.md` dan `README_HISTORICAL_DO_NOT_USE.md`).
