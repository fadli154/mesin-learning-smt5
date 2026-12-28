# FINAL AUDIT REPORT — PERTEMUAN 04 (`Pertemuan_4_FINAL`)

- **Mahasiswa:** Fadli Hifziansyah (`241730042` — Kelas `5 INF B`)
- **Mata Kuliah:** Pembelajaran Mesin (*Machine Learning*)
- **Tanggal Audit & Finalisasi:** 28 Desember 2026
- **Lingkungan Verifikasi:** Windows 11, Python `3.14.5`, `numpy 2.4.4`, `pandas 3.0.6`, `scikit-learn 1.9.1`, `scipy`, `matplotlib 3.10.9`, `openpyxl`
- **Status Akhir:** **FINAL — TERVERIFIKASI** (Fresh-kernel `11,04` detik, `0` error, `0` angka lama tersisa, 5 file Excel float murni, 2 PNG diregenerasi, ZIP final tervalidasi)

---

## 1. Ringkasan Hasil Audit
Audit teknis menyeluruh terhadap proyek Pertemuan 4 mengidentifikasi tujuh ketidaksesuaian pada versi sebelumnya:
1. **Angka narasi tidak sinkron dengan eksekusi aktual:** Sejumlah angka lama (`r = 0,9233`, OLS `poin_mutu_sem1 = -0,0713`, Baseline `MAE = 0,3857`, Ridge `MAE = 0,1698`, `R² = 0,7983`, `4` outlier `|e| > 0,427`) masih tertinggal di teks dan flowchart.
2. **Perbedaan tanda koefisien OLS `poin_mutu_sem1`:** Eksekusi aktual `SEED = 42` menghasilkan `+0,0783` (positif), berbeda dari catatan terdahulu (`-0,0713`), sehingga memerlukan investigasi penyebab secara empiris tanpa memaksakan hasil negatif.
3. **Pencampuran variabel segmentasi:** Versi lama menggabungkan `bekerja_paruh_waktu == 1` dan `status_ukt_lunas == 0` ke dalam satu segmen gabungan.
4. **Klaim heteroskedastisitas belum diuji formal:** Perbedaan RMSE subkelompok sebelumnya disamakan dengan bukti pelanggaran homoskedastisitas tanpa pengujian formal.
5. **Ketidaksinkronan Panel A visualisasi:** Panel A menggunakan prediksi **Lasso ($\alpha = 0{,}005$)**, sedangkan narasi sebelumnya belum menyebutkan model pada Panel A secara tegas.
6. **Kerusakan angka 10.000× di file Excel lama:** Nilai desimal seperti `0,3857` dan `-0,0713` sebelumnya tersimpan sebagai `3857` dan `-713`.
7. **Kejelasan batas data simulasi:** Perlu penegasan konsisten di seluruh bagian (termasuk `README.md`) bahwa 800 observasi merupakan data sintetis dari `siapkan_data_p04_dari_p03()`, bukan data SIAKAD sungguhan.

---

## 2. Perubahan yang Dilakukan
1. **Isolasi Output Final:** Membuat folder baru `Pertemuan_4_FINAL/` sehingga folder sumber `Pertemuan 4/` tetap utuh.
2. **Transparansi Data Simulasi:** Menyelaraskan Cell 01, 02, 09, 14, 29, 31, dan `README.md` untuk menegaskan asal-usul 800 data sintetis (`siapkan_data_p04_dari_p03()`), status non-SIAKAD, dan peran UCI `#697` (`DOI: 10.24432/C5MC89`) sebagai referensi skema/konteks semata.
3. **Investigasi Empiris Multikolinearitas & Stabilitas OLS (Cell 17 & 20):** Menambahkan perhitungan VIF (`ip_sem1`, `poin_mutu_sem1`, `sks_diambil_sem1`) serta uji sensitivitas 50 split acak menggunakan `clone(preprocessor)` untuk menjelaskan secara objektif mengapa tanda koefisien OLS `poin_mutu_sem1` dapat berbeda antar-versi/lingkungan.
4. **Segmentasi Terpisah & Saling Eksklusif + Uji Heteroskedastisitas Formal (Cell 27):** Memisahkan evaluasi partisi Test ($n = 160$, prediksi Lasso $\alpha = 0{,}005$, $e = y_{\text{true}} - y_{\text{pred}}$) ke dalam:
   - Segmentasi Status Pekerjaan (`bekerja == 1` vs. `bekerja == 0`, total `n = 160`).
   - Segmentasi Status UKT (`ukt_lunas == 1` vs. `ukt_lunas == 0`, total `n = 160`).
   - Segmentasi Kombinasi Saling Eksklusif (4 sel, total `n = 160`).
   - Verifikasi otomatis identitas eksak $\text{RMSE}^2 = \text{Var}_{\text{pop}}(e) + \bar{e}^2$ (`selisih < 1e-12`).
   - Pengujian formal **Breusch-Pagan** dan **Levene**.
