# Prediksi Risiko Dropout Mahasiswa Berdasarkan Data Akhir Semester Pertama (Proyek End-to-End Pertemuan 14)

Proyek Machine Learning *end-to-end* yang terstruktur, *reproducible*, terdokumentasi, dan terverifikasi untuk tugas Pertemuan 14 (*Milestone UAS*), mengintegrasikan rangkaian eksperimen Pertemuan 11–13 menjadi paket kode modular, skrip otomasi, pengujian unit, *Model Card*, *Evidence Chain*, dan draf bagian artikel ilmiah UAS.

**Identitas Pengembang:** Fadli Hifziansyah (NIM `241730042` | Kelas `5 INF B` | Mata Kuliah Pembelajaran Mesin)

---

## 1. Tujuan Proyek dan *Problem Framing*
* **Masalah & Tujuan Prediksi:** Membangun serta mengaudit alur prediksi dini risiko mahasiswa mengalami putus studi (`Dropout = 1` vs. `Enrolled + Graduate = 0`) menggunakan **`28` fitur konservatif hingga akhir Semester Pertama** tanpa kebocoran informasi masa depan (*temporal leakage*).
* **Unit Analisis & Waktu Prediksi:** Satu baris mewakili satu mahasiswa (`4.424` observasi) tepat pada akhir Semester Pertama. Seluruh `6` fitur Semester Kedua dan `2` kolom pembayaran (`Debtor`, `Tuition fees up to date`) dikeluarkan.
* **Pengguna & Keputusan yang Dibantu:** Peneliti, pengelola analisis akademik, dan dosen wali sebagai sinyal awal (*human-in-the-loop*) untuk memprioritaskan konsultasi akademik suportif.
* **Konsekuensi Kesalahan & Batas Penggunaan:** *False Negative* menunda pendampingan mahasiswa berisiko; *False Positive* menyita kuota konseling dan berisiko menimbulkan stigma bila ditafsirkan kaku. Model **dilarang keras** dipakai untuk menjatuhkan sanksi, mencabut beasiswa, menentukan kelulusan/penerimaan, atau keputusan administratif otomatis.

## 2. Struktur Folder Proyek
```text
241730042_Fadli_Hifziansyah_Proyek_P14/
├── README.md
├── requirements.txt
├── .gitignore
├── experiment_config.json
├── environment_info.txt
├── data/
│   ├── raw/
│   │   ├── README.md
│   │   └── dataset-asli.csv
│   ├── processed/
│   │   └── README.md
│   └── data_dictionary.csv
├── notebooks/
│   ├── 01_exploratory_data_analysis.ipynb
│   └── 241730042_Fadli_Hifziansyah_P14_TugasML.ipynb
├── src/
│   ├── __init__.py
│   ├── config.py
│   ├── data_loader.py
│   ├── preprocessing.py
│   ├── models.py
│   ├── evaluation.py
│   └── reporting.py
├── scripts/
│   ├── download_data.py
│   ├── run_experiments.py
│   └── verify_project.py
├── outputs/
│   ├── tables/
│   ├── figures/
│   ├── logs/
│   └── models/
├── reports/
│   ├── workspace_inventory.md
│   ├── data_audit.md
│   ├── experiment_log.csv
│   ├── decision_log.md
│   ├── evidence_map.csv
│   ├── model_card.md
│   ├── limitations_ethics.md
│   ├── article_draft_metode_hasil.md
│   └── FINAL_AUDIT_P14.md
└── tests/
    ├── test_data.py
    ├── test_preprocessing.py
    └── test_pipeline.py
```

## 3. Deskripsi & Cara Mendapatkan Dataset
* **Sumber Resmi:** *Predict Students' Dropout and Academic Success*, UCI Machine Learning Repository ID `#697` (DOI: `10.24432/C5MC89`, lisensi **CC BY 4.0**; Realinho et al., *Data* 2022, DOI: `10.3390/data7110146`).
* **Ukuran & Integritas:** `4.424` baris x `37` kolom (`0` missing, `0` duplikat), delimiter `;`, encoding `utf-8-sig`, *checksum* LF SHA-256 `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`.
* **Cara Memperoleh/Verifikasi Data:** Berkas `data/raw/dataset-asli.csv` sudah disertakan secara sah di paket ZIP (CC BY 4.0). Bila mengunduh ulang dari sumber resmi UCI, jalankan:
  ```powershell
  python scripts/download_data.py
  ```

