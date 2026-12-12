# Catatan Perubahan Final (`FINAL_CHANGELOG.md`)

**Tanggal:** 2026-12-12  
**Basis Pembanding:** Arsip pra-penyempurnaan di `UAS/output/archive/pre_refinement_v2/` (`pre_refinement_v2_sha256.csv`).

---

1. **Klaim Statistik & Pembahasan Model (`build_uas_manuscript.py`, `build_uas_notebook.py`, `SCIENTIFIC_AUDIT.md`):**
   - Menghapus frasa `"tidak memberikan peningkatan bermakna"`, `"terbukti"`, dan implikasi uji signifikansi statistik.
   - Menyatakan selisih `GradientBoosting` (`0,8226 ± 0,0229`) vs `LogisticRegression (C=0,3)` (`0,8219 ± 0,0218`) sebesar `+0,0008 ± 0,0133` secara deskriptif (`GB` menang `2/5` fold vs `LogReg` `3/5` fold), dengan catatan 5 lipatan CV tidak saling bebas dan penelitian tidak menjalankan uji inferensial formal.
2. **Validitas Perbandingan Tuning (`MODEL_COMPARABILITY_AUDIT.md`, `Artikel_Ilmiah_UAS_Final.docx`):**
   - Mengganti kesan penyetaraan anggaran menjadi **keseragaman protokol *5×3 Nested Cross-Validation*** (`outer 5-fold`, `inner 3-fold`, `Pipeline`, scoring `AP`), sambil menegaskan anggaran kandidat berbeda (`6` LogReg, `24` DT, `18` RF, `24` GB, `8` MLP).
3. **Audit Warning & Konvergensi MLP Tanpa Penindasan (`evaluation.py`, `audit_mlp_warnings.py`, `build_uas_notebook.py`):**
   - Menghapus `warnings.filterwarnings("ignore", category=UserWarning)` dari notebook dan merekam `ConvergenceWarning` terstruktur di `evaluation.py`.
   - Menjalankan `audit_mlp_warnings.py` (`Dev-only`, nol akses `X_test`): `MLP (ES)` mencatat `0` `ConvergenceWarning` (`n_iter = [24, 35, 30, 29, 30]`, `Mean CV AP = 0,7939`), sedangkan `MLP (no-ES)` memicu `125` `ConvergenceWarning` di seluruh `125` *fit* pada `max_iter = 300` (`best_estimator_converged = False` di 5/5 lipatan, `Train AP = 0,9955`, `CV AP = 0,7898`, `Brier = 0,1437`) dan dinyatakan tidak optimal.
4. **Kalibrasi Berimbang, Provenance `C = 0,3`, & Ambang `0,50` (`FINAL_MODEL_SELECTION.md`, `model_card.md`, Naskah):**
   - Menyeimbangkan narasi kalibrasi (`GB` unggul tipis di `Brier` `0,1194` & `ECE-10` `0,0121`; `LogReg` lebih dekat ideal di `slope` `0,9817` & `intercept` `-0,0128`).
   - Mengungkapkan asal historis `C = 0,3` dari P12 (melibatkan partisi uji historis) beserta konfirmasi internal `4/5` lipatan pada `Development-only 5×3 Nested-CV`. Menegaskan ambang `0,50` bukan ambang optimal kuota layanan konseling.
5. **Perbaikan Studi Kasus `#117` dan `#535` (`Tabel 5`, `Subbab 3.3`, `Subbab 3.5`, `model_card.md`):**
   - Menghapus `"berhasil bangkit"` / `"berhasil pulih"` pada `#117` (perkembangan pasca-Sem. 1 tidak teramati di fitur) dan `"berprestasi 0"` pada `#535` (`False Positive` definisi target operasional di bawah *right-censoring*).
6. **Matriks Klaim & Validator Path Otomatis (`04_CLAIM_EVIDENCE_MATRIX.csv`, `validate_claim_evidence.py`, `CLAIM_EVIDENCE_VALIDATION.md`):**
   - Memperbaiki seluruh path agar eksplisit relatif terhadap `UAS/`, memperbaiki pengutipan 11 kolom CSV, dan menambahkan validator otomatis (`17/17` klaim, `0` path hilang -> `PASS`).
7. **Klasifikasi 25 Referensi & Penataan Persis `Template.docx` (`05_REFERENCE_AUDIT.md`, `build_uas_manuscript.py`, `FORMATTING_AUDIT.md`):**
   - Menambahkan tabel klasifikasi verifikasi 25 rujukan (`[8]`, `[23]`, `[24]` sumber penuh; 22 rujukan lain terverifikasi metadata/abstrak resmi).
   - Menetapkan jarak paragraf persis `Template.docx` (`79,4 / 28,4 / 6,0 pt` + jeda `10 mm` sebelum `1. Pendahuluan`), mengetatkan abstrak (`191` ID / `180` EN kata isi), mempertahankan panjang `15` halaman Word COM.
8. **Audit Kepatuhan Jujur & Daftar Tindakan Penulis (`UAS_COMPLIANCE_AUDIT.md`, `REMAINING_AUTHOR_ACTIONS.md`):**
   - Memperbarui rekap kepatuhan secara jujur menjadi `5 PASS`, `4 PARTIAL` (`UAS-01`, `UAS-05`, `UAS-06`, `UAS-09`), `0 NOT MET`, `0 NOT VERIFIABLE`, `1 NOT APPLICABLE` (`UAS-10`), disertai daftar tindakan yang harus dikonfirmasi langsung oleh penulis.