5. **Sinkronisasi Visualisasi, Flowchart, & 5 File Excel Float Murni:** Mengaktifkan ekspor otomatis 5 file Excel (`float` desimal asli, termasuk 4 sheet pada `tabel_analisis_kesalahan_p04.xlsx`) dan 2 file PNG langsung dari eksekusi notebook.

---

## 3. Hasil OLS, Ridge, dan Lasso (`SEED = 42`, Train `n = 480`, Val `n = 160`, Test `n = 160`)

### A. Kinerja Prediktif
| Model | MAE (Val) | RMSE (Val) | R² (Val) | MAE (Test) | RMSE (Test) | R² (Test) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `baseline_mean` (`DummyRegressor`, $\bar{y}_{\text{train}} = 2{,}0208$) | `0,3569` | `0,4644` | `-0,0018` | `0,3900` | `0,4647` | `-0,0092` |
| `linear` (OLS) | `0,1568` | `0,2070` | `0,8010` | `0,1592` | `0,1956` | `0,8212` |
| `ridge` ($\alpha = 10{,}0$) | `0,1564` | `0,2061` | `0,8026` | `0,1591` | `0,1965` | `0,8196` |
| `lasso` ($\alpha = 0{,}005$) | **`0,1541`** | **`0,2040`** | **`0,8068`** | **`0,1586`** | **`0,1936`** | **`0,8248`** |

### B. Audit Multikolinearitas, Intercept, & Investigasi Perbedaan OLS
- **Korelasi Pearson `ip_sem1` vs. `poin_mutu_sem1` (Train):** `r = 0,9227`
- **VIF (Train):** `VIF(poin_mutu_sem1) = 204,51` ($R^2_{\text{aux}} = 0{,}9951$), `VIF(ip_sem1) = 176,43` ($R^2_{\text{aux}} = 0{,}9943$), `VIF(sks_diambil_sem1) = 30,19` ($R^2_{\text{aux}} = 0{,}9669$).
- **Intercept ($\beta_0$):** OLS `1,7947` | Ridge `1,8299` | Lasso `1,8652`.
- **Koefisien Fitur Kunci:**
  - `ip_sem1`: OLS `+0,2416` | Ridge `+0,1845` | Lasso `+0,3141`
  - `poin_mutu_sem1`: OLS **`+0,0783`** | Ridge `+0,1357` | Lasso `+0,0015`
  - `sks_diambil_sem1`: OLS `-0,0346` | Ridge `-0,0554` | Lasso `0,0000` *(dieliminasi)*
  - `status_ukt_lunas_1`: OLS `+0,2470` | Ridge `+0,2178` | Lasso `+0,2141`
  - `bekerja_paruh_waktu_1`: OLS `-0,1585` | Ridge `-0,1440` | Lasso `-0,1364`
- **Mengapa OLS Versi Lama (`-0,0713`) dan Versi Terbaru (`+0,0783`) Berbeda?** Karena `VIF(poin_mutu_sem1) = 204,51` (multikolinearitas ekstrem), estimasi OLS sangat sensitif terhadap variasi sampel/lingkungan pustaka. Pengujian pada **50 split acak (`random_state = 0..49`)** atas dataset yang sama menunjukkan koefisien `poin_mutu_sem1` pada OLS **berbalik negatif pada 18/50 split (36%)** (mis. seed 1: `-0,0351`, seed 4: `-0,0553`, seed 7: `-0,0662`). Pada eksekusi aktual `SEED = 42` saat ini, nilainya tetap positif (`+0,0783`), namun pembagian bobot OLS tetap timpang dan distabilkan oleh Ridge (norma $L_2$: `0,4200` → `0,3801`) maupun Lasso (mengenolkan 4 fitur redundan dan menyusutkan `poin_mutu_sem1` ke `+0,0015`).

---

## 4. Hasil Evaluasi Mahasiswa Pekerja dan Tidak Bekerja (Prediksi Lasso, Test `n = 160`)
*Ambang outlier global konsisten:* $|e| > 2\sigma_{\text{pop}} = 0{,}3847$. Identitas $\text{RMSE}^2 = \text{Var}_{\text{pop}}(e) + \bar{e}^2$ terverifikasi eksak (`selisih < 1e-12`).

