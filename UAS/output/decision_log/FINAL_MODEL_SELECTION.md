# Log Keputusan Pemilihan Model Final (`FINAL_MODEL_SELECTION.md`)

**Tanggal Keputusan Terkonsolidasi:** 2026-12-12  
**Landasan Keputusan:** **Evaluasi *5-Fold Stratified Cross-Validation* pada *Development Set* (`n = 3.539`, `SEED = 42`)**, *OOF Calibration* pada *Development Set*, serta *Dev-Only Repeated Timing Benchmark* (`n_fit = 2.831, n_pred = 708`).  
**Pengungkapan Provenance & Praregistrasi:** Tidak terdapat protokol praregistrasi sebelum P11–P12 dijalankan. Konfigurasi `LogisticRegression (C = 0,3)` memiliki riwayat pemilihan awal dari P12 yang melibatkan partisi uji historis (`n = 885`), sehingga **tidak diklaim sejak awal independen dari partisi uji**. Oleh karena itu, bukti seleksi pada proyek ini bertumpu pada *Development-only 5×3 Nested-CV*, di mana `LogisticRegression` memilih `C = 0,3` pada **4 dari 5 lipatan** (`Mean CV AP = 0,8216 ± 0,0219`) tanpa menyentuh partisi uji.

---

## 1. Ringkasan Kandidat & Bukti Komparatif pada *Development Set* (`n = 3.539`)

| Kandidat Perwakilan Keluarga | Mean CV AP ± SD | Selisih vs LogReg C=0,3 (Fold Menang/Kalah) | Gap Train–CV AP | OOF Brier | OOF ECE-10 | Cal. Slope / Intercept | Median Fit Dev-Only (dtk) | Keterjelasan |
|---|---:|---|---:|---:|---:|---:|---:|---|
| `DummyClassifier (prior)` | `0,3213 ± 0,0007` | — | `0,0000` | — | — | — | `0,0393` | Trivial (tanpa fitur) |
| **`LogisticRegression (C=0,3, P12)` [Acuan]** | `0,8219 ± 0,0218` | Acuan (`0,0000`) | **`+0,0256`** | `0,1198` | `0,0165` | **`0,9817 / -0,0128`** | **`0,1238`** | **Tinggi (bobot log-odds aditif)** |
| `LogisticRegression (5×3 Nested-CV)` | `0,8216 ± 0,0219` | `C=0,3` (4/5 fold), `C=1,0` (1/5 fold) | `+0,0272` | — | — | — | — | Tinggi |
| `DecisionTree (Nested-CV)` | `0,7492 ± 0,0232` | `-0,0727 ± 0,0268` (`0 / 5`) | `+0,0803` | `0,1414` | `0,0483` | `0,3551 / -0,4688` | `0,0840` | Sedang (pohon besar tak stabil) |
| `RandomForest (Nested-CV)` | `0,8145 ± 0,0107` | `-0,0074 ± 0,0237` (`1 / 4`) | `+0,1404` | `0,1237` | `0,0251` | `1,0973 / +0,0702` | `1,3562` (`11,0×`) | Rendah–Sedang (200 pohon) |
| `GradientBoosting (Nested-CV)` | **`0,8226 ± 0,0229`** | `+0,0008 ± 0,0133` (**`2 / 3`**) | `+0,0555` | **`0,1194`** | **`0,0121`** | `1,0682 / +0,0527` | `2,7504` (`22,2×`) | Rendah–Sedang (200 pohon) |
| `MLPClassifier ((32,) ReLU, ES)` | `0,7939 ± 0,0127` | `-0,0280 ± 0,0207` (`1 / 4`) | `+0,0409` | `0,1303` | `0,0168` | `1,0948 / +0,0773` | `0,6655` (`5,4×`) | Rendah (kotak hitam) |

*(Catatan: Pada keseragaman protokol `5×3 Nested-CV` dengan anggaran pencarian berbeda `6..24` kandidat, `MLPClassifier` tanpa early stopping berstatus `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING` pada `300/300` iterasi dengan `125` peringatan [`120` kandidat dalam + `5` refit luar], meraih `Mean CV AP = 0,7898 ± 0,0195`, `Train AP = 0,9955`, `Brier = 0,1437`, dan tidak diklaim optimal; berbeda dari `MLP ES` utama yang berstatus `EARLY_STOPPING_TRIGGERED` pada `24–35` iterasi tanpa peringatan, yang menandakan penghentian validasi internal bukan konvergensi matematis).*

---

## 2. Alasan Keputusan Multi-Kriteria (*Trade-Off* Seimbang)

1. **Perbandingan Peringkat & Batas Klaim Statistik:** `GradientBoosting (Nested-CV)` mencatat rata-rata *CV AP* lebih tinggi (`0,8226 ± 0,0229`) daripada `LogisticRegression (C=0,3)` (`0,8219 ± 0,0218`). Selisih `+0,0008 ± 0,0133` relatif kecil terhadap simpangan baku antar-lipatan, `GradientBoosting` hanya unggul pada `2` dari `5` lipatan (`LogReg` unggul pada `3` dari `5` lipatan), dan karena lipatan CV tidak saling bebas serta tidak ada uji inferensial formal, hasil ini tidak digunakan untuk menyimpulkan keunggulan statistik salah satu model.
2. **Kualitas Kalibrasi OOF Secara Seimbang:** Kedua model teratas menunjukkan keunggulan berbeda: `GradientBoosting` sedikit lebih rendah pada `Brier Score` (`0,1194` vs `0,1198`) dan `ECE-10` (`0,0121` vs `0,0165`), sedangkan `LogisticRegression (C=0,3)` lebih mendekati nilai ideal pada `calibration slope` (`0,9817` vs `1,0682`) dan `intercept` (`-0,0128` vs `+0,0527`). Regresi Logistik tidak diklaim unggul di semua metrik kalibrasi.
3. **Kesenjangan *Train–CV*, Biaya Komputasi *Single-Fit*, & Keterjelasan:** `LogisticRegression (C=0,3)` memiliki *gap Train–CV AP* terkecil di antara model pembelajar prediktif (`+0,0256` vs `+0,0555` pada GB; di luar `DummyClassifier` konstan `0,0000`), median waktu *single-fit* satu estimator terpilih di *Dev-only benchmark* `22,2×` lebih cepat daripada GB (`0,1238` vs `2,7504` detik, belum termasuk biaya pencarian *Nested-CV*), serta bobot *log-odds* yang mudah dijelaskan.
4. **Ambang Evaluasi `0,50`:** Ambang `0,50` pada laporan digunakan semata-mata sebagai ambang evaluasi operasional standar dan **bukan** ambang optimal untuk kuota layanan konseling kampus (kapasitas layanan tidak dimodelkan).

**Keputusan Akhir:** Regresi Logistik (`C = 0,3`) dipertahankan sebagai **model acuan penelitian** murni berdasarkan bukti *Development Set* (`n = 3.539`) karena kompromi yang seimbang antara kualitas diskriminasi, stabilitas, kedekatan *slope/intercept* kalibrasi, keterjelasan parameter, dan biaya komputasi. Skor evaluasi deskriptif pada partisi uji historis (`n = 885`, `AP = 0,8328`) **tidak digunakan** sebagai alasan atau dasar pemilihan model final, dan pemilihan ini tidak dimaknai sebagai keunggulan universal atas seluruh metode ansambel pohon.
