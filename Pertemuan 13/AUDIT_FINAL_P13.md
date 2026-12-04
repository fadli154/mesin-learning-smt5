# Laporan Audit & Koreksi Final — Notebook Pertemuan 13 (`AUDIT_FINAL_P13.md`)

**Mata Kuliah:** Pembelajaran Mesin (*Machine Learning*) — Pertemuan 13  
**Mahasiswa:** Fadli Hifziansyah (`NIM: 241730042` | Kelas `5 INF B`)  
**Dosen Pengampu:** Bapak Ahmad Tabrani  
**Berkas Utama Siap Kumpul:** `Pertemuan 13/241730042_Fadli_Hifziansyah_P13_TugasML.ipynb` *(mengikuti penamaan resmi `NIM_Nama_P13_TugasML.ipynb`)*  
**Status Eksekusi Bersih Terakhir:** `2026-12-03` (`execution_count = [1..14]`, `0` error, `0` warning, kesimpulan `362` kata)

---

## 1. Ringkasan Eksekutif Penyempurnaan Metodologis

Seluruh koreksi pada audit putaran pertama maupun tiga penyempurnaan akhir (**Butir A, B, dan C**) telah diterapkan secara terarah pada `241730042_Fadli_Hifziansyah_P13_TugasML.ipynb` **tanpa mengubah satu pun hasil eksperimen utama** (`Dataset UCI #697`, `28` fitur konservatif, target biner `Dropout`, partisi `60/20/20` dengan `SEED = 42`, tiga *seed* `[42, 123, 2026]`, arsitektur `(32,)`, mekanisme *early stopping*, seluruh angka `External Validation Set`, hasil `LogisticRegression` P12, maupun keputusan **Opsi C** untuk artikel UAS).

---

## 2. Penyempurnaan Akhir (Butir A, B, dan C)

### A. Ketepatan Interpretasi Uji Sensitivitas *Strict Inner-Split* (Subbagian E.3B)
- **Koreksi:** Dihapus klaim yang mengatribusikan selisih `Mean External Val AP` antara `Pipeline` standar (`0,8300 ± 0,0095`) dan prosedur ketat (`0,8226 ± 0,0142`) semata-mata sebagai optimisme prapemrosesan sebesar `0,0074`.
- **Penjelasan Metodologis yang Diterapkan:** Dijelaskan secara eksplisit bahwa kedua prosedur tidak hanya berbeda pada urutan `ColumnTransformer.fit()`, tetapi juga pada:
  1. Komposisi sampel `266` observasi *internal validation* (`MLPClassifier` menarik *split* setelah mengonsumsi `RandomState` untuk inisialisasi bobot, sedangkan prosedur ketat memanggil `train_test_split(..., random_state=s_mlp)` langsung di awal), serta
  2. Mekanisme pelatihan dan penghentian (`MLPClassifier.fit()` terintegrasi vs. pemanggilan per-*epoch* `partial_fit()` dengan *custom early stopping*).
  Oleh karena itu, eksperimen Subbagian E.3B diposisikan secara tepat sebagai **uji sensitivitas metodologis dengan prosedur pemisahan internal yang lebih ketat**, di mana kedua prosedur (`0,8300` dan `0,8226`) sama-sama mendukung kesimpulan bahwa `LogisticRegression` P12 (`0,8396`) tetap lebih unggul.

### B. Penyelarasan Penuh Angka Statistik Narasi terhadap Hasil `DataFrame` Aktual
- **Koreksi:** Seluruh angka statistik pada teks narasi dan kesimpulan disamakan 100% dengan nilai hasil perhitungan `DataFrame` (`06_ringkasan_stabilitas_3seed_mlp_final.csv` dan `07_perbandingan_mlp_vs_logreg_p12_final.csv`), serta dijaga dengan `assert` otomatis di sel kode terakhir (`exec=14`):
  - **Kesimpulan G.2 — `Inner-Training Active AP` (`n = 2.388`):** disamakan menjadi **`0,8727 ± 0,0240`** (sebelumnya tertulis `0,0239`).
  - **Subbagian E.3A — `Gap Indikatif (Inner-Train AP − External Val AP)`:** disamakan menjadi **`+0,0427 ± 0,0154`** dengan rincian per *seed* **`+0,0277`, `+0,0584`, `+0,0421`** (sebelumnya tertulis `0,0153` dan `+0,0583`), serta `Outer-Train − External Val AP` menjadi **`+0,0360 ± 0,0140`** (`+0,0224`, `+0,0505`, `+0,0352`).

