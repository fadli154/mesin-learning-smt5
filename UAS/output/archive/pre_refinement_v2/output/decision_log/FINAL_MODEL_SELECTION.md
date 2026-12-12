# Log Keputusan Pemilihan Model Final (`FINAL_MODEL_SELECTION.md`)

**Tanggal Keputusan Terkonsolidasi:** 2026-12-12  
**Landasan Keputusan:** **Evaluasi *5-Fold Stratified Cross-Validation* pada *Development Set* (`n = 3.539`, `SEED = 42`)**, *OOF Calibration* pada *Development Set*, serta *Dev-Only Repeated Timing Benchmark* (`n_fit = 2.831, n_pred = 708`).  
**Pengungkapan Praregistrasi:** Tidak terdapat protokol praregistrasi sebelum eksperimen P11–P12 dijalankan di masa lalu; namun, pemilihan model lintas keluarga pada proyek UAS ini dikunci semata-mata berdasarkan bukti *Development Set* tanpa memakai metrik *Test Set* sebagai kriteria seleksi.

---

## 1. Ringkasan Kandidat & Bukti Komparatif pada *Development Set* (`n = 3.539`)

| Kandidat Perwakilan Keluarga | Mean CV AP ± SD | Selisih vs LogReg C=0,3 (Fold Menang/Kalah) | Gap Train–CV AP | OOF Brier | OOF ECE-10 | Cal. Slope (Ideal=1,0) | Median Fit Dev-Only (dtk) | Keterjelasan |
|---|---:|---|---:|---:|---:|---:|---:|---|
| `DummyClassifier (prior)` | `0,3213 ± 0,0007` | — | `0,0000` | — | — | — | `0,0393` | Trivial (tanpa fitur) |
| **`LogisticRegression (C=0,3, P12)` [Dipilih]** | `0,8219 ± 0,0218` | Acuan (`0,0000`) | **`+0,0256`** | `0,1198` | `0,0165` | **`0,9817`** | **`0,1238`** | **Tinggi (bobot log-odds aditif)** |
| `LogisticRegression (Harmonized Nested-CV)` | `0,8216 ± 0,0219` | `C=0,3` terpilih di 4/5 fold | `+0,0272` | — | — | — | — | Tinggi |
| `DecisionTree (Nested-CV)` | `0,7492 ± 0,0232` | `-0,0727 ± 0,0268` (0 / 5) | `+0,0803` | `0,1414` | `0,0483` | `0,3551` | `0,0840` | Sedang (pohon besar tak stabil) |
| `RandomForest (Nested-CV)` | `0,8145 ± 0,0107` | `-0,0074 ± 0,0237` (1 / 4) | `+0,1404` | `0,1237` | `0,0251` | `1,0973` | `1,3562` (`11,0×`) | Rendah–Sedang (200 pohon) |
| `GradientBoosting (Nested-CV)` | **`0,8226 ± 0,0229`** | `+0,0008 ± 0,0133` (**2 / 3**) | `+0,0555` | **`0,1194`** | **`0,0121`** | `1,0682` | `2,7504` (`22,2×`) | Rendah–Sedang (200 pohon) |
| `MLPClassifier ((32,) ReLU, ES)` | `0,7939 ± 0,0127` | `-0,0280 ± 0,0207` (1 / 4) | `+0,0409` | `0,1303` | `0,0168` | `1,0948` | `0,6655` (`5,4×`) | Rendah (kotak hitam) |

*(Catatan: `MLPClassifier Harmonized Nested-CV no-ES` menghasilkan `Mean CV AP = 0,7898 ± 0,0195` dengan `Train AP = 0,9955` dan `ConvergenceWarning` pada `max_iter=300`.)*

---

## 2. Alasan Keputusan Multi-Kriteria (*Trade-Off*)

1. **Kinerja Peringkat (*AP* & *ROC-AUC*):** `GradientBoosting (Nested-CV)` memiliki angka rata-rata CV AP numerik tertinggi (`0,8226 ± 0,0229`), unggul tipis `+0,0008 ± 0,0133` poin AP di atas `LogisticRegression (C=0,3)` (`0,8219 ± 0,0218`). Namun, selisih ini hanya sekitar `3,7%` dari simpangan baku antar-lipatan (`0,0218`), `GradientBoosting` justru lebih rendah daripada Regresi Logistik pada **3 dari 5 *outer fold***, dan tidak terdapat uji hipotesis inferensial yang membuktikan perbedaan tersebut bermakna secara statistik.
2. **Kalibrasi Probabilitas OOF (*Development Set*):** Keduanya setara erat pada kalibrasi (`OOF Brier`: `0,1194` vs `0,1198`), namun `LogisticRegression (C=0,3)` menunjukkan kemiringan kalibrasi paling mendekati ideal (`calibration_slope = 0,9817`, `intercept = -0,0128`, `ECE-10 = 0,0165`).
3. **Kesenjangan Generalisasi (*Overfitting*) & Efisiensi:** `LogisticRegression (C=0,3)` memiliki *gap Train–CV AP* paling rapat (`+0,0256` vs `+0,0555` pada GB dan `+0,1404` pada RF) serta median waktu *single-fit* pada sub-split Dev-only hanya `0,1238` detik (`22,2×` lebih cepat daripada GB *tuned* `2,7504` detik, tanpa menghitung beban pencarian *grid* bersarang ~27–30 detik per *fold*).
4. **Interpretabilitas Operasional:** Untuk skrining pendampingan akademik oleh dosen wali (`human-in-the-loop`), `LogisticRegression (C=0,3)` menyediakan bobot *log-odds* aditif yang transparan per fitur.

**Keputusan Akhir:** `LogisticRegression (C = 0,3, solver = 'lbfgs', penalti L2)` di dalam `Pipeline(ColumnTransformer)` dipilih sebagai **model acuan utama** bukan karena selalu memiliki skor CV tertinggi di setiap metrik, melainkan karena merupakan **kompromi paling seimbang (*parsimonious trade-off*)** antara kesetaraan diskriminasi dengan *Gradient Boosting*, kalibrasi probabilitas yang sangat rapat, generalisasi stabil, efisiensi komputasi, dan keterjelasan langsung bagi pemangku kepentingan akademik.

## 3. Batas Keputusan
- Pemilihan berlaku pada konfigurasi dan ruang fitur 28 variabel akhir Semester Pertama dataset UCI `#697`.
- Pengambilan keputusan tidak menggunakan *Test Set* (`n = 885`), yang tetap hanya disajikan secara terpisah sebagai perbandingan deskriptif historis setelah keputusan ini ditetapkan.
