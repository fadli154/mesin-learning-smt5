# Data Card: Predict Students' Dropout and Academic Success (UCI ID 697)

Dokumen ini mencatat asal-usul, struktur, lisensi, dan batasan dataset yang digunakan pada proyek prediksi dini risiko *dropout* mahasiswa akhir Semester Pertama.

## 1. Provenance dan Identitas Dataset

| Bidang | Nilai Terverifikasi |
|---|---|
| Nama dataset | *Predict Students' Dropout and Academic Success* |
| Institusi sumber | Polytechnic Institute of Portalegre, Portugal |
| Penulis / kurator | Valentim Realinho, Mónica Vieira Martins, Jorge Machado, Luís Baptista |
| URL resmi | https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success |
| URL unduhan arsip | https://archive.ics.uci.edu/static/public/697/predict+students+dropout+and+academic+success.zip |
| DOI dataset | `10.24432/C5MC89` |
| Artikel deskripsi dataset | Realinho et al., *Data*, vol. 7, no. 11, art. 146, 2022, DOI `10.3390/data7110146` |
| Versi | UCI ML Repository ID `#697` (rilis 2021, dipublikasikan 2022) |
| Tanggal akses/verifikasi lokal | 2026-12-27 |
| Format berkas | CSV berpemisah titik koma (`;`), UTF-8 (BOM pada header dinormalisasi saat pemuatan) |
| Ukuran berkas lokal | 531.666 byte (salinan raw dengan line ending CRLF; hash LF terverifikasi) |
| SHA-256 (LF normalized) | `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71` |
| Jumlah baris dan kolom | 4.424 baris × 37 kolom asli (36 fitur + 1 kolom `Target`) |
| Lisensi | Creative Commons Attribution 4.0 International (`CC BY 4.0`) |

## 2. Atribusi dan Kebijakan Redistribusi

Dataset tersedia di bawah lisensi **CC BY 4.0**. Setiap penggunaan ulang wajib mencantumkan atribusi kepada Realinho et al. (2021, 2022) dan UCI Machine Learning Repository ID `#697`. Dalam repositori ini, berkas CSV mentah tidak di-commit ke Git (`data/raw/*.csv` masuk `.gitignore`) agar repositori tetap ringan dan sumber data selalu ditelusuri melalui skrip unduhan resmi:

```bash
python scripts/download_data.py
```

Skrip mengunduh arsip resmi dari UCI, mengekstrak `data.csv` menjadi `data/raw/dataset_uci_697.csv`, lalu memverifikasi checksum SHA-256 (LF-normalized).

## 3. Unit Analisis dan Definisi Target

- **Unit analisis:** Satu baris mewakili satu catatan mahasiswa program sarjana pada berbagai program studi di Polytechnic Institute of Portalegre. Dataset tidak memuat nomor induk mahasiswa maupun identitas pribadi (PII).
- **Target asli (`Target`):** Tiga kategori status akademik pada akhir masa studi normal:
  - `Graduate`: 2.209 observasi (49,93%)
  - `Dropout`: 1.421 observasi (32,12%)
  - `Enrolled`: 794 observasi (17,95%)
- **Target biner penelitian (`label_dropout`):**
  ```python
  label_dropout = (df["Target"] == "Dropout").astype(int)
  ```
  - Kelas positif (`1`, `Dropout`): 1.421 observasi (32,12%)
  - Kelas negatif (`0`, gabungan `Graduate` + `Enrolled`): 3.003 observasi (67,88%)

## 4. Ringkasan Kualitas Data dan Fitur

- **Nilai hilang:** 0 sel kosong pada seluruh 37 kolom.
- **Duplikasi baris identik:** 0 baris duplikat identik.
- **Normalisasi nama kolom:** Pada berkas asli UCI, kolom `Daytime/evening attendance\t` memiliki karakter tab di akhir nama kolom. Fungsi `load_raw_dataset()` di `src/student_dropout_ml/data.py` menghapus spasi/tab tepi secara deterministik di memori.
- **Pembatasan fitur akhir Semester Pertama:** Dari 36 fitur mentah, 28 fitur dipakai (13 numerik, 6 biner, 9 kategorikal nominal). Delapan fitur dikeluarkan: 6 fitur akademik Semester Kedua (untuk mencegah *temporal leakage*) dan 2 fitur status pembayaran (`Debtor`, `Tuition fees up to date`) karena dokumentasi UCI tidak menyediakan cap waktu pembaruan status. Rincian lengkap tersedia pada `docs/FEATURE_AVAILABILITY_AUDIT.md`.

## 5. Keterbatasan Utama Dataset

1. **Right-censoring kelas `Enrolled`:** Sebanyak 794 mahasiswa (17,95%) masih aktif kuliah saat pengumpulan data ditutup. Penggabungan `Enrolled` ke kelas negatif `0` membuat label biner bermakna "tercatat *dropout* hingga akhir jendela pengamatan", bukan jaminan lulus.
2. **Ketiadaan stempel waktu kohort:** Dataset tidak menyediakan tahun masuk eksplisit, hanya 10 kombinasi unik indikator makroekonomi (`Unemployment rate`, `Inflation rate`, `GDP`). Karena itu, validasi *out-of-time* antarkohort tidak dapat dilakukan dari dataset ini.
3. **Konteks institusi tunggal:** Seluruh data berasal dari satu politeknik di Portugal dengan sistem penilaian 0–20 dan struktur kurikulum setempat. Hasil tidak otomatis berlaku untuk perguruan tinggi di Indonesia tanpa pelatihan dan kalibrasi ulang pada data lokal.
