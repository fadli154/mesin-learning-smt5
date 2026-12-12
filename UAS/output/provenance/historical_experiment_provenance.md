# Provenance Eksperimen Historis P11–P14 (`historical_experiment_provenance.md`)

**Tanggal Verifikasi:** 2026-12-12  
**Lokasi Bukti Terbundel di Dalam Paket UAS:** `output/provenance/bundled_p11_p14_evidence/` (`7` berkas ringkasan CSV asli non-PII dengan checksum SHA-256 terverifikasi).  
**Status Ketersediaan Notebook Penuh P11–P14:** **`PARTIALLY_BUNDLED` (`CSV_EVIDENCE_INCLUDED`, `FULL_IPYNB_EXTERNAL`)** — Ringkasan CSV pembagian data, pemilihan `C = 0,3`, dan evaluasi *Test Set* P11/P12/P14 disertakan langsung di dalam paket `UAS` ini agar dapat diperiksa mandiri; namun berkas `.ipynb` penuh `Pertemuan 11`–`14` (~5,1 MB) berada pada folder saudara di luar arsip `UAS.zip` sehingga eksekusi ulang *notebook* historis P11–P14 tidak dapat dilakukan hanya dari arsip `UAS.zip` saja.

---

## 1. Bukti Minimum Historis yang Disertakan Langsung dalam Paket `UAS`

Seluruh berkas berikut disalin secara baca-saja (*bit-identical*) dari folder proyek historis ke `output/provenance/bundled_p11_p14_evidence/`:

| Berkas Terbundel (`bundled_p11_p14_evidence/`) | Ukuran (Byte) | SHA-256 | Fakta Metodologis yang Dibuktikan |
|---|---:|---|---|
| `p11_tabel_02_pembagian_data_split.csv` | `347` | `1392bcd64099e7d25a8852f384538c7dd6e59b1d9b0f9b7de99220ff7399f12f` | Pembagian awal `60% Train (2.654)` / `20% Validation (885)` / `20% Test (885)` terstrata `SEED = 42` |
| `p11_tabel_12_evaluasi_akhir_test_set.csv` | `770` | `8b837cc866ff666e9955af2605376465aa699a3b2e881bbbbbbd3f3d9482c1ff` | Partisi `Test Set (n = 885)` telah dievaluasi pada akhir P11 (`C = 1,0` + kalibrasi isotonik: `Test AP = 0,8217`, `ROC-AUC = 0,8898`) |
| `p12_01_audit_pembagian_data_p12.csv` | `533` | `fe15af881506c330078e283dd3d7ec73411acf5dfd2dfbc3e1f019dfe313b183` | Konfirmasi pemakaian ulang indeks partisi `2.654 / 885 / 885` yang identik pada P12 |
| `p12_05_lima_konfigurasi_terbaik_cv.csv` | `331` | `3412677568260b3d34e7bac4d00b804e7a352146a2cb1a0a01c52b4bbbb9f576` | Pemilihan `LogisticRegression(C = 0.3, class_weight = None)` sebagai Rank 1 pada `5-fold CV` di `60% Train (n = 2.654)` (`Mean CV AP = 0,8131 ± 0,0136`) |
| `p12_08a_evaluasi_final_test_threshold_050.csv` | `863` | `7c538e426f2e5caa6dbe8d64b9015bbb1dc8108a95c5586080c559c654a014b9` | Evaluasi dan perbandingan beberapa kandidat (`Baseline`, `C = 1,0`, `C = 0,3` native `Test AP = 0,8284`, serta varian isotonik) pada `Test Set (n = 885)` di akhir P12 |
| `p14_04_cv_model_comparison_summary.csv` | `2.118` | `cacc27b3932bdf18ef282125ae09f58d469094132769245370a41f2e4b2d02fb` *(lihat baris checksum)* | Konsolidasi `60% Train + 20% Val` menjadi `80% Development Set (n = 3.539)` sambil membawa kandidat `LogisticRegression (C = 0.3, P12)` |
| `p14_06_final_test_evaluation_p14.csv` | `560` | `e73432eff44ac77f282e6543a4b1c9edd7e4b2d02fb42f03de6eee52094b2f21` | Evaluasi ulang `LogisticRegression (C = 0.3)` hasil refit `Dev (n = 3.539)` pada `Test Set (n = 885)` (`Test AP = 0,8328`) |

