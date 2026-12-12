# Paket Penelitian & Artikel Ilmiah UAS Pembelajaran Mesin

**Judul:** Analisis Komparatif Regresi Logistik, Ansambel Pohon, dan Multilayer Perceptron untuk Prediksi Dini Dropout Mahasiswa pada Fitur Terbatas Semester Pertama  
**Penulis:** Fadli Hifziansyah (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)  
**Jurnal Sasaran:** *KONSTELASI: Konvergensi Teknologi dan Sistem Informasi* (`SINTA 4`, P-ISSN `2776-3102`, E-ISSN `2776-3374`)  
**Status Editorial:** **`Draf penelitian / belum disubmit` (*Not submitted*)**

---

## Struktur Folder Lengkap

```text
UAS/
├── Template.docx                                        templat resmi KONSTELASI (read-only)
├── 05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb   notebook resmi terisi & tereksekusi (30 sel, 0 error)
└── output/
    ├── README.md                                        berkas ini
    ├── CORRECTIVE_ACTION_LOG.md                         log tindakan korektif pasca-audit independen
    ├── model_card.md                                    model card terpadu & tata kelola etika
    ├── AI_USAGE_DISCLOSURE.md                           pengungkapan penggunaan AI (Antigravity & ChatGPT)
    ├── CONTRIBUTION_STATEMENT.md                        pernyataan kontribusi penulis tunggal & verifikasi
    ├── 01_WORKSPACE_AUDIT.md                            inventaris workspace & sumber angka
    ├── 02_SKILL_USAGE_AUDIT.md                          dokumentasi skill anti-ai-writing & humanizer
    ├── 03_TEMPLATE_STYLE_AUDIT.md                       spesifikasi templat KONSTELASI
    ├── 04_CLAIM_EVIDENCE_MATRIX.csv                     17 gugus klaim artikel -> bukti terukur (11 kolom valid)
    ├── 05_REFERENCE_AUDIT.md & reference_audit.md       audit 25 pustaka (metadata vs teks penuh)
    ├── references_verified.csv & references.bib         metadata bibliografis & BibTeX IEEE
    ├── archive/pre_correction/                          arsip 45 berkas pra-koreksi + pre_correction_sha256.csv
    ├── decision_log/FINAL_MODEL_SELECTION.md            berita acara pemilihan model di Development Set
    ├── manuscript/
    │   ├── Artikel_Ilmiah_UAS_Final.docx                naskah final (15 halaman, sinkron CSV)
    │   ├── Artikel_Ilmiah_UAS_Final.pdf                 ekspor resmi Microsoft Word COM (15 halaman)
    │   └── Artikel_Ilmiah_UAS_Final.md                  salinan Markdown naskah final
    ├── figures/                                         5 gambar berwarna 300 DPI (fig01 s.d. fig05)
    ├── tables/                                          9 tabel publikasi CSV (tabel01 s.d. tabel09)
    ├── experiments/
    │   ├── original/                                    salinan beku 10 berkas eksperimen ekstensi awal
    │   ├── final/                                       keluaran run_cv, timing Dev-only, kalibrasi OOF, koefisien
    │   └── harmonized_nested_cv/                        keluaran protokol penyetaraan 5x3 Nested-CV
    ├── reproducibility/                                 paket portabel mandiri ber-path relatif
    │   ├── README.md, requirements-lock.txt, environment.json
    │   ├── config/experiment_config.json
    │   ├── data/{README.md, checksums.sha256, raw/dataset-asli.csv}
    │   ├── src/{config,data_loader,preprocessing,models,evaluation,reporting}.py
    │   ├── scripts/{download_data,run_cv,run_benchmark,run_harmonized_nested_cv,verify_reproduction}.py
    │   └── tests/{test_data,test_features,test_pipeline}.py
    ├── scripts/                                         build gambar/tabel, naskah, notebook, & ekspor PDF Word
    └── audits/                                          9 laporan audit (TEST_SET_USAGE, MODEL_COMPARABILITY,
                                                         REPRODUCIBILITY, CITATION, LANGUAGE, FORMATTING,
                                                         SCIENTIFIC, UAS_COMPLIANCE, FINAL_QUALITY_REPORT)
```

---

## Menjalankan Ulang Proyek (Tanpa Path Absolut Pribadi)

Seluruh skrip aktif memakai resolusi path relatif terhadap lokasi folder proyek. Dari direktori akar `UAS/output/reproducibility/` pada lingkungan **Python `3.14.5`** dengan dependensi di `requirements-lock.txt` (`30` paket terkunci):

```powershell
# 1. Verifikasi dataset UCI #697 & checksum SHA-256
python scripts\download_data.py

# 2. Jalankan unit test integritas data, fitur anti-leakage, pipeline, & Wilson CI
pytest tests\ -v

# 3. Jalankan eksperimen CV 10-model + kalibrasi OOF + koefisien LogReg (Dev n=3.539)
python scripts\run_cv.py

# 4. Jalankan benchmark waktu berulang murni di Development Set (n_fit=2.831, n_pred=708)
python scripts\run_benchmark.py

# 5. Jalankan protokol penyetaraan Harmonized 5x3 Nested-CV seluruh 5 keluarga model
python scripts\run_harmonized_nested_cv.py

# 6. Jalankan verifier teknis non-bias (7 pemeriksaan otomatis)
python scripts\verify_reproduction.py
```

Untuk meregenerasi figur, tabel, naskah Word/PDF, dan notebook resmi terisi dari akar workspace:

```powershell
python UAS\output\scripts\build_uas_figures_and_tables.py
python UAS\output\scripts\build_uas_manuscript.py
powershell -ExecutionPolicy Bypass -File UAS\output\scripts\export_pdf_word.ps1
python UAS\output\scripts\build_uas_notebook.py
```
