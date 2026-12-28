# Pertemuan 04 — Regresi Linear, Regularisasi (Ridge & Lasso), dan Analisis Residual (`Pertemuan_4_FINAL`)

- **Mahasiswa:** Fadli Hifziansyah (`241730042` — Kelas `5 INF B`)
- **Mata Kuliah:** Pembelajaran Mesin (*Machine Learning*)
- **Program Studi:** Informatika — UIN Sultan Maulana Hasanuddin Banten

---

## 1. Transparansi Sumber Data (Wajib Dibaca)
Seluruh eksperimen pada proyek Pertemuan 4 ini menggunakan **dataset simulasi sintetis berisi 800 observasi mahasiswa** yang dibangkitkan secara deterministik melalui fungsi Python `siapkan_data_p04_dari_p03(n_samples=800, seed=42)`.
- Dataset ini **bukan data mahasiswa sungguhan**, dan **bukan data SIAKAD** atau data administratif institusi pendidikan mana pun.
- *UCI Machine Learning Repository Dataset #697* (*Predict Students' Dropout and Academic Success*, Realinho et al., 2022; DOI `10.24432/C5MC89`, lisensi `CC BY 4.0`) hanya digunakan sebagai **referensi skema dan konteks permasalahan**, bukan sumber langsung dari 800 baris sintetis tersebut.
- Pemilihan *hyperparameter* dilakukan murni berdasarkan partisi **Validation** (`n = 160`): **`Ridge(alpha=25.0)`** (`RMSE Val = 0,2059`) dan **`Lasso(alpha=0.01)`** (`RMSE Val = 0,2034`, model final terbaik pada Validation).
- Karena menggunakan data simulasi, proyek ini berstatus *proof-of-concept* metodologis dan belum layak dipakai untuk keputusan akademik riil tanpa pelatihan serta validasi ulang menggunakan data empiris asli.

---

## 2. Struktur Folder Final (`Pertemuan_4_FINAL/`)
```text
Pertemuan_4_FINAL/
├── 241730042_Fadli_Hifziansyah_Tugas_P04.ipynb   # Notebook utama (34 sel, tereksekusi bersih)
├── README.md                                     # Panduan proyek & reproduksibilitas
├── requirements.txt                              # Daftar pustaka minimal
├── FINAL_AUDIT_P04.md                            # Laporan audit & finalisasi lengkap
├── 001_dataset/
│   └── dataset_regresi_ip_sem2_p04.xlsx          # 800 baris sintetis hasil siapkan_data_p04_dari_p03()
├── 002_eksperimen_dan_tabel/
│   ├── hasil_regresi_p04.xlsx                    # Perbandingan Baseline, OLS, Ridge(25), Lasso(0.01)
│   ├── tabel_koefisien_regresi_p04.xlsx          # Koefisien aktual 17 fitur (OLS, Ridge 25, Lasso 0.01)
│   ├── tabel_tuning_ridge_lasso_p04.xlsx         # Grid tuning 12 konfigurasi alpha (Val)
│   └── tabel_analisis_kesalahan_p04.xlsx         # 4 sheet: Analisis Kesalahan + 3 Tabel Segmentasi
└── 003_visualisasi_dan_flowchart/
    ├── flowchart_monokrom_alur_p04.png           # Flowchart ISO 5807 tersinkronisasi
    └── plot_regresi_dan_residual_p04.png         # Plot diagnostik 4 panel (Lasso 0.01 Test + Koefisien)
```

---

## 3. Cara Menjalankan Ulang (Reproduksi Lokal & Google Colab)

### A. Eksekusi Lokal
1. Pastikan Python 3.10+ terpasang (diverifikasi pada `Python 3.14.5`, `numpy 2.4.4`, `pandas 3.0.6`, `scikit-learn 1.9.1`, `scipy`, `matplotlib 3.10.9`, `openpyxl`).
2. Pasang dependensi minimal:
   ```bash
   pip install -r requirements.txt
   ```
3. Buka `241730042_Fadli_Hifziansyah_Tugas_P04.ipynb` di Jupyter Notebook / JupyterLab / VS Code, lakukan **Restart Kernel**, lalu jalankan **Run All Cells** dari sel pertama hingga terakhir.
4. Seluruh 5 file Excel dan 2 file PNG akan diregenerasi otomatis ke folder `001_dataset/`, `002_eksperimen_dan_tabel/`, dan `003_visualisasi_dan_flowchart/`.

### B. Eksekusi di Google Colab
1. Unggah `241730042_Fadli_Hifziansyah_Tugas_P04.ipynb` ke Google Colab.
2. Tidak diperlukan unggahan dataset eksternal karena fungsi `siapkan_data_p04_dari_p03(n_samples=800, seed=42)` berjalan swasembada (*self-contained*) dan membuat direktori output secara otomatis.
3. Pilih **Runtime -> Restart session and run all**.
