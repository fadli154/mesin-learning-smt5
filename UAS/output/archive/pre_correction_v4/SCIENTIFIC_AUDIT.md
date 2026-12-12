# Audit Kualitas Ilmiah dan Metodologi (`SCIENTIFIC_AUDIT.md`)

**Naskah:** `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` (dan `.pdf` / `.md`)  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **PASS (keterbatasan historis, konvergensi MLP, dan ketidaksamaan anggaran tuning dilaporkan jujur)**

---

## 1. Pemeriksaan Validitas Metodologi & Batas Klaim

| Aspek Pemeriksaan | Status | Evaluasi Kritis & Bukti Terverifikasi |
|---|:---:|---|
| **Klaim Statistik & Perbandingan Model** | **PASS** | Selisih `GradientBoosting` (`0,8226 ± 0,0229`) dan `LogisticRegression (C=0,3)` (`0,8219 ± 0,0218`) dilaporkan secara deskriptif (`+0,0008 ± 0,0133`; `GB` menang `2/5` fold vs `LogReg` `3/5` fold), disertai penegasan bahwa 5 lipatan CV tidak saling bebas dan uji inferensial formal tidak dilakukan. Frasa `"tidak memberikan peningkatan bermakna"` / `"terbukti"` telah dihapus. |
| **Komparabilitas *Tuning*** | **PASS** | Protokol *5×3 Nested-CV* dijelaskan sebagai **keseragaman protokol nested cross-validation** (`outer 5-fold`, `inner 3-fold`, `Pipeline`, scoring `AP`, `SEED=42`), bukan kesamaan anggaran kandidat (`6` vs `24` vs `18` vs `24` vs `8` kandidat). |
| **Audit Status Penghentian & *Internal Val* MLP** | **PASS** | `MLP (ES)` (`0,7939 ± 0,0127`) dicatat berstatus `EARLY_STOPPING_TRIGGERED` pada `24–35` iterasi tanpa peringatan (penghentian validasi internal, bukan bukti konvergensi matematis) dan melibatkan `10%` validasi internal di dalam *fit* prapemrosesan lipatan latih luar. `MLP (no-ES)` (`0,7898 ± 0,0195`) berstatus `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING` dengan `120` peringatan kandidat dalam + `5` refit luar = `125` (`n_iter = 300/300`, `Train AP = 0,9955`, `Brier = 0,1437`) dan tidak diklaim optimal. |
| **Kalibrasi OOF Seimbang & Provenance `C=0,3`** | **PASS** | `GradientBoosting` sedikit lebih baik pada `Brier` (`0,1194` vs `0,1198`) dan `ECE-10` (`0,0121` vs `0,0165`); `LogisticRegression (C=0,3)` lebih dekat ideal pada `slope` (`0,9817` vs `1,0682`) dan `intercept` (`-0,0128` vs `+0,0527`). Provenance `C=0,3` dari P12 diungkapkan jujur dan dikonfirmasi internal oleh `4/5` lipatan *Development Nested-CV*. Ambang `0,50` dijelaskan sebagai ambang evaluasi operasional, bukan ambang kuota konseling. |
| **Posisi Partisi Uji Historis (`n = 885`)** | **PASS (pengungkapan jujur)** | Partisi `n = 885` dilabeli tegas sebagai *perbandingan deskriptif pada partisi uji historis*, bukan *blind test* independen baru maupun validasi eksternal. |
| **Studi Kasus Kesalahan Faktual (`#117`, `#535`, `#801`, `#38`)** | **PASS** | Kasus `#117` dihapus klaim `"berhasil bangkit"` dan dinyatakan perkembangan pasca-Sem. 1 tidak teramati di fitur; kasus `#535` dihapus frasa `"berprestasi 0"` dan dijelaskan sebagai *False Positive* menurut definisi target operasional di bawah *right-censoring*. |