### C. Catatan Eksplisit Penggunaan Ulang *External Validation Set* & Kelengkapan Berkas Pengumpulan
- **Koreksi Riwayat Partisi Validasi:** Ditambahkan penjelasan eksplisit pada Bagian C (kotak catatan riwayat partisi & tabel audit partisi), Bagian F.3, dan Kesimpulan G.2 bahwa **`External Validation Set` (`n = 885`) merupakan partisi validasi tetap yang digunakan berulang selama rangkaian pengembangan proyek sejak Pertemuan 11 dan Pertemuan 12**, sehingga hasilnya merupakan evaluasi komparatif pada partisi tetap—**bukan** estimasi generalisasi pada data independen yang baru pertama kali dilihat. Catatan riwayat penggunaan *Test Set* di P11/P12 tetap dipertahankan.
- **Kelengkapan & Konsistensi Nama Berkas Pengumpulan:** Berkas utama disimpan dan dieksekusi bersih langsung pada nama resmi pengumpulan dosen **`241730042_Fadli_Hifziansyah_P13_TugasML.ipynb`**, dan seluruh rujukan nama berkas di Bagian A.1 serta Checklist Bagian G.5 telah disamakan.

---

## 3. Ringkasan Koreksi Audit Sebelumnya yang Tetap Terjaga

1. **Pembedaan Kebocoran Prapemrosesan:** Tidak terdapat *preprocessing leakage* dari `External Validation Set` (`n = 885`) maupun `Test Set` (`n = 885`), sementara keterbatasan independensi `266` baris *internal validation* pada `Pipeline` standar didokumentasikan secara jujur.
2. **Sumber Variabilitas Tiga *Seed* (`42, 123, 2026`):** Dinyatakan secara konsisten sebagai variabilitas keseluruhan akibat *randomness* inisialisasi bobot/bias, pembagian `10%` *internal validation*, dan *batch shuffling*.
3. **Diagnostik Indikatif *Generalization Gap*:** Menyajikan baik `Inner-Training Active AP` (`n = 2.388`: `0,8727 ± 0,0240`) maupun `Outer-Training Partition AP` (`n = 2.654`: `0,8660 ± 0,0227`) tanpa klaim lipatan `14x` terhadap `LogisticRegression` (`fit` pada `2.654` baris).
4. **Sifat Deterministik `LogisticRegression`:** Hanya 1 *fit* dijalankan; `solver='lbfgs'` menghasilkan solusi deterministik pada data/konfigurasi tetap sehingga `SD` antar-*run* tidak diestimasi (`N/A — 1 fit deterministik`).
5. **Analisis Kesalahan Faktual (`OBS_3056` & `OBS_0448`):** Peringkat maksimum `SD` probabilitas antar-*seed* dihitung di seluruh `885` baris `External Validation Set` (`OBS_3056`, `SD = 0,2368`), dan uraian `OBS_0448` memisahkan secara tegas `[FAKTA]`, `[INTERPRETASI]`, serta `[HIPOTESIS]`.
6. **Waktu Komputasi Tersimpan Eksekusi Terakhir (`08_audit_waktu_komputasi_p13_final.csv`):** `Dummy = 0,0551` dtk; `LogReg P12 = 0,1579` dtk; `MLP = 0,5871 / 1,2483 / 0,8374` dtk (`Mean = 0,8909` dtk; `Total 3 seed = 2,6728` dtk); total eksekusi bersih seluruh notebook `13,4142` dtk.

---

## 4. Daftar Berkas Pengumpulan Siap Kumpul di `Pertemuan 13/`

| Berkas / Direktori | Fungsi | Status |
| :--- | :--- | :---: |
| `241730042_Fadli_Hifziansyah_P13_TugasML.ipynb` | Notebook utama siap kumpul (`execution_count = 1..14`, `0` error, output tersimpan penuh) | **Siap Kumpul** |
| `dataset-asli.csv` | Salinan lokal identik dataset UCI `#697` (`CC BY 4.0`, `533.230` byte) | **Siap Kumpul** |
| `AUDIT_FINAL_P13.md` | Dokumentasi audit metodologi, penyelarasan angka, dan keterbatasan tersisa | **Siap Pendamping** |
| `luaran_p13_final/` | Ekspor 13 tabel CSV dan 3 grafik PNG berwarna (`300 DPI`) dari eksekusi bersih terbaru | **Siap Pendamping** |
| `04_TUGAS_P13_MLP_versus_Baseline_dan_Diagnosis_Overfitting.ipynb` | Modul resmi P13 asli (tidak diubah/ditimpa) | **Utuh** |
