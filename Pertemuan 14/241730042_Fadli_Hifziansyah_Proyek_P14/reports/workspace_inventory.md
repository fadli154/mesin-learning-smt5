# Inventarisasi Berkas Workspace & Audit Proyek Sebelumnya (Tahap 1)

Inventarisasi dilakukan secara rekursif sebelum merancang dan memperbarui proyek Pertemuan 14. Seluruh berkas Pertemuan 11, 12, 13, materi resmi P14, templat UAS, dan dataset asli di root diperlakukan **baca-saja (*read-only*)**.

## 1. Inventarisasi Berkas Workspace

| Berkas | Jenis | Fungsi | Kondisi | Digunakan untuk |
|---|---|---|---|---|
| `Pertemuan 14/04_TUGAS_P14_Proyek_End_to_End_yang_Reproducible.ipynb` | Notebook templat dosen | Kerangka wajib 17 seksi tugas & rubrik asesmen P14 | Tersedia, lengkap (`20` sel) | Templat utama `notebooks/241730042_Fadli_Hifziansyah_P14_TugasML.ipynb` |
| `Pertemuan 14/01_PPT_P14_01_PPT_Implementasi_Proyek_Pembelajaran_Mesin.pptx` | Presentasi dosen | Konsep struktur proyek, *evidence chain*, perbandingan model, model card, & 4 titik rawan (`10` slide) | Tersedia, terbaca penuh | Acuan desain alur kerja & pencegahan titik rawan |
| `Pertemuan 14/02_MODUL_P14_Modul_Detail_Implementasi_Proyek_Pembelajaran_Mesin.docx.pdf` | Modul resmi dosen | Panduan detail implementasi *end-to-end*, studi kasus, *error analysis*, checklist (`26` halaman) | Tersedia, terbaca penuh | Acuan prosedur eksperimen, verifikasi manual, & 5 pertanyaan checklist |
| `Pertemuan 11/241730042_Fadli_Hifziansyah_P11_TugasML_REVISI.ipynb` | Notebook eksperimen P11 | Eksperimen awal klasifikasi biner, kalibrasi isotonic, & optimasi *threshold* (`t*=0.3483`) | Tersedia, read-only | Acuan pemetaan target, seleksi 28 fitur konservatif, & indeks split 80/20 |
| `Pertemuan 12/241730042_Fadli_Hifziansyah_P12_TugasML.ipynb` & `PERBANDINGAN_MODEL_P12.md` | Notebook & laporan P12 | *GridSearchCV* `LogisticRegression` & pembandingan kandidat di Train/Val/Test | Tersedia, read-only | Kandidat `LogisticRegression(C=0.3)` & audit pemakaian ulang *Test Set* |
| `Pertemuan 13/241730042_Fadli_Hifziansyah_P13_TugasML.ipynb` | Notebook final P13 | Studi neural network `MLPClassifier` (`(32,) ReLU`, 3 seed) & perbandingan ketat vs LogReg | Tersedia, final revisi (`30` sel) | Riwayat eksperimen MLP historis & proteksi *Test Set* |
| `Pertemuan 13/AUDIT_FINAL_P13.md` & `luaran_p13_final/` | Laporan audit & luaran P13 | Dokumentasi revisi P13, 13 CSV hasil, & 3 grafik | Tersedia, read-only | Pencatatan riwayat P13 di `reports/experiment_log.csv` |
| `dataset-asli.csv` (root & folder P11–P13) | Dataset penelitian (CSV `;`) | Dataset resmi UCI ML Repository ID `#697` (`4.424` baris x `37` kolom) | Utuh, LF SHA-256 `19737f02...` | Disalin utuh ke `data/raw/dataset-asli.csv` (tanpa modifikasi) |
| `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | Notebook templat artikel UAS | Format penulisan ilmiah bagian Metode & Hasil | Tersedia, read-only | Penyelarasan struktur `reports/article_draft_metode_hasil.md` |

*Catatan penamaan berkas:* Di workspace, berkas notebook tugas dosen bernama `04_TUGAS_P14_Proyek_End_to_End_yang_Reproducible.ipynb` (tanpa akhiran `(1)`).

---

## 2. Audit 14 Poin Notebook Sebelumnya (Pertemuan 11–13)

| No | Aspek Audit | Temuan pada P11–P13 | Tindak Lanjut di Proyek P14 |
|---:|---|---|---|
| 1 | **Definisi target** | Menggunakan `label_dropout = (Target == "Dropout").astype(int)` (`Dropout=1` `1.421`, `Graduate+Enrolled=0` `3.003`). | Dipertahankan konsisten pada `src/data_loader.py` + uji sensitivitas terpisah tanpa `Enrolled`. |
| 2 | **Jumlah dan daftar fitur** | Menggunakan `28` fitur konservatif hingga akhir Semester 1 (`6` fitur Sem. 2 + `Debtor` + `Tuition fees up to date` dikeluarkan). | Dikunci via `FEATURES_28` & `validate_feature_columns()` pada `src/preprocessing.py` serta dicatat pada `data/data_dictionary.csv` (37 kolom). |
| 3 | **Pembagian dataset** | Holdout `60/20/20` (`Train=2.654`, `Val=885`, `Test=885`) memakai dua tahap `train_test_split(..., stratify=..., random_state=42)`. | Direkonstruksi tepat menjadi `80% Development` (`n=3.539`) dan `20% Test Locked` (`n=885`), lalu dijalankan `5-fold StratifiedKFold` di `Development`. |
| 4 | **Random seed** | `SEED = 42` pada split; P13 memisahkan `SPLIT_SEED = 42` dari seed MLP `[42, 123, 2026]`. | Dikonsolidasikan via `SEED = 42` pada `src/config.py`, split, CV, model, dan dicatat di `experiment_config.json`. |
| 5 | **Preprocessing** | Numerik (`median` + `StandardScaler`), Biner (`most_frequent`), Nominal (`most_frequent` + `OneHotEncoder(handle_unknown="ignore")`). | Dipertahankan seragam dalam `ColumnTransformer` pada `src/preprocessing.py` (menghasilkan `213` kolom pada *Development Set*). |
| 6 | **Pipeline** | Sudah memakai `Pipeline`, kecuali beberapa eksperimen awal/internal MLP di P13 yang memisahkan pemanggilan *preprocessor* saat *early stopping*. | Di P14 **100% seluruh model** (termasuk `DummyClassifier`, `DecisionTree` bawaan & Nested-CV, dan `MLPClassifier`) wajib berada di dalam `Pipeline`. |
| 7 | **Baseline** | `DummyClassifier` belum konsisten menjadi pembanding utama pada semua tabel P12/P13. | `DummyClassifier(strategy="prior")` dimasukkan sebagai baris pertama resmi di seluruh tabel CV dan Test P14. |
| 8 | **Logistic Regression** | P11 memakai `C=1.0` + kalibrasi isotonic; P12 memilih `C=0.3` via `GridSearchCV`. | Keduanya (`C=1.0` dan `C=0.3`) dibandingkan adil pada *5-fold CV* P14 dengan `Pipeline` dan metrik identik. |
| 9 | **Decision Tree** | Tidak dievaluasi sebagai pembanding utama di P13 (hanya sebagian di P12). | Ditambahkan lengkap sesuai modul dosen: `DecisionTree (default)` dan `DecisionTree (tuned Nested-CV)` dengan inner 3-fold `GridSearchCV`. |
| 10 | **MLP** | Dievaluasi khusus pada P13 (`(32,) ReLU`, 3 seed) pada holdout `2.654 / 885` (`Mean ExtVal AP = 0,8300`). | Riwayat P13 dipisahkan jujur di `reports/experiment_log.csv`, dan `MLPClassifier ((32,) ReLU, ES)` ikut dievaluasi kembali di *5-fold CV* P14 (`0,7939 ± 0,0127`). |
| 11 | **Hasil evaluasi** | Metrik tersebar antar notebook (`P11`, `P12`, `P13`) dengan partisi validasi berbeda. | Disatukan dalam tabel presisi penuh `outputs/tables/03_cv_per_fold_p14.csv`, `04_cv_model_comparison_summary.csv`, dan `06_final_test_evaluation_p14.csv`. |
| 12 | **Analisis kesalahan** | Analisis error awal dan subgroup belum terstruktur seragam per skema P14. | Ditambahkan audit 4 kasus nyata (`08_error_analysis_test_cases.csv`) serta audit 5 dimensi subkelompok + status 3 kelas (`09_subgroup_audit_test.csv`). |
| 13 | **Riwayat penggunaan Val/Test** | Partisi `Test Set` (`n=885`) pernah dievaluasi satu kali di akhir P11 dan P12; dilindungi agar tidak disentuh saat P13. | Dicatat transparan di `FINAL_AUDIT_P14.md` sebagai `NEEDS ATTENTION` (bukan *blind test* murni), serta `Test Set` hanya dievaluasi satu kali setelah model P14 dikunci dari CV. |
| 14 | **Keputusan model utama** | P12 & P13 memilih `LogisticRegression (C=0.3)` dibanding varian lain dan MLP. | Dikonfirmasi ulang melalui bukti 5-fold CV P14, kestabilan skor, *Brier Score* terendah, keterbacaan koefisien, dan evaluasi *Test Set*. |
