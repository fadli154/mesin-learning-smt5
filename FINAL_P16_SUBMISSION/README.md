# FINAL_P16_SUBMISSION — Pertemuan 16 & UAS Pembelajaran Mesin

**Mahasiswa:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Status Artikel:** `NOT SUBMITTED` (Jurnal sasaran terverifikasi: *KONSTELASI*, SINTA 4, ID `11794`)

## Struktur Paket

- `01_ARTIKEL/`: Artikel UAS final (PDF & DOCX metadata bersih) + `TEMPLATE_JURNAL.docx`.
- `02_ARTIFACTS/artefak-p16-github/`: Repositori modular siap GitHub (`configs/default.yaml`, `src/`, `scripts/`, `tests/`, 4 `notebooks/` bebas fallback, `reports/tables/`, 5 gambar artikel `reports/figures/article_fig01..05.png`, `docs/`).
- `03_P16_DOCUMENTS/`: Luaran wajib P16 (`Refleksi_P16.pdf`, `Checklist_P16.pdf`, `Status_Artikel_dan_Revisi_P16.pdf`, `VIVA_GUIDE.md`).
- `04_EVIDENCE/`: Bukti audit akhir (`FINAL_AUDIT.md`, `CLAIMS_EVIDENCE_MATRIX.csv`, `REFERENCE_VERIFICATION.csv`, `ARTICLE_FIGURE_TRACEABILITY.csv`, `TEST_RESULTS.md`, `REVISION_LOG.md`).

## Cara Menjalankan Ulang dari Nol

```bash
cd 02_ARTIFACTS/artefak-p16-github
python -m venv .venv
# Windows: .venv\Scripts\Activate.ps1 | Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt && pip install -e .
python scripts/download_data.py
python scripts/run_experiments.py
python scripts/evaluate.py
python scripts/generate_reports.py
pytest -q
```