| Kelompok Status Pekerjaan | `n` | MAE | RMSE | R² | Mean Res ($\bar{e}$) | Var Pop Res | SD Pop Res | SD Sampel Res | SD Target | Outlier (`n` / `%`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A. Mahasiswa Pekerja** (`bekerja_paruh_waktu == 1`) | 28 | `0,1456` | `0,1802` | `0,7793` | `-0,0351` | `0,0312` | `0,1767` | `0,1800` | `0,3906` | `1` (`3,57%`) |
| **B. Mahasiswa Tidak Bekerja** (`bekerja_paruh_waktu == 0`) | 132 | `0,1613` | `0,1964` | `0,7778` | `+0,0342` | `0,0374` | `0,1934` | `0,1941` | `0,4181` | `5` (`3,79%`) |

**Interpretasi Objektif:**
- Kelompok pekerja memang menunjukkan dispersi residual populasi sedikit lebih rendah (`SD_pop = 0,1767` vs. `0,1934`), namun terdapat bias prediksi berlawanan arah (rata-rata residual pekerja `-0,0351` [sedikit *over-prediction*] vs. tidak bekerja `+0,0342` [sedikit *under-prediction*]).
- Variasi target `ip_sem2` kelompok pekerja lebih sempit (`SD = 0,3906` vs. `0,4181`), persentase outlier hampir identik (`3,57%` vs. `3,79%`), dan ukuran sampel pekerja kecil (`n = 28`).
- Uji **Levene** (`F = 0,4794`, `p = 0,4897 > 0,05`) menyatakan perbedaan varians residual **tidak signifikan secara statistik**. Oleh karena itu, RMSE pekerja yang lebih rendah **bukan bukti** bahwa model lebih adil atau lebih akurat secara universal.

---

## 5. Hasil Evaluasi Berdasarkan Status UKT & Kombinasi Saling Eksklusif (Prediksi Lasso, Test `n = 160`)

### A. Segmentasi Status UKT (Terpisah dari Status Pekerjaan)
| Kelompok Status UKT | `n` | MAE | RMSE | R² | Mean Res ($\bar{e}$) | Var Pop Res | SD Pop Res | SD Sampel Res | SD Target | Outlier (`n` / `%`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **A. UKT Lunas** (`status_ukt_lunas == 1`) | 139 | `0,1552` | `0,1899` | `0,8261` | `+0,0334` | `0,0349` | `0,1869` | `0,1876` | `0,4571` | `5` (`3,60%`) |
| **B. UKT Belum Lunas** (`status_ukt_lunas == 0`) | 21 | `0,1807` | `0,2167` | `0,7792` | `-0,0530` | `0,0441` | `0,2101` | `0,2153` | `0,4725` | `1` (`4,76%`) |

### B. Segmentasi Kombinasi Saling Eksklusif (4 Kelompok, Total `n = 160`)
| Kategori Kombinasi Saling Eksklusif | `n` | MAE | RMSE | R² | Mean Res | SD Sampel Res | Outlier (`n` / `%`) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| Reguler (`Tidak Bekerja & UKT Lunas`) | 115 | `0,1568` | `0,1918` | `0,7836` | `+0,0480` | `0,1865` | `4` (`3,48%`) |
| Pekerja & UKT Lunas | 24 | `0,1479` | `0,1806` | `0,7807` | `-0,0365` | `0,1807` | `1` (`4,17%`) |
| Tidak Bekerja & UKT Belum Lunas | 17 | `0,1922` | `0,2249` | `0,6947` | `-0,0592` | `0,2237` | `1` (`5,88%`) |
| Pekerja & UKT Belum Lunas | 4 | `0,1317` | `0,1775` | `0,2909`* | `-0,0267` | `0,2026` | `0` (`0,00%`) |

*\*Catatan: Pada sel `Pekerja & UKT Belum Lunas` (`n = 4`), ukuran sampel terlalu kecil sehingga nilai $R^2$ tidak stabil dan hanya dilaporkan sebagai pelengkap deskriptif.*

---

## 6. Analisis Residual & Uji Heteroskedastisitas Formal (Test `n = 160`, Model Lasso $\alpha = 0{,}005$)
- **Distribusi Global Residual ($e = y_{\text{true}} - y_{\text{pred}}$):** Mean = `+0,0221`, SD populasi = `0,1924`, batas outlier $\pm 2\sigma_{\text{pop}} = \pm 0{,}3847$.
- **Outlier Global:** **`6` kasus (`3,75%`)** — terdiri atas **4 *over-predicted*** (`MHS25_0577` `e = -0,48`, `MHS25_0511` `e = -0,45`, `MHS25_0147` `e = -0,44`, `MHS25_0084` `e = -0,40`) dan **2 *under-predicted*** (`MHS25_0590` `e = +0,42`, `MHS25_0544` `e = +0,40`).
- **Uji Heteroskedastisitas Formal ($H_0$: homoskedastisitas / varians residual seragam, $\alpha = 0{,}05$):**
  - **Breusch-Pagan (17 fitur):** `LM = 22,3619`, `df = 17`, **`p = 0,1712`** → Gagal menolak $H_0$.
  - **Levene (Status Pekerjaan):** `F = 0,4794`, **`p = 0,4897`** → Gagal menolak $H_0$.
  - **Levene (Status UKT):** `F = 0,7489`, **`p = 0,3881`** → Gagal menolak $H_0$.

---

## 7. Hasil Pengujian Reproduksibilitas
- **Fresh-Kernel Execution (`nbclient`):** Seluruh 34 sel dieksekusi dari awal di direktori bersih `Pertemuan_4_FINAL/` dalam **`11,04` detik** dengan **`0` error** dan seluruh output tersimpan.
- **Pemindaian Konsistensi Angka:** `0` angka lama tersisa di seluruh sel notebook.
- **Verifikasi 5 File Excel:** Seluruh kolom metrik, koefisien, tuning, dan segmentasi terbaca ulang via `pandas.read_excel()` sebagai tipe numerik `float` murni (tidak ada pengalian 10.000) dan 100% identik dengan output notebook.
- **Verifikasi Arsip ZIP:** `Pertemuan_4_FINAL.zip` diuji dengan `zipfile.ZipFile.testzip()` (`None` / bebas korupsi), tanpa cache Python maupun file duplikat.

---

## 8. Daftar File Final (`Pertemuan_4_FINAL/`)
1. `241730042_Fadli_Hifziansyah_Tugas_P04.ipynb`
2. `README.md`
3. `requirements.txt`
4. `FINAL_AUDIT_P04.md`
5. `001_dataset/dataset_regresi_ip_sem2_p04.xlsx`
6. `002_eksperimen_dan_tabel/hasil_regresi_p04.xlsx`
7. `002_eksperimen_dan_tabel/tabel_koefisien_regresi_p04.xlsx`
8. `002_eksperimen_dan_tabel/tabel_tuning_ridge_lasso_p04.xlsx`
9. `002_eksperimen_dan_tabel/tabel_analisis_kesalahan_p04.xlsx` (4 sheet: `Analisis_Kesalahan`, `Segmen_Status_Pekerjaan`, `Segmen_Status_UKT`, `Segmen_Kombinasi_Eksklusif`)
10. `003_visualisasi_dan_flowchart/flowchart_monokrom_alur_p04.png`
11. `003_visualisasi_dan_flowchart/plot_regresi_dan_residual_p04.png`

---

## 9. Keterbatasan yang Masih Ada
1. **Data Sintetis:** Seluruh 800 observasi merupakan hasil simulasi `siapkan_data_p04_dari_p03()`; temuan tidak dapat digeneralisasikan langsung ke mahasiswa riil tanpa data empiris kampus.
2. **Ukuran Sampel Subkelompok Kecil:** Pada partisi Test (`n = 160`), beberapa subkelompok berukuran kecil (`Pekerja n = 28`, `UKT Belum Lunas n = 21`, `Pekerja & UKT Belum Lunas n = 4`), sehingga daya uji statistik (*statistical power*) untuk mendeteksi perbedaan varians kecil terbatas.
3. **Asosiasi Non-Kausal:** Koefisien regresi mencerminkan asosiasi linier pada data simulasi, bukan hubungan sebab-akibat kausal.

---

## 10. Status Kepatuhan terhadap Komentar Dosen
| Komentar Dosen | Tindakan Perbaikan | Bukti di Proyek | Status |
|---|---|---|---|
| Data 800 mahasiswa merupakan simulasi, harus disebut terus terang | Menyatakan secara konsisten 800 baris sintetis dari `siapkan_data_p04_dari_p03()`, bukan SIAKAD, UCI `#697` hanya referensi skema | Notebook (Cell 01, 02, 09, 14, 29, 31) & `README.md` | **Terpenuhi** |
| Tanda koefisien `poin_mutu_sem1` OLS terbalik & dibenahi Ridge | Audit ulang koefisien aktual (`+0,0783` OLS, `+0,1357` Ridge, `+0,0015` Lasso), hitung VIF (`204,51`), & uji stabilitas 50 split (negatif di `18/50` split) | Cell 17, Cell 20, `tabel_koefisien_regresi_p04.xlsx` | **Terpenuhi** |
| Periksa segmen mahasiswa pekerja (RMSE lebih kecil dari reguler) | Segmentasi terpisah Status Pekerjaan (`n=28` vs `n=132`), Status UKT (`n=139` vs `n=21`), 4 kombinasi eksklusif, identitas `RMSE²`, serta uji Breusch-Pagan & Levene | Cell 27, Cell 29, `tabel_analisis_kesalahan_p04.xlsx` (4 sheet) | **Terpenuhi** |
