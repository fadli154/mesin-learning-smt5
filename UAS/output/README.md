# Paket Penelitian & Artikel Ilmiah UAS Pembelajaran Mesin

**Judul:** Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama  
**Penulis:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Jurnal Sasaran:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (`SINTA 4`, P-ISSN `2776-3102`, E-ISSN `2776-3374`)  
**Status Editorial:** **`Draf penelitian / belum disubmit` (*Not submitted*)**

---

## Struktur Folder Utama

```text
UAS/
├── Template.docx                                        templat resmi KONSTELASI (read-only)
├── 05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb   notebook pelaporan & verifikasi tereksekusi (30 sel, 0 error)
└── output/
    ├── README.md                                        berkas ini
    ├── FINAL_CHANGELOG.md                               ringkasan perubahan revisi final
    ├── FINAL_CORRECTION_CHANGELOG.md                    log perbaikan engineering & integritas ilmiah akhir
    ├── FINAL_SCIENTIFIC_REFINEMENT_REPORT.md          laporan penyempurnaan ilmiah akhir & kesiapan pengumpulan (13 butir)
    ├── REMAINING_AUTHOR_ACTIONS.md                      daftar butir [PERLU VERIFIKASI PENULIS]
    ├── CORRECTIVE_ACTION_LOG.md                         log tindakan korektif tahap 1
    ├── model_card.md                                    model card terpadu & tata kelola etika
    ├── AI_USAGE_DISCLOSURE.md                           pengungkapan penggunaan AI (Antigravity & ChatGPT)
    ├── CONTRIBUTION_STATEMENT.md                        pernyataan kontribusi penulis
    ├── 01_WORKSPACE_AUDIT.md, 02_SKILL_USAGE_AUDIT.md, 03_TEMPLATE_STYLE_AUDIT.md
    ├── 04_CLAIM_EVIDENCE_MATRIX.csv                     17 klaim artikel -> path bukti eksplisit relatif thd UAS/
    ├── REFERENCE_AUDIT.md & 05_REFERENCE_AUDIT.md     audit 30 rujukan IEEE (90,0% jurnal, 8 FULL_TEXT_VERIFIED)
    ├── references_verified.csv & references.bib         metadata bibliografis 30 rujukan & BibTeX IEEE (sinkron 1-ke-1)
    ├── provenance/                                      historical_experiment_provenance.md & 7 bukti CSV P11-P14 terbundel
    ├── archive/                                         arsip pre_correction (v1..uas4) & legacy_experiments_stage1_root
    ├── decision_log/FINAL_MODEL_SELECTION.md            berita acara pemilihan model & pengungkapan provenance C=0,3
    ├── manuscript/                                      Artikel_Ilmiah_UAS_Final.{docx, pdf, md} (15 hlm Word COM)
    ├── figures/                                         5 gambar berwarna 300 DPI (fig01 s.d. fig05)
    ├── tables/                                          9 tabel CSV terverifikasi (tabel01 s.d. tabel09)
    ├── experiments/
    │   ├── README.md                                    pemisahan tegas sumber aktif (228 fitur Dev) vs arsip historis (214 param lama)
    │   ├── final/                                       SUMBER AKTIF: cv_10_models, timing_benchmark_dev_only, oof_cal, logreg_coefficients_dev (228 baris)
    │   ├── harmonized_nested_cv/                        SUMBER AKTIF: 5x3 Nested-CV + mlp_convergence_audit.{csv, json}
    │   └── original/                                    ARSIP HISTORIS BEKU (dilengkapi README_HISTORICAL_ARCHIVE.md; tidak dipakai untuk naskah final)
    ├── reproducibility/                                 paket portabel ber-path relatif
    │   ├── requirements-lock.txt (Python 3.14.5) & environment.json
    │   ├── config/{experiment_config.json, requirements.txt (Python 3.11-3.14)}
    │   ├── data/{README.md, checksums.sha256, raw/dataset-asli.csv}
    │   ├── src/{config,data_loader,preprocessing,models,evaluation,reporting}.py
    │   ├── scripts/{download_data,run_cv,run_benchmark,run_harmonized_nested_cv,audit_mlp_warnings,validate_claim_evidence,verify_reproduction,final_corrective_validation,run_full_pipeline}.py
    │   └── tests/{test_data,test_features,test_pipeline}.py
    ├── scripts/                                         build gambar/tabel, naskah, notebook, & ekspor PDF Word
    └── audits/                                          laporan audit ilmiah, provenance koefisien (214 vs 228), environment, & kualitas akhir
```

---

## Menjalankan Ulang Proyek (Path Relatif)

Dari direktori `UAS/output/reproducibility/` pada lingkungan **Python `3.14.5` / `scikit-learn 1.9.1`** (`requirements-lock.txt` untuk reproduksi eksak di Windows 11; gunakan `pip install -r config/requirements.txt` apabila memakai lingkungan Python `3.11–3.13` / `scikit-learn 1.5–1.8`, dengan catatan variasi minor versi pustaka diproteksi oleh *preflight* `environment.json` dan memerlukan eksekusi ulang penuh):

```powershell
python scripts\download_data.py
pytest tests\ -v
python scripts\run_cv.py
python scripts\run_benchmark.py
python scripts\run_harmonized_nested_cv.py
python scripts\audit_mlp_warnings.py
python scripts\validate_claim_evidence.py
python scripts\verify_reproduction.py
python scripts\final_corrective_validation.py
```

Meregenerasi figur, tabel, *notebook* (beserta eksekusi *fresh kernel*), naskah Word/PDF, validasi, dan pembersihan *cache* melalui satu *orchestrator* terpadu dari `UAS/output/reproducibility/`:

```powershell
# Memakai artefak CV berat yang telah terverifikasi (dicatat eksplisit sebagai REUSE_OF_VERIFIED_ARTIFACTS):
python scripts\run_full_pipeline.py --mode verify-and-rebuild

# Menghitung ulang SELURUH eksperimen CV/Nested-CV dari dataset mentah + me-rebuild seluruh dokumen:
python scripts\run_full_pipeline.py --mode full-rerun
```
