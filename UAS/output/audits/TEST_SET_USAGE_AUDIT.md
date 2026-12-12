# Audit Penggunaan *Test Set* (`TEST_SET_USAGE_AUDIT.md`)

**Tanggal Audit:** 2026-12-12  
**Partisi *Test Set*:** `20%` berstrata (`n = 885`: `284` *Dropout* [32,09%], `442` *Graduate*, `159` *Enrolled*), `SEED = 42`.  
**Status Metodologis:** **PENYIMPANGAN HISTORIS PERMANEN (*HISTORICAL HELD-OUT PARTITION*)** — *Test Set* yang sama telah dievaluasi pada P11 dan P12 sehingga **tidak boleh diklaim** sebagai *blind test* independen baru.

---

## 1. Inventaris Lengkap Penggunaan Variabel *Test Set* Lintas Pertemuan

| File/Script | Variabel Test | Aktivitas | Tujuan | Penggunaan historis | Dampak |
|---|---|---|---|---|---|
| `../Pertemuan 11/241730042_Fadli_Hifziansyah_P11_TugasML_REVISI.ipynb` *(eksternal; bukti CSV di `provenance/bundled_p11_p14_evidence/`)* | `df_test`, `X_test`, `y_test` | Evaluasi akhir model linear awal (`C=1,0`, `Dummy`, *Isotonic calibration*) | Mengukur kinerja P11 pada partisi 20% terkunci (`n=885`, `SEED=42`) | **Ya** (penggunaan pertama partisi `n=885`) | Mengonsumsi keperawanan (*virginity*) partisi uji; menjadi dasar pengembangan P12 |
| `../Pertemuan 12/241730042_Fadli_Hifziansyah_P12_TugasML.ipynb` *(eksternal; bukti CSV di `provenance/bundled_p11_p14_evidence/`)* | `X_test`, `y_test`, `df_test` | Evaluasi *GridSearchCV* (`C=0,3`) vs `C=1,0` & kalibrasi pada ambang `0,50` / `t*` | Membandingkan kinerja P12 pada partisi uji yang sama (`n=885`) | **Ya** (penggunaan kedua partisi `n=885`) | Membuka paparan berulang hasil evaluasi pada indeks uji yang identik; kandidat `C=0,3` dibawa ke pertemuan berikutnya sehingga **tidak independen sejak awal dari partisi uji** |
| `../Pertemuan 13/241730042_Fadli_Hifziansyah_P13_TugasML.ipynb` *(eksternal)* | `X_test`, `y_test` *(hanya dipisahkan, tidak dievaluasi)* | Pemisahan `train_test_split(..., random_state=42)` | Melindungi partisi uji saat mengeksplorasi `MLPClassifier` | Tidak dievaluasi pada P13 | Nol kebocoran tambahan selama eksperimen `MLP` P13 |
| `../Pertemuan 14/241730042_Fadli_Hifziansyah_Proyek_P14/scripts/run_experiments.py` *(eksternal; bukti CSV di `provenance/bundled_p11_p14_evidence/`)* | `X_test`, `y_test`, `df_test`, `X_test_ne`, `y_test_ne` | Evaluasi akhir `LogReg C=0,3`, verifikasi matriks kebingungan, 4 kasus error, audit 11 subkelompok, & sensitivitas tanpa *Enrolled* (`n=726`) | Mengaudit performa final dan sensitivitas definisi target pada P14 | **Ya** (menggunakan indeks yang sama dengan P11–P12, diakui di metadata) | Memperkaya audit kesalahan & subkelompok, namun tetap di atas partisi historis |
| `UAS/output/experiments/original/run_uas_ensemble_extension.py` *(arsip pra-perbaikan)* | `X_test`, `y_test`, `df_test`, `X_test_ne`, `y_test_ne` | 1) Memakai `X_pred=X_test` pada *benchmark* waktu prediksi; 2) Evaluasi 6 perwakilan keluarga model di `X_test`; 3) Uji sensitivitas ansambel pada `X_test_ne` | Ekstensi komparatif ansambel pohon untuk artikel UAS | **Ya** (eksekusi awal UAS sebelum perbaikan) | Penggunaan `X_test` untuk *timing* sebelum evaluasi akhir melanggar pemisahan ketat *benchmark* komputasi |
| `UAS/output/reproducibility/scripts/run_benchmark.py` *(baru, pasca-perbaikan)* | **Tidak ada** (`0` akses; hanya komentar protokol) | Mengukur waktu *single-fit* dan prediksi berulang pada sub-split 80/20 murni di dalam *Development Set* (`n_fit=2.831`, `n_pred=708`) | Memisahkan *benchmark* waktu sepenuhnya dari *Test Set* | Tidak menggunakan *Test Set* | **Perbaikan berhasil:** waktu komputasi diukur tanpa menyentuh `X_test` maupun `y_test` |
| `UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` *(baru, pasca-perbaikan)* | `X_test`, `y_test` *(dilabeli eksplisit sebagai partisi uji historis)* | Menampilkan ringkasan perbandingan deskriptif lintas keluarga model pada partisi uji historis setelah model dipilih dari *Dev CV* | Konsistensi keterlacakan bukti artikel UAS | **Ya** (hanya deskriptif pasca-keputusan) | Tidak dipakai untuk memilih model atau menyetel *hyperparameter*; dilabeli jujur sebagai *historical held-out partition comparison* |