## 4. Persyaratan Perangkat Lunak & Versi Python
* **Versi Python Teruji:** **`Python 3.14.5`** (seluruh pengujian, eksperimen, *unit test*, notebook, model artifact `.joblib`, dan verifikasi *clean-room* dijalankan pada versi ini). Versi Python lain (misalnya `3.11–3.13`) maupun OS Linux/macOS **belum diuji** pada validasi akhir proyek ini.
* **Pustaka Inti Teruji (`requirements.txt`):** dipisahkan antara *runtime* (`numpy==2.4.4`, `pandas==3.0.6`, `scikit-learn==1.9.1`, `scipy==1.17.1`, `matplotlib==3.10.9`, `seaborn==0.13.2`, `joblib==1.6.0`) dan notebook/verifikasi (`nbformat==5.11.1`, `nbclient==0.11.0`, `ipykernel==7.4.0`). Pengujian unit memakai pustaka standar `unittest`.
* ***Lock File* Bersih (`requirements-lock.txt`):** Dihasilkan melalui `pip freeze` dari *virtual environment* proyek bersih (**`52` paket** tanpa paket global seperti `torch`, `pywin32`, `mcp`, atau `graphifyy`; paket khusus Windows memakai *environment marker* `sys_platform == "win32"`). Digunakan pula untuk menjamin kompatibilitas memuat `outputs/models/final_logreg_pipeline.joblib` (`scikit-learn==1.9.1`, `final_logreg_pipeline_meta.json`).

## 5. Instalasi dan Cara Menjalankan Proyek

