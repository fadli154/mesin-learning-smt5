# Audit Reproduksibilitas (`REPRODUCIBILITY_AUDIT.md`)

**Lingkup:** Paket `UAS/output/reproducibility/`, notebook [05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb](file:///c:/fadli/smt5/mesin-learning/UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb), serta keluaran eksperimen `experiments/final/` dan `experiments/harmonized_nested_cv/`.  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **TECHNICAL_PASS** *(terverifikasi pada Windows 11 / Python 3.14.5 / scikit-learn 1.9.1; lintas OS seperti Google Colab/Linux tidak diklaim sebelum diuji pada platform tersebut)*

---

## 1. Pengujian Otomatis & Validasi Terstruktur

| Komponen | Hasil Aktual Terukur | Status |
|---|---|---|
| `python scripts\download_data.py` | Memverifikasi UCI `#697` LF SHA-256 `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71` | **PASS** |
| `pytest tests\ -v` | `6 passed` (`test_data.py`, `test_features.py`, `test_pipeline.py`) | **PASS** |
| `python scripts\verify_reproduction.py` | `7/7 PASS` (`TECHNICAL_PASS`, tanpa assertion bias model mengalahkan baseline) | **PASS** |
| `python scripts\audit_mlp_warnings.py` | `MLP ES = 0,793905` (`EARLY_STOPPING_TRIGGERED`, `0` warning, `n_iter [24,35,30,29,30]`); `MLP no-ES = 0,789795` (`MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING`, `120` inner + `5` outer = `125` `ConvergenceWarning` di `max_iter=300`, `diff vs CSV = 0,0`) | **PASS (Audit Jujur)** |
| `python scripts\validate_claim_evidence.py` | `17/17` klaim seragam `11` kolom, `100%` path, CSV/JSON & anchor `Tabel`/`Gambar` di MD tervalidasi -> `PASS` (`CLAIM_EVIDENCE_VALIDATION.md`) | **PASS** |
| `python scripts\final_corrective_validation.py` | Validasi konsistensi terminologi, pemisahan CV, pembagian warning MLP, rasio benchmark `Dev-only`, & `.md`/`.docx`/`.pdf` -> `PASS` (`FINAL_CORRECTIVE_VALIDATION.md`) | **PASS** |
| Eksekusi *Fresh Kernel* Notebook UAS | `30` sel (`11` kode `[1]`..`[11]`), `0` error, `0` `TODO`, **tanpa** `warnings.filterwarnings("ignore", category=UserWarning)`, memisahkan jelas eksekusi *live* vs hasil skrip eksternal | **PASS** |
| Kebersihan Path & Keamanan | `0` kredensial/PII, `0` path absolut pribadi pada skrip aktif; `Pertemuan 11–14`, `dataset-asli.csv`, `UAS/Template.docx` utuh tak berubah | **PASS** |