---

## 2. Koreksi Kebijakan Pelaporan & Validasi Eksternal

1. **Perbaikan Teknis yang Dikerjakan:**
   - Skrip *benchmark* baru (`UAS/output/reproducibility/scripts/run_benchmark.py`) memisahkan sub-split berstrata 80/20 **di dalam *Development Set*** (`n_fit = 2.831`, `n_pred = 708`, `SEED = 42`) dan menghasilkan `UAS/output/experiments/final/timing_benchmark_dev_only.csv` tanpa menyentuh `X_test`.
   - Hasil lama yang sempat memakai `X_pred = X_test` dipindahkan ke arsip `experiments/original/` dan tidak dipakai lagi di naskah maupun grafik baru.
2. **Perubahan Istilah & Klaim Ilmiah:**
   - Seluruh perbandingan utama antaralgoritma (`LogisticRegression`, `DecisionTree`, `RandomForest`, `GradientBoosting`, `MLPClassifier`) bertumpu pada **5-Fold Stratified Cross-Validation di atas *Development Set* (`n = 3.539`)** serta **Harmonized 5×3 Nested Cross-Validation di *Development Set***.
   - Hasil pada `n = 885` tidak lagi disebut *"evaluasi satu kali pada Test Set terkunci yang independen"* atau *"blind test"*, melainkan **"perbandingan deskriptif pada partisi uji historis (`n = 885`)"** (*historical held-out partition comparison*).
3. **Status *External Validation*:**
   - **Belum tersedia (*not performed*).** Tidak ditemukan dataset kohort mahasiswa baru atau institusi lain yang independen dalam *workspace*. Fakta ini dinyatakan eksplisit pada naskah, *Model Card*, dan audit kepatuhan UAS.
4. **Ketersediaan Bukti Provenance P11–P14 dalam Paket `UAS` (`../provenance/historical_experiment_provenance.md`):**
   - Sebanyak `7` tabel ringkasan CSV asli non-PII dari P11, P12, dan P14 (pembagian partisi `2.654 / 885 / 885`, hasil CV `C = 0,3` pada P12, serta hasil evaluasi *Test Set* P11/P12/P14) kini **disertakan langsung** di `output/provenance/bundled_p11_p14_evidence/` lengkap dengan SHA-256.
   - Adapun berkas `.ipynb` penuh `Pertemuan 11`–`14` (~5,1 MB) berada pada folder saudara di luar arsip `UAS.zip` (`EXTERNAL_NOTEBOOKS_NOT_BUNDLED`); oleh karena itu, pemeriksaan ulang kode *notebook* penuh P11–P14 memerlukan workspace induk dan tidak diklaim dapat dijalankan ulang hanya dari arsip `UAS.zip`.
