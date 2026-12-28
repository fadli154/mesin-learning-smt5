# Prediksi Dini Risiko Dropout Mahasiswa pada Akhir Semester Pertama

Repositori artefak final Pertemuan 16 dan UAS Mata Kuliah Pembelajaran Mesin (**Fadli Hifziansyah**, NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten).

## 1. Ringkasan Proyek

Proyek ini membandingkan model linear terregularisasi, pohon keputusan tunggal, ansambel pohon (*Random Forest* dan *Gradient Boosting*), serta jaringan saraf (*Multilayer Perceptron*) untuk memprediksi risiko *dropout* mahasiswa pada **akhir Semester Pertama** menggunakan dataset publik *Predict Students' Dropout and Academic Success* (UCI ML Repository ID `#697`, `N = 4.424`). Seluruh prapemrosesan dibungkus dalam `sklearn.pipeline.Pipeline` untuk mencegah *data leakage*, sedangkan fitur Semester Kedua dan variabel pembayaran tanpa cap waktu dikeluarkan untuk mencegah *temporal leakage*.

## 2. Latar Belakang Masalah

Putus studi (*dropout*) di perguruan tinggi berdampak pada kerugian akademik, finansial, dan psikologis mahasiswa. Deteksi risiko di akhir Semester Pertama memberi waktu bagi dosen wali dan unit konseling untuk menawarkan pendampingan belajar sukarela sejak awal Semester Kedua, jauh sebelum mahasiswa terlambat tertolong.

## 3. Pertanyaan Penelitian

1. Seberapa jauh model pembelajaran mesin mengungguli baseline `DummyClassifier (prior)` dalam memeringkat risiko *dropout* hanya dengan 28 fitur akhir Semester Pertama?
2. Bagaimana perbandingan kinerja (*Average Precision*, ROC-AUC, F1, kalibrasi probabilitas), stabilitas lintas lipatan, interpretabilitas, dan waktu latih antara *Logistic Regression*, *Decision Tree*, *Random Forest*, *Gradient Boosting*, dan *MLP*?
3. Sejauh mana penyensoran kanan (*right-censoring*) kelas `Enrolled` dan variasi performa antarsubkelompok membatasi penggunaan operasional model?

## 4. Ringkasan Dataset

- **Nama:** *Predict Students' Dropout and Academic Success* (UCI ID `#697`, DOI `10.24432/C5MC89`, lisensi `CC BY 4.0`).
- **Observasi & Kolom:** `4.424` mahasiswa × `37` kolom asli (`0` nilai hilang, `0` duplikasi identik).
- **Target biner:** `Dropout = 1` (`1.421`; `32,12%`) lawan bukan `Dropout = 0` (`3.003`; `67,88%`, gabungan `Graduate = 2.209` dan `Enrolled = 794`).
- **Fitur:** `28` fitur akhir Semester Pertama (`13` numerik, `6` biner, `9` nominal) menjadi `228` kolom fitur setelah `ColumnTransformer` pada *Development Set*.
- Rincian lengkap: `docs/DATA_CARD.md` dan `docs/FEATURE_AVAILABILITY_AUDIT.md`.

## 5. Struktur Direktori

```text
artefak-p16-github/
├── configs/                # Konfigurasi pusat eksperimen (default.yaml)
├── data/                   # Petunjuk data & lokasi unduhan raw (CSV tidak di-commit)
├── src/student_dropout_ml/ # Paket Python modular (data, preprocessing, models, evaluation, dll.)
├── scripts/                # CLI utama: download_data.py, run_experiments.py, evaluate.py, generate_reports.py
├── tests/                  # 6 berkas unit & integrasi pytest (config, data, splits, pipeline, evaluation, reproducibility)
├── notebooks/              # 4 notebook audit & verifikasi reproduksi (membaca output scripts/, nol fallback angka)
├── reports/                # Tabel CSV, gambar PNG, dan ringkasan metrik JSON hasil eksekusi aktual
├── docs/                   # Data Card, Model Card, audit leakage, matriks bukti, viva guide, dll.
├── deliverables/           # PDF luaran wajib Pertemuan 16 (Refleksi & Checklist)
├── artifacts/              # Direktori model terlatih lokal (joblib tidak di-commit)
├── pyproject.toml          # Metadata paket Python
├── requirements.txt        # Daftar dependensi minimum teruji
└── CITATION.cff            # Metadata sitasi repositori
```

