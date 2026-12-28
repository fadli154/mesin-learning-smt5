# FINAL AUDIT REPORT — PERTEMUAN 04 (`Pertemuan_4_FINAL`)

- **Mahasiswa:** Fadli Hifziansyah (`241730042` — Kelas `5 INF B`)
- **Mata Kuliah:** Pembelajaran Mesin (*Machine Learning*)
- **Tanggal Audit & Dokumentasi Final:** 28 Desember 2026
- **Lingkungan Verifikasi:** Windows 11, Python `3.14.5`, `numpy 2.4.4`, `pandas 3.0.6`, `scikit-learn 1.9.1`, `scipy`, `matplotlib 3.10.9`, `openpyxl`
- **Status Akhir:** **FINAL — TERVERIFIKASI** (Dokumentasi 34 sel & referensi Cell tersinkronisasi, sumber data `Train n = 480` vs. `Train+Val n = 640` terpisah tegas, flowchart satu arah bebas panah balik dari Test, `0` error *fresh kernel*, `max_diff = 0,00e+00` pada *clean-room* ZIP)

---

## 1. Urutan Metodologi, Pemisahan Sumber Data, & Perlindungan Partisi Test
1. **Cell 16 (Dataset, Split, & Preprocessing):** Membangkitkan 800 observasi sintetis (`siapkan_data_p04_dari_p03()`, `SEED = 42`), mengekspor `dataset_regresi_ip_sem2_p04.xlsx`, melakukan pembagian berstrata `60/20/20` (`Train 480 / Val 160 / Test 160`), dan mendefinisikan `preprocessor`. **Partisi Test sudah dibentuk dan disimpan terpisah (`X_test`, `y_test`), tetapi tidak digunakan untuk *fitting*, *tuning hyperparameter*, atau pemilihan model.**
2. **Cell 17 (Tuning & Penguncian Model di Validation):** Mengevaluasi 6 konfigurasi Ridge dan 6 konfigurasi Lasso pada *Train* & *Validation*, memilih `best_alpha_ridge = 25.0` (`RMSE_val = 0,2059`) dan `best_alpha_lasso = 0.01` (`RMSE_val = 0,2034`) secara programatis berdasarkan `RMSE_val` terkecil (`MAE_val` dan `R²_val` sebagai pemeriksaan pendukung), melatih 4 model final terkunci pada **Train (`n = 480`)**, serta menampilkan `ringkasan_awal` khusus **metrik Validation saja**.
3. **Cell 18 (Audit Koefisien, VIF, & Stabilitas — Pemisahan Sumber Data Tegas):**
   - **A. Koefisien & *Intercept* Model Utama:** Diambil dari model yang di-`fit` pada **Train (`n = 480`)** (`tabel_koefisien_regresi_p04.xlsx`).
   - **B. *Variance Inflation Factor* (VIF):** Dihitung pada fitur numerik **Train (`n = 480`)**.
   - **C. Uji Stabilitas 50 Random Split:** Menggunakan **`df_train_val` (`n = 640`)**, tanpa menyertakan observasi Test.
4. **Cell 22 (Evaluasi Test Satu Kali):** **Evaluasi prediksi Test baru dilakukan pada Cell 22 setelah model final dikunci** (`hasil_regresi_p04.xlsx`), dilanjutkan visualisasi 4 panel (Cell 24) dan analisis kesalahan, segmentasi, serta uji heteroskedastisitas formal (Cell 27).

---

## 2. Hasil Aktual Model Final (`SEED = 42`, Train `480` / Val `160` / Test `160`)
| Model | MAE (Val) | RMSE (Val) | R² (Val) | MAE (Test) | RMSE (Test) | R² (Test) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `baseline_mean` (`DummyRegressor`, $\bar{y}_{\text{train}} = 2{,}0208$) | `0,3569` | `0,4644` | `-0,0018` | `0,3900` | `0,4647` | `-0,0092` |
| `linear` (OLS) | `0,1568` | `0,2070` | `0,8010` | `0,1592` | `0,1956` | `0,8212` |
| `ridge` ($\alpha = 25{,}0$, terpilih otomatis di Val) | `0,1562` | `0,2059` | `0,8030` | `0,1611` | `0,1988` | `0,8154` |
| `lasso` ($\alpha = 0{,}01$, terpilih otomatis di Val) | **`0,1535`** | **`0,2034`** | **`0,8078`** | `0,1607` | `0,1963` | `0,8199` |

