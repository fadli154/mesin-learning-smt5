# Audit Reproduksibilitas (`REPRODUCIBILITY_AUDIT.md`)

**Lingkup:** Paket `UAS/output/reproducibility/`, notebook [05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb](../../05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb), bukti provenance P11–P14 terbundel (`../provenance/bundled_p11_p14_evidence/`), serta keluaran eksperimen aktif `experiments/final/` dan `experiments/harmonized_nested_cv/`.  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **TECHNICAL_PASS** *(terverifikasi pada Windows 11 / Python 3.14.5 / scikit-learn 1.9.1; berkas `config/requirements.txt` disediakan untuk instalasi lintas versi Python 3.11–3.14, tetapi reproduksi angka identik bit-level terikat pada `requirements-lock.txt` dan belum diklaim identik lintas versi `scikit-learn` seperti 1.8.0 tanpa eksekusi ulang penuh)*

---

## 1. Pengujian Otomatis & Validasi Terstruktur

| Komponen | Hasil Aktual Terukur | Status |
|---|---|---|
| `python scripts\download_data.py` | Memverifikasi UCI `#697` LF SHA-256 `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71` | **PASS** |
| `pytest tests\ -v` | `6 passed` (`test_data.py`, `test_features.py`, `test_pipeline.py`) | **PASS** |
| `python scripts\verify_reproduction.py` | `9/9 PASS` (`TECHNICAL_AND_STRICT_PARITY_PASS`, *preflight* `environment.json`, `max_diff_live = 0,000e+00 <= 1,0e-06` pada lingkungan terkunci tanpa memperlebar toleransi; menghasilkan `NOT_VERIFIABLE_ENVIRONMENT_MISMATCH` jika versi pustaka berbeda, didokumentasikan pada `INDEPENDENT_ENVIRONMENT_VERIFICATION.md`) | **PASS (Lingkungan Terkunci)** |
| `python scripts\audit_mlp_warnings.py` | `MLP ES = 0,793905` (`EARLY_STOPPING_TRIGGERED`, `0` warning, `n_iter [24,35,30,29,30]`); `MLP no-ES = 0,789795` (`MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING`, `120` inner + `5` outer = `125` `ConvergenceWarning` di `max_iter=300`, `diff vs CSV = 0,0`) | **PASS (Audit Jujur)** |
| `python scripts\validate_claim_evidence.py` | Pemeriksaan substantif 10 kriteria pada `17` klaim dengan status 5 tingkat (`11 PASS`, `4 PARTIAL`, `2 MANUAL_REVIEW_REQUIRED`, `0 NOT_VERIFIABLE`, `0 FAIL`), termasuk `.docx`, `.md`, & cakupan pembanding SD `RandomForest` (`CLAIM_EVIDENCE_VALIDATION.md`) | **11 PASS / 4 PARTIAL / 2 MANUAL** |
| `python scripts\final_corrective_validation.py` | `8/8 PASS`: *live Restart Kernel & Run All* pada salinan *notebook*, sinkronisasi generator -> `.md`/`.docx`/`.pdf`, ketiadaan kontradiksi protokol/provenance/`0` path pribadi, pembatas metrik `gap`/`SD`/`single-fit`/`Enrolled`, serta kebersihan folder `experiments/` (`FINAL_CORRECTIVE_VALIDATION.md`) | **PASS (Regresi Teknis)** |
| `python scripts\run_full_pipeline.py --mode verify-and-rebuild` | Menjalankan Fase `A1..A3` -> `B..E` (`REUSE_OF_VERIFIED_ARTIFACTS` dicatat jujur; tersedia `--mode full-rerun` untuk hitung ulang penuh) -> `F` (gambar/tabel) -> `G_H` (build + *fresh-kernel notebook*) -> `I_J` (MD/DOCX) -> `K` (ekspor PDF Word COM `15` hlm) -> `L..M` (validator) -> `N` (pembersihan cache & `--build-zip`) dalam `237,31` dtk, exit `0` | **PASS** |
| Kebersihan Pengemasan & Keamanan | `0` berkas `__pycache__`/`.pytest_cache`/`.pyc`/`.ipynb_checkpoints`, `0` berkas eksperimen lama/`214 param` di folder aktif (`COEFFICIENT_PROVENANCE_AUDIT.md`), `0` PII/kredensial, `0` path absolut pribadi pada `96+` berkas aktif; `Pertemuan 11–14`, `dataset-asli.csv`, `UAS/Template.docx` utuh | **PASS** |
