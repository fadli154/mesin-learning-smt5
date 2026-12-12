# Verifikasi Lingkungan & Paritas Numerik Ketat (`INDEPENDENT_ENVIRONMENT_VERIFICATION.md`)

**Tanggal Verifikasi:** 2026-12-12  
**Batas Toleransi Paritas Numerik Ketat (*Strict Numerical Parity*):** `1,0e-06` (**tidak dilonggarkan**)

---

## 1. Perbandingan Lingkungan Terkunci vs Lingkungan Audit Independen

| Komponen | Lingkungan Terkunci Peneliti (`environment.json` / `requirements-lock.txt`) | Lingkungan Audit Independen Eksternal (Dilaporkan Reviewer) |
|---|---|---|
| **Sistem Operasi** | `Windows 11 (AMD64, 10.0.26300)` | Lingkungan terisolasi reviewer |
| **CPU** | `AMD Ryzen 7 7435HS (16 logical cores)` | Perangkat uji reviewer |
| **Python** | **`3.14.5`** | **`3.13.5`** *(berbeda)* |
| **scikit-learn** | **`1.9.1`** | **`1.8.0`** *(berbeda)* |
| **NumPy** | `2.4.4` | Versi pendamping `Python 3.13.5` |
| **Pandas** | `3.0.6` | Versi pendamping `Python 3.13.5` |
| **SciPy** | `1.17.1` | Versi pendamping `Python 3.13.5` |
| **pytest / nbclient / python-docx** | `9.2.0` / `0.11.0` / `1.2.0` | Kompatibel `requirements.txt` |

---

## 2. Kebijakan Environment Preflight & Hasil Aktual

Skrip `output/reproducibility/scripts/verify_reproduction.py` serta Bagian 9 `05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` kini menjalankan **Environment Preflight** terhadap `reproducibility/environment.json` sebelum mengevaluasi paritas numerik ketat (`1,0e-06`):

1. **Hasil Aktual pada Lingkungan Terkunci (`Windows 11`, `Python 3.14.5`, `scikit-learn 1.9.1`):**
   - `pytest tests -v`: **`6/6 PASS`**
   - `verify_reproduction.py`: **`TECHNICAL_AND_STRICT_PARITY_PASS`** (`max_diff_live = 0.000e+00 <= 1.0e-06` pada model deterministik dasar)
   - `run_full_pipeline.py --mode verify-and-rebuild`: **Lulus seluruh tahap `PHASE_A` s.d. `PHASE_N`** (termasuk pembangunan ulang tabel/gambar, eksekusi *fresh-kernel notebook*, pembangunan `.md`/`.docx`, ekspor PDF `15` halaman via Microsoft Word COM, `validate_claim_evidence.py`, dan `final_corrective_validation.py`).

2. **Perlakuan Jujur pada Lingkungan yang Berbeda (`Python 3.13.5` / `scikit-learn 1.8.0`):**
   - Pada `scikit-learn 1.8.0`, perbedaan internal implementasi numerik/ensembling menghasilkan deviasi `max_diff_live ≈ 4,656e-05` pada pemeriksaan `live CV` model `MODELS_FAST` (melampaui ambang ketat `1,0e-06`).
   - Sesuai disiplin ilmiah, **toleransi `1,0e-06` TIDAK diperlebar** untuk menyembunyikan perbedaan lingkungan tersebut.
   - Ketika `check_environment_preflight()` mendeteksi ketidaksesuaian versi Python/`scikit-learn`/`numpy`/`scipy`, skrip tetap memverifikasi integritas SHA-256 dataset, skema 28 fitur, pencegahan *leakage*, dan keabsahan rentang metrik `[0, 1]`, tetapi memberi status paritas numerik ketat sebagai:
     **`NOT_VERIFIABLE_ENVIRONMENT_MISMATCH`** (bukan `PASS`).

---

## 3. Batasan Reproduksibilitas Lintas-Platform

- Reproduksi *bit-level* / `<= 1e-6` terhadap CSV tersimpan hanya terverifikasi pada lingkungan terkunci `Python 3.14.5` + `scikit-learn 1.9.1` (`requirements-lock.txt`).
- Ekspor PDF otomatis `PHASE_K` menggunakan otomasi COM Microsoft Word 16.0 di Windows; pada Linux/macOS tanpa Microsoft Word, tahap ekspor PDF dicatat jujur sebagai `SKIPPED`.
