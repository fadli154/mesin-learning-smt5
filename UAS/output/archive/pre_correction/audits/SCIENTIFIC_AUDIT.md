# Audit Kualitas Ilmiah dan Metodologi (`SCIENTIFIC_AUDIT.md`)

**Naskah:** `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` (dan `.pdf` / `.md`)  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **LULUS (*VERIFIED*)**

---

## 1. Pemeriksaan Validitas Metodologi & Keterlacakan Bukti

| Aspek Pemeriksaan | Status | Bukti & Evaluasi Kritis |
|---|:---:|---|
| **Kejelasan Tujuan & Pertanyaan Riset** | **PASS** | Tiga tujuan terukur dirumuskan pada paragraf akhir `1. Pendahuluan` dan dijawab langsung pada `3. Hasil dan Pembahasan` serta `4. Kesimpulan`. |
| **Kesesuaian Judul dengan Eksperimen** | **PASS** | Istilah *Regresi Logistik*, *Ansambel Pohon*, dan *Multilayer Perceptron* didukung penuh oleh eksperimen nyata (`LogisticRegression`, `DecisionTree`, `RandomForest`, `GradientBoosting`, dan `MLPClassifier`) pada protokol terkunci yang identik (`UAS/output/experiments/01_uas_cv_all_models_summary.csv`). |
| **Pencegahan *Temporal Data Leakage*** | **PASS** | Seluruh `6` kolom Semester Kedua serta `2` kolom pembayaran tanpa cap waktu (`Debtor`, `Tuition fees up to date`) dikeluarkan sebelum pemodelan, menyisakan `28` fitur sah akhir Semester Pertama (`Tabel 1`). |
| **Pencegahan *Preprocessing & Selection Leakage*** | **PASS** | Seluruh imputasi, standarisasi, dan *one-hot encoding* berada di dalam `Pipeline(ColumnTransformer)` dan penyetelan *hyperparameter* model berbasis pohon menggunakan *Nested Cross-Validation* (`outer 5-fold`, `inner 3-fold`). |
| **Kejujuran Pelaporan Keterbatasan** | **PASS** | Naskah melaporkan secara eksplisit: (1) pemakaian ulang partisi *Test Set* (`n = 885`) dari tahap pengembangan linear terdahulu; (2) penyensoran kanan (*right-censoring*) kelas `Enrolled` (`65,79%–83,33%` positif palsu lintas algoritma); (3) *fit preprocessing* lipatan latih luar sebelum pemisahan `10%` validasi internal `MLPClassifier`; (4) lebarnya selang kepercayaan Wilson 95% pada subkelompok kecil (`Beasiswa = 1`, `n_pos = 19`; `Internasional = 1`, `n = 24`); dan (5) spesifikasi waktu komputasi terhadap perangkat uji serta keterbatasan konteks institusi Portugal. |
| **Tidak Ada Klaim Kausal atau Bombastis** | **PASS** | Selisih `+0,0008 ± 0,0133` antara `GradientBoosting` dan `LogisticRegression (C = 0,3)` pada validasi silang tidak diklaim signifikan; analisis tanpa `Enrolled` diposisikan murni eksploratif non-kausal; model dibatasi hanya sebagai alat bantu skrining pendampingan akademik suportif dengan tinjauan manusia. |

---

## 2. Rekonsiliasi Silang Angka Utama Lintas Bagian Naskah

Seluruh angka pada *Abstrak*, *Abstract*, *Pendahuluan*, *Metode*, *Hasil dan Pembahasan*, *Kesimpulan*, serta `Tabel 1`–`Tabel 7` dan `Gambar 1`–`Gambar 4` telah dicocokkan langsung terhadap artefak CSV/JSON:
- Ukuran data: `N = 4.424` (`Graduate = 2.209 [49,93%]`, `Dropout = 1.421 [32,12%]`, `Enrolled = 794 [17,95%]`), `0` nilai hilang, `0` duplikat.
- Partisi: *Development Set* `n = 3.539` (`1.137` positif / `32,13%`), *Test Set* `n = 885` (`284` positif / `32,09%`).
- `5-Fold CV AP`: `Dummy 0,3213 ± 0,0007`; `LogReg C=1,0 0,8220 ± 0,0233`; `LogReg C=0,3 0,8219 ± 0,0218` (`ROC-AUC 0,8792 ± 0,0156`, `F1 0,7137 ± 0,0191`, `Brier 0,1198 ± 0,0069`); `DT default 0,5164 ± 0,0213`; `DT Nested-CV 0,7492 ± 0,0232`; `RF default 0,8075 ± 0,0085`; `RF Nested-CV 0,8145 ± 0,0107`; `GB default 0,8200 ± 0,0229`; `GB Nested-CV 0,8226 ± 0,0229`; `MLP 0,7939 ± 0,0127`.
- *Test Set* (`n = 885`, `@0,50`): `LogReg C=0,3` `AP = 0,8328`, `ROC-AUC = 0,8938`, `Precision = 0,8257`, `Recall = 0,6338`, `Specificity = 0,9368`, `F1 = 0,7171`, `Accuracy = 0,8395`, `Balanced Accuracy = 0,7853`, `Brier = 0,1161` (`TP = 180, FP = 38 [25 Enrolled], TN = 563, FN = 104`); `MLP AP = 0,8237`; `GB AP = 0,8212`; `RF AP = 0,7926`; `DT AP = 0,7630`.

---

## 3. Koreksi Setelah Pembacaan Ulang PDF Final (2026-12-12)

| Temuan | Bukti | Tindakan |
|---|---|---|
| Subbab 3.2 menyebut Regresi Logistik tertinggi "pada seluruh metrik utama" di *Test Set* | `tables/tabel04_evaluasi_test_set_lintas_keluarga.csv`: MLP *Precision* 0,8500 dan *Specificity* 0,9501, lebih tinggi daripada Regresi Logistik (0,8257 dan 0,9368) | Kalimat dikoreksi: Regresi Logistik tertinggi pada AP, ROC-AUC, Recall, F1, dan Brier; MLP tertinggi pada Precision dan Specificity. CLM-12 di matriks klaim ikut diperbarui. |
| Kasus #801 ditulis "membuktikan" putus studi dipicu faktor non-akademik | Dataset tidak memuat penyebab putus studi | Diganti: kasus menunjukkan sebagian putus studi tidak meninggalkan jejak pada fitur Semester Pertama; penyebabnya tidak dapat ditelusuri dari data. |
| Kesimpulan memakai "membuktikan" untuk temuan observasional | Desain penelitian prediktif, bukan kausal | Diganti "menunjukkan". |
| "Waktu komputasi seperdua puluh lima" | 0,1374 / 3,4140 ≈ 1/24,8; 0,1374 / 3,2274 ≈ 1/23,5 | Diganti "waktu fit sekitar seperdua puluh empat ansambel pohon". |

## 4. Risiko Sisa yang Perlu Diketahui Penulis

- **Klaim kesenjangan penelitian** di akhir Pendahuluan adalah interpretasi atas 25 rujukan yang diperiksa, bukan hasil tinjauan sistematis. Reviewer bisa saja menunjukkan studi lain yang sudah menggabungkan ketiga aspek tersebut.
- **Selisih Gradient Boosting dan Regresi Logistik** (+0,0008 ± 0,0133) tidak diuji dengan uji statistik formal. Naskah hanya menyebutnya "praktis setara" berdasarkan perbandingan per lipatan, dan tidak mengklaim signifikansi.
- **Test Set** pernah dipakai pada P11–P12. Hal ini sudah diungkapkan di naskah, tetapi tetap membatasi kekuatan klaim generalisasi.
