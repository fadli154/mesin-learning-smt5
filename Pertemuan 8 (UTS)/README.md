# Pertemuan 08 (UTS) — Audit Alur Kerja Pembelajaran Mesin End-to-End

- **Mahasiswa:** Fadli Hifziansyah (`241730042` — Kelas `5 INF B`)
- **Mata Kuliah:** Pembelajaran Mesin (*Machine Learning*)
- **Program Studi:** Informatika — UIN Sultan Maulana Hasanuddin Banten

---

## 1. Transparansi Sumber Data Simulasi
Seluruh eksperimen pada proyek UTS ini menggunakan **dataset simulasi sintetis** yang dibangkitkan oleh fungsi Python `bangkitkan_dataset_uts_p08(n_samples=800, seed=42)`:
- Data mentah berjumlah **812 baris sintetis** (`800` profil sintetis awal + `12` baris duplikat sintetis); setelah deduplikasi diperoleh tepat **`800 × 15`** (`dataset_uts_end_to_end_800_mahasiswa_p08.xlsx`).
- Dataset ini **bukan data mentah SIAKAD mahasiswa sungguhan**. Target `status_dropout` (`230` label positif sintetis / `28,75%`) dibangkitkan melalui persamaan probabilitas logistik dan `rng.binomial`.
- *UCI Dataset #697* (`DOI: 10.24432/C5MC89`, Realinho et al., 2022, lisensi `CC BY 4.0`) hanya digunakan sebagai **referensi skema/konteks variabel**, bukan sumber langsung observasi.
- Performa pada simulasi ini **belum membuktikan kemampuan prediksi *dropout* mahasiswa nyata** dan hanya berfungsi sebagai alat bantu pemeriksaan manusia (*human-in-the-loop*), bukan keputusan administratif otomatis.

---

## 2. Struktur Folder Final (`Pertemuan 8 (UTS)/` & `Pertemuan_8_UTS_FINAL.zip`)
```text
Pertemuan 8 (UTS)/
├── 241730042_Fadli Hifziansyah_UTS_Pembelajaran_Mesin.ipynb   # Notebook UTS tunggal (34 sel)
├── README.md                                                  # Panduan reproduksi & transparansi
├── requirements.txt                                           # Dependensi minimal
├── FINAL_AUDIT_P08_UTS.md                                     # Laporan audit & remediasi final
├── 001_dataset/
│   ├── dataset_uts_end_to_end_800_mahasiswa_p08.xlsx          # Tepat 800 x 15 dari df_clean
│   └── tabel_audit_dataset_uts_p08.xlsx                       # Audit 7 aspek (IQR LMS = 14.61)
├── 002_eksperimen_dan_tabel/
│   ├── tabel_evaluasi_model_uts_p08.xlsx                      # 5 model Val + 2 model Test (LogReg & DPA)
│   ├── ringkasan_uts_p08.xlsx                                 # Ringkasan bukti end-to-end
│   └── tabel_analisis_kesalahan_uts_p08.xlsx                  # Audit 7 FN, 31 FP (17/8/5/1), 1/9 MCAR
└── 003_visualisasi_dan_flowchart/
    ├── flowchart_monokrom_alur_p08.png                        # Flowchart ISO 5807 (tanpa Top-30% DPA)
    └── plot_evaluasi_komprehensif_uts_p08.png                 # Visualisasi 4 panel (Recall=84.78%)
```

---

## 3. Cara Menjalankan Ulang (Lokal & Google Colab)
1. Pasang dependensi minimal: `pip install -r requirements.txt` (diverifikasi pada Python `3.14.5`, `numpy 2.4.4`, `pandas 3.0.6`, `scikit-learn 1.9.1`, `matplotlib 3.10.9`, `openpyxl`).
2. Buka `241730042_Fadli Hifziansyah_UTS_Pembelajaran_Mesin.ipynb`, lakukan **Restart Kernel**, lalu **Run All Cells** (swasembada di lokal maupun Google Colab tanpa unggahan file dataset eksternal).
3. Seluruh 5 file Excel terformat rapi (`openpyxl`) dan 2 file PNG akan diregenerasi otomatis.