## 6. Persyaratan Lingkungan

- Python `3.11+` (lingkungan eksekusi acuan: Python `3.14.5` pada Windows 11).
- Pustaka utama tercantum di `requirements.txt` (`numpy`, `pandas`, `scikit-learn`, `scipy`, `matplotlib`, `PyYAML`, `joblib`, `pytest`, `nbformat`, `nbclient`, `ipykernel`).
- Detail versi pustaka aktual dan hasil uji lingkungan dicatat di `docs/REPRODUCIBILITY.md`.

## 7. Instalasi

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# Linux / macOS:
# source .venv/bin/activate

pip install --upgrade pip
pip install -r requirements.txt
pip install -e .
```

## 8. Cara Memperoleh Dataset

Berkas dataset mentah tidak disertakan di Git (`data/raw/*.csv` berada di `.gitignore`). Jalankan skrip berikut untuk mengunduh langsung dari UCI ML Repository dan memverifikasi checksum SHA-256 (LF-normalized):

```bash
python scripts/download_data.py
```

Jika lingkungan tidak memiliki akses internet, unduh manual dari https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success, ekstrak `data.csv`, dan simpan sebagai `data/raw/dataset_uci_697.csv`.

## 9. Cara Menjalankan Eksperimen End-to-End

```bash
python scripts/run_experiments.py
python scripts/evaluate.py
python scripts/generate_reports.py
```

Seluruh CSV di `reports/tables/`, JSON di `reports/metrics/`, dan grafik PNG di `reports/figures/` dihasilkan langsung dari tiga perintah di atas.

## 10. Cara Menjalankan Pengujian (`pytest`)

```bash
pytest -v
```

Enam berkas pengujian (`tests/test_config.py`, `tests/test_data.py`, `tests/test_splits.py`, `tests/test_pipeline.py`, `tests/test_evaluation.py`, `tests/test_reproducibility.py`) memeriksa validasi skema YAML & manifest bukti ketat, integritas data, ketiadaan tumpang tindih *Dev/Historical Held-Out*, isolasi prapemrosesan dalam `Pipeline`, validitas rentang metrik, serta determinisme `SEED = 42`.

## 11. Ringkasan Metodologi

- **Pembagian data:** 80% *Development Set* (`n = 3.539`) dan 20% *historical held-out evaluation* (`n = 885`, pernah diakses pada P11–P12), berstrata pada kolom `Target` 3 kelas dengan `SEED = 42` yang dimuat langsung dari `configs/default.yaml` melalui `load_config()`.
- **Validasi:** *5-Fold Stratified Cross-Validation* pada *Development Set*, dilengkapi *Harmonized 5×3 Nested-CV* di seluruh 5 keluarga algoritma (dengan catatan anggaran kandidat tidak sama: `LogReg 6`, `DT 24`, `RF 18`, `GB 24`, `MLP no-ES 8`).
- **Arsitektur eksekusi:** Seluruh pelatihan dan evaluasi model dijalankan melalui skrip CLI di `scripts/` (menghasilkan `reports/metrics/experiment_manifest.json`, `reports/tables/*.csv`, dan `reports/figures/article_fig01..05.png`), sedangkan keempat notebook di `notebooks/` berfungsi untuk audit data, verifikasi hasil eksperimen, analisis kesalahan/subkelompok, dan tinjauan akhir Pertemuan 16.
- **Prapemrosesan:** `SimpleImputer` + `StandardScaler` (numerik), `SimpleImputer` (biner), `SimpleImputer` + `OneHotEncoder(handle_unknown="ignore")` (nominal), seluruhnya berada di dalam `Pipeline`.
- **Metrik utama:** *Average Precision (AP)*, didampingi ROC-AUC, F1, Recall, Precision, Specificity, Brier Score, ECE-10, *calibration slope/intercept*, dan median waktu *single-fit* khusus *Development Set* (`n_fit = 2.831`, `n_pred = 708`, nol akses `X_test`).

## 12. Ringkasan Hasil Utama (Development Set, 5-Fold CV)

Seluruh angka bersumber dari `reports/tables/cv_model_comparison.csv`:

| Model | Mean CV AP ± SD | ROC-AUC | F1 | Brier | Gap Train–CV AP |
|---|---:|---:|---:|---:|---:|
| `DummyClassifier (prior)` | `0,3213 ± 0,0007` | `0,5000` | `0,0000` | `0,2181` | `0,0000` |
| `LogisticRegression (C=0.3, P12)` **[Terpilih]** | `0,8219 ± 0,0218` | `0,8792` | `0,7137` | `0,1198` | `+0,0256` |
| `DecisionTree (tuned Nested-CV)` | `0,7492 ± 0,0232` | `0,8334` | `0,6819` | `0,1414` | `+0,0844` |
| `RandomForest (tuned Nested-CV)` | `0,8145 ± 0,0107` | `0,8726` | `0,6997` | `0,1237` | `+0,1404` |
| `GradientBoosting (tuned Nested-CV)` | `0,8226 ± 0,0229` | `0,8793` | `0,7184` | `0,1194` | `+0,0945` |
| `MLPClassifier ((32,) ReLU, ES)` | `0,7939 ± 0,0127` | `0,8632` | `0,6706` | `0,1303` | `+0,0486` |

`LogisticRegression (C=0.3)` dipilih sebagai model acuan karena selisih CV AP terhadap `GradientBoosting` sangat tipis (`-0,0008`, namun `LogReg` unggul di `3/5` lipatan), celah *Train–CV* paling kecil di antara model pembelajar, kalibrasi *slope* paling mendekati ideal (`0,9817`), interpretabel melalui koefisien *log-odds*, dan waktu latih jauh lebih cepat.

## 13. Ringkasan Temuan Negatif dan Analisis Kesalahan

1. **Kegagalan konvergensi MLP tanpa *early stopping*:** Pada *Harmonized 5×3 Nested-CV*, `MLP (no-ES)` mencapai batas `max_iter=300` dengan `ConvergenceWarning`, *overfit* (`Train AP 0,9955` vs `CV AP 0,7898`), dan kalibrasi memburuk (`Brier 0,1437`).
2. **Dominasi *False Positive* dari kelas `Enrolled`:** Pada partisi uji historis (`n = 885`, ambang `0,50`), `65,79%` (`25/38`) *False Positive* `LogReg` berasal dari mahasiswa `Enrolled` yang mengalami *right-censoring*.
3. **Keterbatasan fitur Semester Pertama:** Kasus *False Negative* seperti mahasiswa yang melulusi `8/8` mata kuliah Semester Pertama namun tercatat *dropout* di akhir periode lolos di seluruh 5 keluarga algoritma.
4. **Kesenjangan subkelompok:** Pada ambang `0,50`, Recall mahasiswa Perempuan (`55,4%`) lebih rendah dari Laki-laki (`71,0%`); penerima beasiswa (`n_pos = 19`) dan mahasiswa internasional (`n_pos = 9`) ditandai `INSUFFICIENT_EVIDENCE` di `reports/tables/subgroup_evaluation.csv`.

## 14. Reproduksibilitas dan Catatan Lingkungan

Seluruh eksperimen dikunci pada `SEED = 42` (`configs/default.yaml`). Empat notebook di `notebooks/` (`01_data_audit.ipynb` hingga `04_p16_final_review.ipynb`) membaca langsung berkas CSV/JSON hasil eksekusi dan akan melempar `FileNotFoundError` jika artefak belum dibuat (nol *fallback* angka manual). Catatan reproduksibilitas lengkap ada di `docs/REPRODUCIBILITY.md`.

## 15. Keterbatasan dan Risiko Etika

- **Riwayat partisi uji historis:** Partisi `n = 885` pernah diakses pada P11–P12 sehingga tidak diklaim sebagai *blind test* independen baru (`docs/DATA_LEAKAGE_AUDIT.md`).
- **Konteks tunggal:** Data berasal dari satu politeknik di Portugal tanpa stempel tahun masuk eksplisit, sehingga belum siap diterapkan langsung di perguruan tinggi Indonesia.
- **Larangan penggunaan:** Model tidak boleh dipakai untuk sanksi DO otomatis, pencabutan beasiswa, atau pelabelan stigma (`docs/MODEL_CARD.md`).

## 16. Daftar Dokumentasi dan Luaran P16

- **Dokumentasi teknis & audit (`docs/`):** `DATA_CARD.md`, `FEATURE_AVAILABILITY_AUDIT.md`, `DATA_LEAKAGE_AUDIT.md`, `MODEL_CARD.md`, `REPRODUCIBILITY.md`, `ARTICLE_FIGURE_TRACEABILITY.csv`, `CLAIMS_EVIDENCE_MATRIX.csv`, `audits/REFERENCE_VERIFICATION.csv` (11 kolom tunggal), `audits/DOCUMENT_METADATA_AUDIT.csv`, `audits/JOURNAL_REQUIREMENTS_AUDIT.md`, `REFERENCES.md`, `AI_USE_DISCLOSURE.md`, `AUTHOR_CONTRIBUTIONS.md`, `REVISION_LOG.md`, `SUBMISSION_STATUS.md`, `VIVA_GUIDE.md`, `FINAL_AUDIT.md` (tersedia juga templat sanitasi publik `README_GITHUB_PUBLIC.md`).
- **Luaran PDF Pertemuan 16 (`deliverables/`):**
  - `241730042_Fadli_Hifziansyah_Refleksi_P16.pdf`
  - `241730042_Fadli_Hifziansyah_Checklist_P16.pdf`
  - `241730042_Fadli_Hifziansyah_Status_Artikel_dan_Revisi_P16.pdf`

## 17. Status Artikel Ilmiah

- **Jurnal sasaran:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (SINTA 4 terverifikasi, P-ISSN `2776-3102`, E-ISSN `2776-3374`).
- **Status saat ini:** **`Not submitted`** — draf naskah selesai disusun, menunggu persetujuan akhir penulis dan dosen pengampu sebelum unggah OJS (`docs/SUBMISSION_STATUS.md`).

## 18. Kontribusi Penulis

Rincian peran CRediT untuk **Fadli Hifziansyah** dan status persetujuan tertunda untuk pencantuman dosen pengampu (**Ahmad Tabrani**) dicatat pada `docs/AUTHOR_CONTRIBUTIONS.md`.

## 19. Pengungkapan Penggunaan AI

Penggunaan Antigravity dan ChatGPT sebagai alat bantu rekayasa perangkat lunak, dokumentasi, dan peninjauan metodologi beserta metode verifikasinya diungkapkan pada `docs/AI_USE_DISCLOSURE.md`.

## 20. Sitasi

Gunakan berkas `CITATION.cff` pada akar repositori. Saat merujuk dataset sumber, wajib menyitasi Realinho et al. (2021, 2022), UCI ML Repository ID `#697` (`10.24432/C5MC89`).

## 21. Lisensi

- **Dataset UCI `#697`:** Creative Commons Attribution 4.0 International (`CC BY 4.0`).
- **Kode dan dokumentasi repositori:** **Lisensi belum ditetapkan oleh penulis.** Berkas `LICENSE` sengaja belum dibuat sampai penulis menentukan lisensi kode sumber (misalnya MIT atau Apache-2.0) sebelum publikasi ke GitHub.