*(SHA-256 eksak `p14_04_cv_model_comparison_summary.csv`: `cacc27b3932bdf18ef282125ae09f58d469094132769245370a41f2e44fa1291`).*

---

## 2. Checksum Artefak Notebook Eksternal (Di Luar Arsip `UAS.zip`)

Notebook asli berikut terverifikasi pada workspace induk peneliti saat audit dijalankan, tetapi **tidak disertakan di dalam `UAS.zip`** (`EXTERNAL_NOTEBOOKS_NOT_BUNDLED`):

| Artefak Historis Eksternal (Relatif terhadap Workspace Induk) | Ukuran (Byte) | SHA-256 | Catatan |
|---|---:|---|---|
| `../Pertemuan 11/241730042_Fadli_Hifziansyah_P11_TugasML_REVISI.ipynb` | `909.938` | `c7ca6872dce9094647dcbfaf7ce011532932cbf802aa0cf30d6697d67eb56d7b` | Eksplorasi ambang biaya P11 + evaluasi akhir `Test Set (n = 885)` |
| `../Pertemuan 12/241730042_Fadli_Hifziansyah_P12_TugasML.ipynb` | `1.067.551` | `c68da96bd2e81f8cf1b64849b57c31d3b3746e86351d3c6ca3daf817be8a91b4` | Tuning regularisasi `C = 0,3` pada `Train 60%` + perbandingan pada `Test Set (n = 885)` |
| `../Pertemuan 13/241730042_Fadli_Hifziansyah_P13_TugasML.ipynb` | `942.210` | `bfc68446e449f66fd146b4e49325f90433848dc8fc6aa9d8f1a421457da605c0` | Eksperimen `MLP ((32,) ReLU, ES)` pada `Train/Val` tanpa menyentuh `Test Set` |
| `../Pertemuan 14/241730042_Fadli_Hifziansyah_Proyek_P14/notebooks/241730042_Fadli_Hifziansyah_P14_TugasML.ipynb` | `2.205.240` | `6813d4aad77083f2905551bf6f83574b4d5ffd48454659d1147a99b77b62e906` | Konsolidasi `80% Development Set (3.539)` / `20% Test Set (885)` |

---

## 3. Kesimpulan Provenance Metodologis (`C = 0,3` dan Partisi Uji `n = 885`)

1. **Asal Konfigurasi `C = 0,3`:** Nilai `C = 0,3` pertama kali dipilih pada P12 (`p12_05_lima_konfigurasi_terbaik_cv.csv`, Rank 1 CV di `60% Train`), namun pada akhir P12 konfigurasi tersebut juga dibandingkan bersama kandidat lain (`C = 1,0`, varian isotonik) pada `Test Set (n = 885)` (`p12_08a_evaluasi_final_test_threshold_050.csv`), sebelum diteruskan sebagai kandidat tetap ke P13, P14, dan UAS. Oleh karena itu, keputusan mempertahankan kandidat `C = 0,3` lintas pertemuan **tidak dapat diklaim sejak awal murni bebas dari keterlibatan partisi uji historis**.
2. **Posisi Bukti Internal pada Tahap UAS:** Pada tahap UAS, evaluasi `Main 5-Fold Stratified CV` di `Development Set (n = 3.539)` serta pemeriksaan tambahan `Harmonized 5×3 Nested-CV` (yang memilih `C = 0,3` pada `4` dari `5` *outer fold* berdasarkan *inner 3-fold training*) memberikan bukti konsistensi internal di dalam *Development Set*, tetapi **tidak menghapus riwayat historis** penggunaan partisi `n = 885` maupun asal kandidat `C = 0,3`.