- **Intercept ($\beta_0$, fit di Train `n = 480`):** OLS `1,7947` | Ridge(25.0) `1,8627` | Lasso(0.01) `1,8873`.
- **Koefisien `poin_mutu_sem1` (fit di Train `n = 480`, `SEED = 42`):** OLS `+0,0783` | Ridge(25.0) `+0,1373` | Lasso(0.01) `+0,0071`.
- **VIF (fitur numerik Train `n = 480`):** `VIF(poin_mutu_sem1) = 204,51`, `VIF(ip_sem1) = 176,43`, `VIF(sks_diambil_sem1) = 30,19`.
- **Seleksi Fitur Lasso(0.01):** Mengeliminasi **9 dari 17 fitur** menjadi `0,0000` (menyisakan 8 fitur aktif).

---

## 3. Uji Stabilitas Koefisien `poin_mutu_sem1` (50 Random Split Khusus `df_train_val`, `n = 640`)
Menggunakan `train_test_split(df_train_val, test_size=0.25, stratify=df_train_val["status_dropout"], random_state=s_chk)` untuk `s_chk = 0..49` dengan *preprocessing* identik (`clone(preprocessor)`), tanpa menyertakan observasi Test:

| Model | Split Negatif (`n` / `%`) | Mean Koef | SD Koef (`ddof=1`) | Min Koef | Max Koef |
| :--- | :---: | :---: | :---: | :---: | :---: |
| `OLS (LinearRegression)` | **`17 / 50` (`34,0%`)** | `+0,0281` | `0,0598` | `-0,1207` | `+0,1360` |
| `Ridge (alpha=10.0)` | **`0 / 50` (`0,0%`)** | `+0,1264` | `0,0079` | `+0,1071` | `+0,1390` |
| `Ridge (alpha=25.0)` | **`0 / 50` (`0,0%`)** | `+0,1315` | **`0,0051`** | `+0,1218` | `+0,1406` |

Pada `SEED = 42`, koefisien OLS aktual masih positif (`+0,0783`). Temuan pembalikan tanda OLS pada beberapa random split (`17/50`) konsisten dengan sensitivitas estimasi koefisien akibat multikolinearitas tinggi, sedangkan Ridge (`alpha = 10,0` maupun `alpha = 25,0`) tidak pernah berbalik negatif (`0/50`) dengan simpangan baku jauh lebih kecil (`0,0079` dan `0,0051`).

---

## 4. Evaluasi Segmen Mahasiswa Pekerja, Status UKT, & 4 Kombinasi Saling Eksklusif (Lasso `alpha=0.01`, Test `n = 160`)
Verifikasi eksak $\text{RMSE}^2 = \text{Var}_{\text{pop}}(e) + \bar{e}^2$ lulus (`selisih < 1e-12`). Ambang outlier global $|e| > 2\sigma_{\text{pop}} = 0{,}3897$ (`6` outlier [`3,75%`]: `4` *over-predicted*, `2` *under-predicted*).

