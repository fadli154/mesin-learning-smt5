# Data Mentah (*Raw Data*)

Berkas di folder ini bersifat **baca-saja (*read-only*)** dan tidak boleh diubah secara langsung.

## Identitas Sumber Resmi Dataset

* **Nama Dataset:** *Predict Students' Dropout and Academic Success*
* **Repositori Resmi:** UCI Machine Learning Repository (Dataset ID `#697`)
* **Halaman Dataset:** `https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success`
* **Tautan Unduhan Resmi (ZIP):** `https://archive.ics.uci.edu/static/public/697/predict+students+dropout+and+academic+success.zip`
* **Pembuat / Penulis:** Valentim Realinho, Mónica Vieira Martins, Jorge Machado, Luís Baptista (Polytechnic Institute of Portalegre, Portugal)
* **Tahun Publikasi:** Dataset UCI `#697` (2021) dan artikel pengantar di *Data* 2022, `7(11)`, 146 (`https://doi.org/10.3390/data7110146`)
* **DOI Dataset:** `https://doi.org/10.24432/C5MC89`
* **Lisensi:** Creative Commons Attribution 4.0 International (**CC BY 4.0**) — mengizinkan penyalinan dan redistribusi materi dengan mencantumkan atribusi resmi; tidak memuat nama pribadi, nomor induk, atau informasi kontak mahasiswa.
* **Nama Berkas Lokal:** `dataset-asli.csv` (ekstrak identik dari `data.csv` di arsip ZIP resmi UCI)
* **Format, Pemisah, dan Encoding:** CSV dengan pemisah titik koma (`;`), *encoding* `utf-8-sig` (terdapat spasi tab `\t` di ujung nama kolom `Daytime/evening attendance\t` yang dinormalisasi di memori saat pemuatan tanpa mengubah file mentah).
* **Dimensi & Distribusi Target Asli:** `4.424` baris x `37` kolom (`0` nilai hilang, `0` baris duplikat identik):
  * `Graduate`: `2.209` (`49,93%`)
  * `Dropout`: `1.421` (`32,12%`)
  * `Enrolled`: `794` (`17,95%`)
* **Checksum SHA-256 (baris baru LF dinormalisasi):**
  `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71` (`533.230` byte)

## Cara Mendapatkan / Memverifikasi Ulang Data

Jika berkas `data/raw/dataset-asli.csv` belum ada (misalnya saat kloning repositori Git tanpa file CSV), jalankan dari root proyek:

```powershell
python scripts/download_data.py
```

Skrip tersebut akan mengunduh arsip resmi dari UCI, mengekstrak `data.csv` ke `data/raw/dataset-asli.csv`, dan memverifikasi bahwa *hash* SHA-256 LF cocok persis. Skrip tidak mengirim atau mengunggah data ke layanan pihak ketiga mana pun.
