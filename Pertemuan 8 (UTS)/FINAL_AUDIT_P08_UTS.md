# FINAL AUDIT REPORT — PERTEMUAN 08 (UTS)

- **Mahasiswa:** Fadli Hifziansyah (`241730042` — Kelas `5 INF B`)
- **Mata Kuliah:** Pembelajaran Mesin (*Machine Learning*)
- **Tanggal Audit & Micro-Patch Final:** 29 Desember 2026
- **Lingkungan Verifikasi:** Windows 11, Python `3.14.5`, `numpy 2.4.4`, `pandas 3.0.6`, `scikit-learn 1.9.1`, `matplotlib 3.10.9`, `openpyxl`
- **Status Akhir:** **FINAL — TERVERIFIKASI** (`0` string lama/terlarang di seluruh 34 sel termasuk Kajian Teori, `model_terpilih` dikunci eksplisit dari Validation sebelum Test, catatan keterbatasan AUC/Top-30% DPA biner lengkap, 5 workbook Excel terformat rapi & float murni, `0` error *fresh kernel* & *clean-room* ZIP)

---

## 1. Transparansi Data Simulasi (`812` → `800` Profil Sintetis)
- Dataset awal dibangkitkan sebanyak **812 baris sintetis** oleh `bangkitkan_dataset_uts_p08(n_samples=800, seed=42)`. Setelah `12` duplikat sintetis dihapus, diperoleh tepat **`800` profil unik** (`800 × 15`, `dataset_uts_end_to_end_800_mahasiswa_p08.xlsx`, `MHS25_0001`: `SNBT`, `skor_seleksi_masuk = 63,49`) yang dibagi menjadi `Train = 480`, `Validation = 160`, dan `Test = 160`.
- Target `status_dropout` (`230` label positif sintetis / `28,75%`) dibangkitkan melalui persamaan probabilitas logistik dan `rng.binomial`.
- Skenario masalah *dropout* bersifat **hipotetis** (tidak menggambarkan angka aktual Prodi Informatika), dataset **bukan data SIAKAD sungguhan**, dan UCI `#697` (`DOI: 10.24432/C5MC89`) hanya menjadi referensi skema/konteks variabel.

---

## 2. Pemilihan Model Eksplisit pada Validation (5 Kandidat, `n = 160`)
Pada Cell 18, pemilihan `model_terpilih` dilakukan secara programatis dan terverifikasi (`assert`) berdasarkan hasil **Validation** sebelum kode evaluasi *Test* dijalankan (kriteria utama: F1 tertinggi; pendukung: PR-AUC & ROC-AUC; konsekuensi kesalahan: Recall & FP):

| Model (Validation `n = 160`) | Recall | F1 | PR-AUC | ROC-AUC | CM `(TN,FP,FN,TP)` |
| :--- | :---: | :---: | :---: | :---: | :---: |
| 1. Baseline Dummy (Stratified) | `0,2609` | `0,2609` | `0,2806` | `0,4813` | `(80, 34, 34, 12)` |
| 2. Baseline Heuristik Akademik DPA | `0,8913` | `0,5985` | `0,4328` | `0,7264` | `(64, 50, 5, 41)` |
| 3. KNN Terstandar (`k=9`, Distance) | `0,3261` | `0,4000` | `0,5501` | `0,7803` | `(100, 14, 31, 15)` |
| 4. Pruned Decision Tree (`max_depth=4`) | `0,6304` | `0,5631` | `0,5699` | `0,7824` | `(86, 28, 17, 29)` |
| **5. Logistic Regression Balanced (`thr=0.40` pra-ditetapkan)** | `0,8478` | **`0,6610`** | **`0,7225`** | **`0,8358`** | `(81, 33, 7, 39)` |

*Dummy Stratified*, *KNN*, dan *Decision Tree* dievaluasi **hanya pada Validation** dan tidak dievaluasi pada Test final.

---

