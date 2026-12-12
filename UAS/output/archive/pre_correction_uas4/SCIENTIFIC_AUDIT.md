# Audit Kualitas Ilmiah dan Metodologi (`SCIENTIFIC_AUDIT.md`)

**Naskah:** `UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx` (dan `.pdf` / `.md`)  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **PASS (keterbatasan historis, provenance `C=0,3`, status penghentian MLP, efek prevalensi, dan ketidaksamaan anggaran tuning dilaporkan jujur)**

---

## 1. Pemeriksaan Validitas Metodologi & Batas Klaim

| Aspek Pemeriksaan | Status | Evaluasi Kritis & Bukti Terverifikasi |
|---|:---:|---|
| **Klaim Statistik & Perbandingan Model** | **PASS** | Selisih `GradientBoosting` (`0,8226 ± 0,0229`) dan `LogisticRegression (C=0,3)` (`0,8219 ± 0,0218`) dilaporkan deskriptif (`+0,0008 ± 0,0133`; `GB` unggul `2/5` lipatan vs `LogReg` `3/5`), dengan penegasan bahwa lipatan CV tidak saling bebas dan uji inferensial formal tidak dilakukan. |
| **Komparabilitas *Tuning*** | **PASS** | *5×3 Nested-CV* dijelaskan sebagai keseragaman protokol (`outer 5-fold`, `inner 3-fold`, `Pipeline`, scoring `AP`, `SEED=42`), bukan kesamaan anggaran kandidat (`6` vs `24` vs `18` vs `24` vs `8`). |
| **Pemisahan Protokol MLP** | **PASS** | `MLP (ES)` pada CV utama memakai konfigurasi tetap (tidak menjalani *Nested-CV*), berstatus `EARLY_STOPPING_TRIGGERED` pada `24–35` iterasi tanpa peringatan (penghentian validasi internal, bukan bukti konvergensi matematis). `MLP (no-ES)` hanya muncul pada protokol tambahan *5×3 Nested-CV*, berstatus `MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING` (`120` inner + `5` outer = `125` peringatan; `Train AP 0,9955`, `CV AP 0,7898 ± 0,0195`, `Brier 0,1437`). Klaim lama "MLP berprotokol Nested Cross-Validation" sudah dihapus dari generator notebook. |
| **Provenance `C = 0,3`** | **PASS (pengungkapan jujur)** | Kandidat `C = 0,3` berasal dari P12 yang melibatkan partisi uji historis `n = 885`. Naskah, notebook, model card, dan audit kepatuhan tidak lagi menyatakan bahwa seluruh pemilihan model murni berasal dari *Development Set*; yang dinyatakan adalah evaluasi komparatif tahap UAS dan konfirmasi internal *5×3 Nested-CV* (`C = 0,3` terpilih pada `4/5` lipatan luar) dijalankan di *Development Set*. |
| **Kalibrasi OOF Seimbang** | **PASS** | `GradientBoosting` sedikit lebih rendah pada `Brier` (`0,1194` vs `0,1198`) dan `ECE-10` (`0,0121` vs `0,0165`); `LogisticRegression (C=0,3)` lebih dekat ideal pada `slope` (`0,9817` vs `1,0682`) dan `intercept` (`-0,0128` vs `+0,0527`). Ambang `0,50` dijelaskan sebagai ambang evaluasi operasional. |
| **Interpretasi `gap`, `SD`, dan Waktu Komputasi** | **PASS** | *Gap Train–CV* `+0,0256` (LogReg) dan SD `0,0107` (RF tuned) dibatasi sebagai nilai terkecil **di antara model pembelajar prediktif**, karena `DummyClassifier` konstan memiliki gap ≈ `0,0000` dan SD `0,0007`. Rasio `22,2×` (`2,7504` vs `0,1238` dtk) dinyatakan sebagai median waktu *single-fit* satu estimator berparameter terpilih pada *Dev-only benchmark*, di luar total biaya pencarian *Nested-CV*. |
| **Sensitivitas Tanpa `Enrolled`** | **PASS** | Penghapusan `Enrolled` menaikkan prevalensi positif dari `32,12%` menjadi `39,15%`, sehingga `DummyClassifier` sendiri naik dari `0,3213` menjadi `0,3915` (`+0,0702`). Kenaikan *AP* `0,09–0,13` poin dinyatakan sebagai gabungan pergeseran prevalensi dan berkurangnya ambiguitas penyensoran kanan, bukan bukti model menjadi lebih unggul. |
| **Posisi Partisi Uji Historis (`n = 885`)** | **PASS (pengungkapan jujur)** | Dilabeli sebagai perbandingan deskriptif historis, bukan *blind test* independen maupun validasi eksternal. |
| **Studi Kasus Kesalahan (`#117`, `#535`, `#801`, `#38`)** | **PASS** | Deskripsi faktual berbasis fitur terekam; tidak mengarang penyebab putus studi (`#801`) maupun pemulihan pasca-Sem. 1 (`#117`); `#535` dimaknai sebagai *False Positive* definisi target operasional di bawah *right-censoring*. |
