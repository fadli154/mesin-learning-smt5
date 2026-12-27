# Laporan Audit Akhir Artefak Pertemuan 16

Tanggal audit: `2026-12-27`  
Repositori: `artefak-p16-github/`  
Mahasiswa: **Fadli Hifziansyah** (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)

## 1. Hasil Quality Gates Otomatis (A–F)

| Gate | Cakupan Pemeriksaan | Status | Bukti Aktual |
|---|---|---|---|
| **Gate A** | Kelengkapan struktur folder, konfigurasi, skrip, `docs/`, dan `deliverables/` | `PASS` | 29 berkas wajib terverifikasi tersedia. |
| **Gate B** | Tidak ada berkas `LICENSE` yang dibuat tanpa pilihan penulis | `PASS` | `LICENSE` belum dibuat; dijelaskan di `README.md` Bagian 21. |
| **Gate C** | Keempat notebook bebas *fallback* angka manual dan bebas error *fresh kernel* | `PASS` | `01_data_audit.ipynb` (`3,75s`), `02_experiment_reproduction.ipynb` (`2,28s`), `03_error_and_bias_analysis.ipynb` (`2,30s`), `04_p16_final_review.ipynb` (`2,24s`) — 0 error, 0 *fallback* DataFrame. |
| **Gate D** | Seluruh tabel CSV dan grafik PNG berasal dari eksekusi aktual | `PASS` | `17` tabel CSV + `5` grafik PNG 300 DPI dibangkitkan langsung oleh `run_experiments.py` (`477,36s`), `evaluate.py` (`122,30s`), dan `generate_reports.py`. Seluruh 5 grafik telah diperiksa secara visual. |
| **Gate E** | Nol path lokal pribadi (`C:\Users\`, `C:\fadli\`, `file:///`) dan nol rahasia/token | `PASS` | Pemindaian seluruh berkas teks di `artefak-p16-github/` menemukan 0 pelanggaran. |
| **Gate F** | Kebersihan Git (`.gitignore` mengecualikan `data/raw/*.csv`, `artifacts/*.joblib`, `.venv/`, `__pycache__/`) | `PASS` | Aturan `.gitignore` terverifikasi; cache `__pycache__` dan `.pytest_cache` dibersihkan. |

## 2. Verifikasi Pengujian Otomatis (`pytest`)

Perintah `pytest -v` dijalankan pada seluruh 5 berkas uji:
- `tests/test_data.py` (`2/2 PASSED`)
- `tests/test_splits.py` (`2/2 PASSED`)
- `tests/test_pipeline.py` (`2/2 PASSED`)
- `tests/test_evaluation.py` (`2/2 PASSED`)
- `tests/test_reproducibility.py` (`2/2 PASSED`)
- **Total:** `10 passed in 3.01s`.

## 3. Verifikasi Luaran PDF Pertemuan 16

- `deliverables/241730042_Fadli_Hifziansyah_Refleksi_P16.pdf`: 2 halaman, `1.052` kata (dalam rentang 800–1.200 kata), tata letak telah diperiksa secara visual.
- `deliverables/241730042_Fadli_Hifziansyah_Checklist_P16.pdf`: 1 halaman A4, 12 kriteria pemeriksaan akhir, 5 kolom (`Kriteria Pemeriksaan Akhir`, `Status`, `Bukti Aktual`, `Lokasi Bukti`, `Catatan Perbaikan`), dengan distribusi status jujur: **`PASS = 9`**, **`PARTIAL = 2`** (Kriteria 4: riwayat penggunaan partisi uji `n = 885` pada P11–P12; Kriteria 10: persetujuan akhir co-author/dosen tertunda), **`NOT VERIFIED = 1`** (Kriteria 12: artikel berstatus `Not submitted`, belum memiliki bukti OJS), **`FAIL = 0`**.

## 4. Item yang Tetap Terbuka (Keputusan Penulis)

1. **Persetujuan kepengarangan:** Konfirmasi akhir pencantuman nama dan urutan penulis bersama dosen pengampu (**Ahmad Tabrani**) sebelum unggah OJS.
2. **Submission artikel:** Pengunggahan naskah ke portal OJS *KONSTELASI* (SINTA 4) dan pengarsipan bukti konfirmasi *submission*.
3. **Pemilihan lisensi kode:** Menentukan berkas `LICENSE` (misalnya MIT atau Apache-2.0) sebelum publikasi ke GitHub.
4. **Publikasi GitHub:** Repositori belum di-`git push` ke remote mana pun sampai penulis menyetujui secara eksplisit.
