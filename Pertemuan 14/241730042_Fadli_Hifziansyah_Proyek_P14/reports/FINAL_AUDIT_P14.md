# Laporan Audit Korektif & Final Micro-Repair P14 (`FINAL_AUDIT_P14.md`)

**Proyek:** `241730042_Fadli_Hifziansyah_Proyek_P14`  
**Mahasiswa:** Fadli Hifziansyah (NIM `241730042` | Kelas `5 INF B`)  
**Tanggal Audit Final:** 2026-12-09  
**Lingkungan Terverifikasi:** Windows 11 (`AMD Ryzen 7 7435HS`), `Python 3.14.5`, `numpy==2.4.4`, `pandas==3.0.6`, `scikit-learn==1.9.1` *(versi Python maupun OS lain belum diuji)*

---

## 1. Ringkasan Masalah yang Diperbaiki (Micro-Repair P14)
1. **Pembersihan `requirements-lock.txt`:** Lockfile sebelumnya (`189` baris) dihasilkan dari lingkungan Python global (mencampur pustaka luar seperti `torch`, `pywin32`, `mcp`, `graphifyy`). Diperbaiki dengan memisahkan `requirements.txt` (runtime vs. notebook/verifikasi) dan membekukan `requirements-lock.txt` dari **virtual environment bersih** menjadi **`52` paket** (dengan marker `; sys_platform == "win32"` pada `colorama`).
2. **Nested CV Sejati pada Analisis Sensitivitas Tanpa `Enrolled`:** `run_enrolled_exclusion_sensitivity()` sebelumnya memakai `tuned_dt_params` dari Development Set utama. Diperbaiki dengan menghapus parameter tersebut dan menjalankan **Nested CV 5 outer fold x 3 inner fold** (`24` kombinasi di dalam `Pipeline`) murni pada subset Dev terkunci (`n = 2.904`, `Dropout` vs. `Graduate`, tanpa menyentuh Test Set), disertai log per outer fold `11_sensitivity_no_enrolled_per_fold.csv` dan `P14-SENS-NCV-F1..F5`.
3. **Subgroup 95% Wilson Confidence Interval & Visualisasi Lengkap:** Menambahkan `wilson_interval()` untuk Recall dan FPR di `src/evaluation.py`, memperjelas status `SCREENING_OK` (batas skrining awal operasional, bukan presisi statistik mutlak) vs. `INSUFFICIENT_EVIDENCE`, serta memperbarui Gambar 4 (`04_subgroup_and_error_profile.png`) menampilkan seluruh 11 subkelompok demografis, label Gender Bahasa Indonesia, error bar 95% Wilson CI, jumlah `n` & `pos`, serta keterangan tanda bintang `*`.
4. **Keterbatasan Preprocessing *Internal Validation* MLP:** Menambahkan penjelasan metodologis konsisten di `reports/limitations_ethics.md`, `model_card.md`, `article_draft_metode_hasil.md`, `evidence_map.csv`, dan notebook P14 bahwa pada Pipeline MLP standar, preprocessing dipelajari dari seluruh *outer training fold* sebelum *internal validation* dipisah (tanpa kebocoran *outer validation*).
5. **Metadata & Verifikasi Kompatibilitas Model Artifact:** Menyimpan `outputs/models/final_logreg_pipeline_meta.json` (versi Python, `scikit-learn 1.9.1`, `numpy`, `pandas`, `joblib`, dan SHA-256 artefak). Verifier `scripts/verify_project.py` memeriksa metadata dan menangkap `InconsistentVersionWarning` tanpa menyembunyikannya serta menampilkan status `NEEDS ATTENTION` jika versi berbeda.
6. **Eksekusi *Fresh Kernel* Notebook P14 & Log Reproduksibilitas Clean-Room:** Menjalankan `01_exploratory_data_analysis.ipynb` dan `241730042_Fadli_Hifziansyah_P14_TugasML.ipynb` dari kernel bersih via `nbclient`, melakukan uji *clean-room* 8 tahap terhadap arsip `60` berkas memakai *venv* bersih dari `requirements-lock.txt`, serta merekam 7 berkas bukti di `reports/reproducibility/` (termasuk `clean_room_artifact_comparison.csv`).

---

## 2. Berkas yang Diubah / Ditambahkan pada Siklus Micro-Repair
* **Backup Pra-Revisi (di luar folder proyek & ZIP):** `scratch/backup_p14_pre_micro_repair` (`64` berkas).
* **Dependensi:** `requirements.txt`, `requirements-lock.txt` (`52` paket bersih).
* **Kode & Skrip:** `src/evaluation.py`, `src/reporting.py`, `scripts/run_experiments.py`, `scripts/verify_project.py`.
* **Unit Tests:** `tests/test_pipeline.py`, `tests/test_verifier_and_downloader.py` (`18` skenario uji).
* **Keluaran Baru/Diperbarui:** `outputs/tables/09_subgroup_audit_test.csv`, `10_sensitivity_no_enrolled.csv`, `11_sensitivity_no_enrolled_per_fold.csv`, `outputs/figures/04_subgroup_and_error_profile.png`, `outputs/models/final_logreg_pipeline.joblib`, `outputs/models/final_logreg_pipeline_meta.json`, `outputs/logs/run_summary.json`.
* **Dokumentasi, Notebook, & Log Reproduksibilitas:** `README.md`, `reports/decision_log.md`, `reports/experiment_log.csv`, `reports/model_card.md`, `reports/limitations_ethics.md`, `reports/article_draft_metode_hasil.md`, `reports/evidence_map.csv`, `reports/FINAL_AUDIT_P14.md`, `notebooks/01_exploratory_data_analysis.ipynb`, `notebooks/241730042_Fadli_Hifziansyah_P14_TugasML.ipynb`, serta folder `reports/reproducibility/` (`unit_tests.log`, `cli_execution.log`, `verifier_execution.log`, `notebook_p14_execution.log`, `clean_room_test.log`, `clean_room_artifact_comparison.csv`, `reproducibility_summary.md`).