### A. Status Pekerjaan Menyeluruh (`n = 160`)
| Kelompok | `n` | MAE | RMSE | R² | Mean Res ($\bar{e}$) | Kuadrat Bias ($\bar{e}^2$) | Var Pop Res | SD Pop Res | SD Sampel Res | Outlier (`n` / `%`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A. Mahasiswa Pekerja** (`bekerja == 1`) | 28 | `0,1510` | `0,1877` | `0,7605` | `-0,0500` | `0,0025` | `0,0327` | `0,1809` | `0,1842` | `1` (`3,57%`) |
| **B. Tidak Bekerja** (`bekerja == 0`) | 132 | `0,1628` | `0,1981` | `0,7739` | `+0,0396` | `0,0016` | `0,0377` | `0,1941` | `0,1948` | `5` (`3,79%`) |

### B. Status UKT Terpisah (`n = 160`)
| Kelompok | `n` | MAE | RMSE | R² | Mean Res | Var Pop Res | SD Sampel Res | Outlier (`n` / `%`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A. UKT Lunas** (`ukt_lunas == 1`) | 139 | `0,1563` | `0,1915` | `0,8231` | `+0,0391` | `0,0352` | `0,1882` | `5` (`3,60%`) |
| **B. UKT Belum Lunas** (`ukt_lunas == 0`) | 21 | `0,1904` | `0,2252` | `0,7614` | `-0,0763` | `0,0449` | `0,2171` | `1` (`4,76%`) |

### C. Evaluasi 4 Kombinasi Saling Eksklusif (`Segmen_Kombinasi_Eksklusif`, `n = 160` — Menjawab Komentar Dosen)
| Kategori Kombinasi Saling Eksklusif | `n` | MAE | RMSE | R² | Mean Res | SD Sampel Res | Outlier (`n` / `%`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Reguler** (`Tidak Bekerja & UKT Lunas`) | 115 | `0,1571` | `0,1926` | `0,7819` | `+0,0571` | `0,1847` | `4` (`3,48%`) |
| **Pekerja & UKT Lunas** | 24 | `0,1521` | `0,1866` | `0,7660` | `-0,0473` | `0,1844` | `1` (`4,17%`) |
| **Tidak Bekerja & UKT Belum Lunas** | 17 | `0,2012` | `0,2320` | `0,6753` | `-0,0787` | `0,2249` | `1` (`5,88%`) |
| **Pekerja & UKT Belum Lunas** | 4 | `0,1442` | `0,1941` | `0,1516`* | `-0,0661` | `0,2108` | `0` (`0,00%`) |

**Perbandingan Khusus Sesama UKT Lunas (Terpisah dari Analisis Pekerjaan Menyeluruh `n = 28` vs. `n = 132`):**
- Membandingkan **Pekerja & UKT Lunas** (`n = 24`, `RMSE = 0,1866`) terhadap **Reguler / Tidak Bekerja & UKT Lunas** (`n = 115`, `RMSE = 0,1926`), RMSE kelompok pekerja lebih rendah sebesar **`0,0060`**.
- Ukuran sampel kedua kelompok berbeda cukup jauh (`n = 24` vs. `n = 115`), sehingga selisih kecil tersebut **tidak membuktikan** keunggulan universal ataupun keadilan model.
- Kelompok **Pekerja & UKT Belum Lunas** (`n = 4`, `RMSE = 0,1941`) **tidak boleh digeneralisasi** karena ukuran sampelnya sangat kecil (`n = 4`).
- Seluruh uji formal heteroskedastisitas gagal menolak $H_0$ ($p > 0{,}05$): **Breusch-Pagan** (`LM = 20,5766, df = 17, p = 0,2458`), **Levene Pekerjaan** (`F = 0,3005, p = 0,5843`), dan **Levene UKT** (`F = 0,8286, p = 0,3641`).

---

## 5. Sinkronisasi Dokumentasi, Visualisasi, & Verifikasi Clean-Room ZIP
- **Cell 01 & Cell 12:** Alur 11 langkah dan peta 34 sel (`Cell 00–33`) selaras 100% dengan isi aktual; seluruh referensi lama (`Sel Kode #3/#4/#5`, `Sel Visualisasi #1`) diganti menjadi nomor Cell aktual (`Cell 16`, `Cell 17`, `Cell 18`, `Cell 22`, `Cell 24`).
- **Visualisasi (`flowchart_monokrom_alur_p04.png` & `plot_regresi_dan_residual_p04.png`):** Keduanya diregenerasi langsung dari eksekusi notebook dan diperiksa secara visual (tanpa teks terpotong, tanpa panah balik dari Test ke tuning).
- **Verifikasi Clean-Room ZIP:** Ekstraksi `Pertemuan_4_FINAL.zip` ke direktori sementara bersih, eksekusi *fresh kernel* (`0` error), dan perbandingan seluruh 8 sheet dari 5 workbook Excel (`max_diff = 0,00e+00`).

---

## 6. Daftar 11 File Final (`Pertemuan_4_FINAL/` & `Pertemuan_4_FINAL.zip`)
1. `241730042_Fadli_Hifziansyah_Tugas_P04.ipynb`
2. `README.md`
3. `requirements.txt`
4. `FINAL_AUDIT_P04.md`
5. `001_dataset/dataset_regresi_ip_sem2_p04.xlsx`
6. `002_eksperimen_dan_tabel/hasil_regresi_p04.xlsx`
7. `002_eksperimen_dan_tabel/tabel_koefisien_regresi_p04.xlsx`
8. `002_eksperimen_dan_tabel/tabel_tuning_ridge_lasso_p04.xlsx`
9. `002_eksperimen_dan_tabel/tabel_analisis_kesalahan_p04.xlsx`
10. `003_visualisasi_dan_flowchart/flowchart_monokrom_alur_p04.png`
11. `003_visualisasi_dan_flowchart/plot_regresi_dan_residual_p04.png`

---

## 7. Keterbatasan Terbuka
1. Dataset terdiri dari 800 observasi sintetis (`siapkan_data_p04_dari_p03()`), bukan data empiris SIAKAD sungguhan.
2. Ukuran sampel beberapa subkelompok di Test (`Pekerja n = 28`, `Pekerja & UKT Lunas n = 24`, `UKT Belum Lunas n = 21`, `Pekerja & UKT Belum Lunas n = 4`) relatif kecil sehingga daya uji statistik terbatas.
3. Koefisien regresi merepresentasikan asosiasi linier pada simulasi, bukan bukti hubungan kausal.
