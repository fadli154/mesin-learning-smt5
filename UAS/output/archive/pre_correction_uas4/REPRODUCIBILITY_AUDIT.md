# Audit Reproduksibilitas (`REPRODUCIBILITY_AUDIT.md`)

**Lingkup:** Paket `UAS/output/reproducibility/`, notebook [05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb](file:///c:/fadli/smt5/mesin-learning/UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb), serta keluaran eksperimen aktif `experiments/final/` dan `experiments/harmonized_nested_cv/`.  
**Tanggal Audit:** 2026-12-12  
**Status Keseluruhan:** **TECHNICAL_PASS** *(terverifikasi pada Windows 11 / Python 3.14.5 / scikit-learn 1.9.1; berkas `config/requirements.txt` disediakan untuk instalasi lintas versi Python 3.11–3.14, tetapi reproduksi angka identik bit-level terikat pada `requirements-lock.txt` dan belum diklaim identik lintas versi `scikit-learn` seperti 1.8.0 tanpa eksekusi ulang penuh)*

---

## 1. Pengujian Otomatis & Validasi Terstruktur

| Komponen | Hasil Aktual Terukur | Status |
|---|---|---|
| `python scripts\download_data.py` | Memverifikasi UCI `#697` LF SHA-256 `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71` | **PASS** |
| `pytest tests\ -v` | `6 passed` (`test_data.py`, `test_features.py`, `test_pipeline.py`) | **PASS** |
| `python scripts\verify_reproduction.py` | `7/7 PASS` (`TECHNICAL_PASS`, tanpa assertion bias model mengalahkan baseline) | **PASS** |
| `python scripts\audit_mlp_warnings.py` | `MLP ES = 0,793905` (`EARLY_STOPPING_TRIGGERED`, `0` warning, `n_iter [24,35,30,29,30]`); `MLP no-ES = 0,789795` (`MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING`, `120` inner + `5` outer = `125` `ConvergenceWarning` di `max_iter=300`, `diff vs CSV = 0,0`) | **PASS (Audit Jujur)** |
| `python scripts\validate_claim_evidence.py` | `17/17` klaim seragam `11` kolom lulus pemeriksaan path, keterbacaan CSV/JSON, penempatan token angka pada blok seksi/tabel `.md`, dan asersi seluruh angka sumber (`CLAIM_EVIDENCE_VALIDATION.md`; bukan klaim pembuktian semantik bahasa alami menyeluruh) | **PASS (Cakupan Terbatas Terdokumentasi)** |
| `python scripts\final_corrective_validation.py` | `8/8 PASS`: *live Restart Kernel & Run All* pada salinan *notebook*, sinkronisasi generator -> `.md`/`.docx`/`.pdf`, ketiadaan kontradiksi protokol/provenance, pembatas metrik `gap`/`SD`/`single-fit`/`Enrolled`, serta kebersihan folder `experiments/` (`FINAL_CORRECTIVE_VALIDATION.md`) | **PASS (Regresi Teknis)** |
| Kebersihan Pengemasan & Keamanan | `0` berkas eksperimen lama/`214 param` di folder aktif (`experiments/` root bersih; salinan tahap 1 diarsipkan ke `archive/legacy_experiments_stage1_root/`), `0` PII/kredensial, `0` path absolut pribadi pada skrip aktif; `Pertemuan 11–14`, `dataset-asli.csv`, `UAS/Template.docx` utuh | **PASS** |