---

## 3. Tabel Final Acceptance Test (12 Kriteria Wajib)

| Pemeriksaan | Kriteria Lulus | Status | Bukti Aktual & Lokasi |
|---|---|---:|---|
| **Requirements** | Hanya dependency proyek yang diperlukan | **PASS** | `requirements.txt` memisahkan `7` runtime deps & `3` notebook/verifier deps; tidak ada pustaka global terlarang. |
| **Lock file** | Dibuat dari environment bersih | **PASS** | `requirements-lock.txt` (`52` paket) dibekukan dari venv bersih terpisah & teruji instalasinya di venv kedua (`task-1642`) serta venv clean-room. |
| **Sensitivity Nested CV** | Tuning terisolasi per outer fold | **PASS** | `10_sensitivity_no_enrolled.csv` & `11_sensitivity_no_enrolled_per_fold.csv`: `DecisionTree (tuned Nested-CV)` mencatat `CV AP = 0,8753 ± 0,0173` dengan parameter terpisah per fold (`P14-SENS-NCV-F1..F5`). |
| **Subgroup** | Denominator dan confidence interval benar | **PASS** *(risiko `NEEDS ATTENTION`)* | `09_subgroup_audit_test.csv` & `04_subgroup_and_error_profile.png` memuat `n_total`, `n_positive`, `n_negative`, 95% Wilson CI untuk Recall & FPR, `SCREENING_OK` vs. `INSUFFICIENT_EVIDENCE` (`Beasiswa=1` `n_pos=19`, `Internasional=1` `n_total=24`). |
| **MLP** | Keterbatasan internal preprocessing dijelaskan | **PASS** | Narasi resmi keterbatasan *fit preprocessing* pada *outer training fold* sebelum *internal validation* MLP tercantum konsisten di `limitations_ethics.md`, `model_card.md`, artikel, `evidence_map.csv`, & notebook P14. |
| **Model artifact** | Versi kompatibel terverifikasi | **PASS** | `outputs/models/final_logreg_pipeline_meta.json` mengunci `scikit-learn==1.9.1`, `Python 3.14.5`, & SHA-256; unit test `test_verifier_detects_model_version_mismatch` terbukti menandai `NEEDS ATTENTION` bila versi beda. |
| **Unit testing** | Seluruh test lulus | **PASS** | `reports/reproducibility/unit_tests.log`: `18/18` tes **OK** dalam `26,75s` (total proses `30,06s`, exit code `0`). |
| **Notebook P14** | Berhasil fresh-kernel execution | **PASS** | `reports/reproducibility/notebook_p14_execution.log`: EDA `execs=[1..3]` (`0` error, `3,92s`) & P14 `execs=[1..10]` (`0` error, `66,95s`, Audit Kesimpulan `299` kata **LULUS**). |
| **CLI** | Eksperimen selesai dan output tersedia | **PASS** | `reports/reproducibility/cli_execution.log`: `scripts/run_experiments.py` selesai `81,00s` (internal `69,25s`, exit code `0`; `Test AP=0,8328, AUC=0,8938, F1=0,7171, Brier=0,1161`). |
| **Verifier** | Pemeriksaan ketat lulus | **PASS** | `reports/reproducibility/verifier_execution.log`: `python scripts/verify_project.py --strict-reports` **LULUS** seluruh validasi teknis (bebas bias baseline, cek 7 berkas log reproduksibilitas, `18/18` tes OK). |
| **ZIP clean-room** | Proyek berhasil dijalankan dari folder hasil ekstraksi | **PASS** | `reports/reproducibility/clean_room_test.log` & `clean_room_artifact_comparison.csv`: 8 tahap penuh pada arsip `60` berkas (`525,26s`), `476` metrik dibandingkan (`MaxDiff = 0,000e+00`); verifikasi 8 tahap penuh terhadap arsip final tanpa modifikasi lanjutan dicatat eksternal di `CLEAN_ROOM_FINAL_ZIP_RECEIPT.log`. |
| **Dokumentasi** | Seluruh angka dan klaim konsisten | **PASS** *(catatan `NEEDS ATTENTION` histori Test)* | `README.md`, laporan `reports/`, `evidence_map.csv`, & notebook sinkron penuh terhadap angka runtime terbaru serta tetap transparan atas pemakaian ulang Test Set P11–P12 & *right-censoring* `Enrolled`. |

---

## 4. Keterbatasan yang Tetap Dipertahankan Secara Jujur
1. **Histori *Test Set* (`885` baris):** Identik dengan partisi yang pernah dievaluasi di akhir P11–P12 (*NEEDS ATTENTION* independensi).
2. **Right-Censoring `Enrolled` (`17,95%`) & Sifat Eksploratif Sensitivitas:** Tetap menyumbang `25/38` *False Positive* di *Test Set*; analisis tanpa `Enrolled` bersifat eksploratif, bukan bukti kausal maupun *blind test* baru.
3. **Subkelompok Kecil & Lebar Interval:** `Beasiswa = 1` (`n_pos = 19`) dan `Internasional = 1` (`n_total = 24`) berstatus `INSUFFICIENT_EVIDENCE`; kelompok `SCREENING_OK` masih memiliki lebar 95% Wilson CI yang harus dipertimbangkan.
4. **Keterbatasan Validasi Lintas Lingkungan:** Diuji pada `Python 3.14.5` (`scikit-learn 1.9.1`, Windows 11); kompatibilitas dengan versi Python/OS lain maupun portabilitas `.joblib` lintas versi belum diuji.
