# FINAL_P16_SUBMISSION — Pertemuan 16 & UAS Pembelajaran Mesin

**Mahasiswa:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN SMH Banten)  
**Status Artikel:** `NOT SUBMITTED` (Jurnal sasaran: *KONSTELASI*, SINTA 4, ID `11794`)

## Struktur Paket

- `01_ARTIKEL/classroom_author_version/`: Artikel versi penulis (`ARTICLE_CLASSROOM_AUTHOR_VERSION.docx` & `.pdf`) untuk pengumpulan Classroom.
- `01_ARTIKEL/journal_anonymized_version/`: Artikel versi anonim (`ARTICLE_JOURNAL_ANONYMIZED.docx` & `.pdf`) untuk persiapan *double-blind peer review* jurnal.
- `01_ARTIKEL/TEMPLATE_JURNAL.docx`: Template resmi jurnal KONSTELASI.
- `02_ARTIFACTS/artefak-p16-github/`: Repositori modular siap GitHub beserta dataset UCI `#697` (CC BY 4.0) di `data/raw/dataset_uci_697.csv` agar dapat diuji secara **offline** langsung setelah ekstraksi, plus `scripts/download_data.py` untuk pengunduhan ulang dari UCI.
- `03_P16_DOCUMENTS/`: Refleksi P16, Checklist P16, dan Status Artikel & Revisi (masing-masing dalam format PDF dan DOCX sumber) + `VIVA_GUIDE.md`.
- `04_EVIDENCE/`: Seluruh bukti audit (`FINAL_AUDIT.md`, `CLAIMS_EVIDENCE_MATRIX.csv`, `REFERENCE_VERIFICATION.csv`, `ARTICLE_FIGURE_TRACEABILITY.csv`, `DOCUMENT_METADATA_AUDIT.csv`, `JOURNAL_REQUIREMENTS_AUDIT.md`, `pytest_report.txt`, `TEST_RESULTS.md`, `REVISION_LOG.md`).

## Cara Menjalankan Pengujian Langsung (Offline) Setelah Ekstraksi ZIP

```bash
cd 02_ARTIFACTS/artefak-p16-github
pip install -r requirements.txt
pip install -e .
pytest -q
python scripts/generate_reports.py
```