### A. Windows PowerShell (Lingkungan Teruji)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements-lock.txt   # atau: pip install -r requirements.txt
python scripts/download_data.py
python -m unittest discover -s tests -v
python scripts/run_experiments.py
python scripts/verify_project.py --strict-reports
```

### B. Linux / macOS (Instruksi Setara — Belum Diuji pada Lingkungan Ini)
```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install --upgrade pip
pip install -r requirements-lock.txt   # atau: pip install -r requirements.txt
python3 scripts/download_data.py
python3 -m unittest discover -s tests -v
python3 scripts/run_experiments.py
python3 scripts/verify_project.py --strict-reports
```

### C. Google Colab
Unggah atau *mount* folder `241730042_Fadli_Hifziansyah_Proyek_P14` ke Google Drive, arahkan direktori kerja ke root proyek, lalu buka `notebooks/241730042_Fadli_Hifziansyah_P14_TugasML.ipynb` dan pilih **Runtime -> Restart session and run all**.

## 6. Cara Membuka dan Menjalankan Notebook dari Awal
Untuk menjalankan ulang kedua notebook dari kernel bersih tanpa state tersembunyi (menggunakan `nbclient` atau Jupyter IDE / VS Code):
```powershell
python -c "import nbformat; from nbclient import NotebookClient; from pathlib import Path; p=Path('notebooks/241730042_Fadli_Hifziansyah_P14_TugasML.ipynb'); nb=nbformat.read(p, as_version=4); NotebookClient(nb, timeout=300).execute(cwd=str(p.parent.resolve())); nbformat.write(nb, p)"
```

## 7. Lokasi Output Utama
* **Tabel hasil eksperimen:** `outputs/tables/01_...csv` sampai `11_sensitivity_no_enrolled_per_fold.csv`
* **Grafik 300 DPI:** `outputs/figures/01_...png` sampai `04_subgroup_and_error_profile.png`
* **Model terlatih & log:** `outputs/models/final_logreg_pipeline.joblib`, `outputs/models/final_logreg_pipeline_meta.json`, `outputs/logs/run_summary.json`
* **Laporan tata kelola, artikel, & log reproduksibilitas:** `reports/model_card.md`, `reports/evidence_map.csv`, `reports/decision_log.md`, `reports/article_draft_metode_hasil.md`, `reports/FINAL_AUDIT_P14.md`, serta `reports/reproducibility/` (termasuk `clean_room_test.log` dan `clean_room_artifact_comparison.csv`)

## 8. Ringkasan Hasil Utama, Seed, dan Skema Validasi
* **Random Seed & Split Terpusat (`SEED = 42`):** `80%` *Development Set* (`n = 3.539`, `Dropout 32,13%`) dan `20%` *Test Set* (`n = 885`, `Dropout 32,09%`, identik dengan P11–P13).
* **Skema Validasi Adil:** `StratifiedKFold(n_splits=5, shuffle=True, random_state=42)` di atas `Development Set` dengan seluruh transformasi prapemrosesan di dalam `Pipeline`.
* **Hasil 5-Fold CV (`n = 3.539`):**
  * `DummyClassifier (prior)`: `AP = 0,3213 ± 0,0007`, `ROC-AUC = 0,5000`, `Brier = 0,2181`
  * `LogisticRegression (C=1,0)`: `AP = 0,8220 ± 0,0233`, `ROC-AUC = 0,8782 ± 0,0169`, `F1 = 0,7092`, `Brier = 0,1205`
  * **`LogisticRegression (C=0,3)` [Model Terpilih]:** `AP = 0,8219 ± 0,0218`, `ROC-AUC = 0,8792 ± 0,0156`, `F1 = 0,7137`, `Brier = 0,1198` (*single-fit* median `5` ulangan = `0,0923` dtk)
  * `DecisionTree (default)`: `Train AP = 1,0000` vs. `CV AP = 0,5164 ± 0,0213` (*overfitting* parah)
  * `DecisionTree (tuned Nested-CV, inner 3-fold per outer fold)`: `CV AP = 0,7492 ± 0,0232`, `ROC-AUC = 0,8334 ± 0,0202`, `F1 = 0,6819`, `Brier = 0,1414` (*single-fit* refit median = `0,0558` dtk; parameter tiap outer fold dicatat terpisah pada `P14-NCV-F1..F5` di `reports/experiment_log.csv`)
  * `MLPClassifier ((32,) ReLU, ES)`: `CV AP = 0,7939 ± 0,0127`, `ROC-AUC = 0,8632`, `F1 = 0,6706`, `Brier = 0,1303` (*single-fit* median = `0,5375` dtk)
* **Evaluasi Final *Test Set* (`n = 885`, ambang `0,50`):** `AP = 0,8328` (vs. `Dummy = 0,3209`), `ROC-AUC = 0,8938`, `Precision = 0,8257`, `Recall = 0,6338`, `Specificity = 0,9368`, `F1 = 0,7171`, `Brier = 0,1161` (`TP=180, FP=38, TN=563, FN=104`).
* **Reproduksibilitas:** Jalankan `python scripts/run_experiments.py` diikuti `python scripts/verify_project.py --strict-reports` pada lingkungan bersih dari `requirements-lock.txt` (`52` paket); angka metrik CV & Test akan identik, dan metadata kompatibilitas `.joblib` (`scikit-learn==1.9.1`) diperiksa otomatis di `outputs/models/final_logreg_pipeline_meta.json`.

## 9. Keterbatasan Utama dan Etika Penggunaan
1. *Test Set* yang sama pernah dievaluasi satu kali di akhir P11 dan P12 sehingga bukan *blind test* independen baru.
2. Kelas `Enrolled` (`17,95%`) mengalami *right-censoring* dan menyumbang `25` dari `38` *False Positive* di *Test Set*. Analisis sensitivitas tanpa `Enrolled` (`10_sensitivity_no_enrolled.csv`, `11_sensitivity_no_enrolled_per_fold.csv`) memakai Nested CV sejati murni di subset Dev terkunci (`n = 2.904`) bersifat **eksploratif**, bukan *blind test* baru dan bukan bukti kausal.
3. Pada ambang tetap `0,50`, kelompok penerima beasiswa (`n_total = 205`, `n_positive = 19 < 30`, `Recall = 0,3158`, Wilson 95% CI `[0,1536–0,5399]`) dan `Internasional = 1 (Ya)` (`n_total = 24 < 50`, `n_positive = 9`, `n_negative = 15`, `Recall = 0,4444` `[0,1888–0,7333]`) berstatus **`INSUFFICIENT_EVIDENCE`**; kelompok berstatus `SCREENING_OK` juga tetap menampilkan rentang 95% Wilson CI dan bukan bukti presisi statistik mutlak.
4. Pada `MLPClassifier(early_stopping=True)`, preprocessing dipelajari memakai seluruh *outer training fold* sebelum *internal validation* dipisah (tanpa kebocoran *outer validation*), sehingga *internal validation* MLP tidak sepenuhnya terisolasi dari *fit preprocessing*.
5. Ketiadaan kolom tahun masuk eksplisit membatasi validasi kronologis antarkohort, dan data Portugal belum teruji di konteks perguruan tinggi Indonesia.
6. **Etika & Larangan Mutlak:** Skor probabilitas hanya boleh digunakan untuk penawaran pendampingan akademik suportif dengan peninjauan manusia, bukan hukuman, penghapusan beasiswa, atau stigmatisasi mahasiswa (`reports/model_card.md`).

## 10. Referensi, Kode Adaptasi, dan Pernyataan Penggunaan AI
* **Referensi:** Realinho et al. (2021), UCI `#697` DOI `10.24432/C5MC89`; Realinho et al. (2022), *Data* `7(11)`, 146 DOI `10.3390/data7110146`; Pedregosa et al. (2011), *JMLR* 12, 2825-2830 (`scikit-learn 1.9.1`); Grinsztajn et al. (2022), *NeurIPS* 35, 507-520.
* **Kode Adaptasi:** Struktur kode diadaptasi dari templat resmi tugas dosen (`04_TUGAS_P14_Proyek_End_to_End_yang_Reproducible.ipynb`), pola standar dokumentasi `scikit-learn` (`Pipeline`, `ColumnTransformer`), serta notebook P11–P13 milik penulis sendiri, tanpa menyalin repositori mahasiswa atau pihak ketiga lain.
* **Penggunaan AI:**
  * **Antigravity:** Membantu implementasi, *refactoring source code*, pembuatan dokumentasi, dan pengujian proyek.
  * **ChatGPT:** Membantu penyusunan *prompt*, peninjauan metodologi, audit independen, serta evaluasi kejelasan dan konsistensi penjelasan.
  * Mahasiswa (**Fadli Hifziansyah, NIM `241730042`**) tetap bertanggung jawab penuh memeriksa, menjalankan, memahami, dan memverifikasi seluruh hasil.