## 3. Evaluasi Test Satu Kali (`n = 160` — Logistic Regression Final & Pembanding Manual DPA)
| Model (Test `n = 160`) | Accuracy | Precision | Recall | F1 | PR-AUC | ROC-AUC | CM `(TN,FP,FN,TP)` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Baseline Heuristik Akademik DPA** | `0,6438` | `0,4321` | `0,7609` | `0,5512` | `0,3975`* | `0,6787`* | `(68, 46, 11, 35)` |
| **Logistic Regression Balanced (`thr=0.40`)** | **`0,7625`** | **`0,5571`** | **`0,8478`** | **`0,6724`** | **`0,5978`** | **`0,8316`** | **`(83, 31, 7, 39)`** |

- **Recall Test `0,8478` (`39/46`):** Sedikit di bawah target acuan `0,85`, meningkat `+8,69` poin persentase dibanding Heuristik DPA (`0,7609`) dengan penurunan FP dari `46` ke `31`.
- **Catatan Interpretasi PR-AUC, ROC-AUC, & Top-30% Heuristik DPA (`*`):** Aturan manual DPA hanya menghasilkan skor biner `{0, 1}` (`81` profil seri di skor `1` pada Test), sehingga (a) PR-AUC (`0,3975`) dan ROC-AUC (`0,6787`) DPA memiliki resolusi terbatas dan tidak setara dengan ranking probabilitas kontinu Logistic Regression, dan (b) Top-30% hanya dilaporkan untuk Logistic Regression (`58,70%`). Perbandingan manfaat manual DPA difokuskan pada **Recall, Precision, F1, dan Confusion Matrix**.

---

## 4. Analisis Kesalahan Aktual (Cell 27, Test `n = 160`)
- **False Positive (`n = 31`):** `Tidak bekerja & UKT lunas = 17`, `Pekerja & UKT lunas = 8`, `Tidak bekerja & UKT belum lunas = 5`, `Pekerja & UKT belum lunas = 1`.
- **False Negative (`n = 7`):** Seluruhnya tidak bekerja (`7/7`) & UKT lunas (`7/7`), rata-rata `ip_sem1 = 2,59`.
- **Missing Values (`MCAR`):** `9` profil Test memiliki minimal 1 fitur kosong (dibangkitkan acak → **MCAR**); hanya `1` dari `9` salah diklasifikasikan (`add_indicator=True` dicatat semata sebagai eksperimen lanjutan).
- **Intervensi Lanjutan (Cell 12):** Usulan ambang `>= 0,65` / konseling wajib telah dihapus dan diganti menjadi hipotesis penelitian lanjutan berbasis data empiris berizin dengan pendekatan suportif, sukarela, dan *human-in-the-loop*.

---

## 5. Verifikasi Konsistensi Global & Clean-Room ZIP
- **Audit String Lama (34 sel):** `0` kemunculan `0,3111`, `0,3043`, `0,5625`, `hampir 87%`, `6 FN`, `37 FP`, `dropout asli`, `konseling wajib DPA`, `45,65%`, `39,13%`, `0,8696`, `0,7826`, maupun klaim seluruh model diuji pada Test.
- **Clean-Room ZIP (`Pertemuan_8_UTS_FINAL.zip`, 11 berkas):** Ekstraksi ke direktori sementara bersih, eksekusi *fresh kernel* (`0` error), dan kesamaan numerik seluruh 5 workbook Excel (`max_diff = 0,00e+00`).

---

## 6. Daftar 11 File Final (`Pertemuan 8 (UTS)/` & `Pertemuan_8_UTS_FINAL.zip`)
1. `241730042_Fadli Hifziansyah_UTS_Pembelajaran_Mesin.ipynb`
2. `README.md`
3. `requirements.txt`
4. `FINAL_AUDIT_P08_UTS.md`
5. `001_dataset/dataset_uts_end_to_end_800_mahasiswa_p08.xlsx`
6. `001_dataset/tabel_audit_dataset_uts_p08.xlsx`
7. `002_eksperimen_dan_tabel/tabel_evaluasi_model_uts_p08.xlsx`
8. `002_eksperimen_dan_tabel/ringkasan_uts_p08.xlsx`
9. `002_eksperimen_dan_tabel/tabel_analisis_kesalahan_uts_p08.xlsx`
10. `003_visualisasi_dan_flowchart/flowchart_monokrom_alur_p08.png`
11. `003_visualisasi_dan_flowchart/plot_evaluasi_komprehensif_uts_p08.png`
