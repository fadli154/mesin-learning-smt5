# Validasi Otomatis Claim-Evidence Matrix (`CLAIM_EVIDENCE_VALIDATION.md`)

**Tanggal Validasi:** 2026-12-12 16:22:20
**Skrip Validator:** `output/reproducibility/scripts/validate_claim_evidence.py`
**Berkas Diperiksa:** `output/04_CLAIM_EVIDENCE_MATRIX.csv`
**Akar Resolusi Path Relatif:** `UAS/`
**Total Klaim:** `17`
**Status Keseluruhan:** **PASS**

---

## 1. Hasil Pemeriksaan Struktural

- **Kesesuaian Header (`11` kolom):** PASS
- **Seragam `11` Kolom per Baris:** PASS (0 anomali)
- **Kelengkapan Kolom Wajib:** PASS (0 kosong)
- **Resolusi Path Relatif Bukti terhadap `UAS/`:** PASS (100% berkas ditemukan)

## 2. Ringkasan Resolusi Bukti per Klaim

| Claim ID | Berkas Bukti Tervalidasi (Relatif terhadap `UAS/`) | Lokasi Spesifik | Status Path |
|---|---|---|:---:|
| `CLM-01` | `output/reproducibility/data/checksums.sha256`; `output/reproducibility/data/raw/dataset-asli.csv`; `05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | checksums.sha256 line 1; Notebook Cell 4 (Sec 5 audit_dataset_summary) | **FOUND** |
| `CLM-02` | `05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb`; `output/reproducibility/src/data_loader.py` | Notebook Cell 4 (Sec 5 output); data_loader.py func audit_dataset_summary() & load_raw_dataset() | **FOUND** |
| `CLM-03` | `output/reproducibility/src/config.py`; `output/reproducibility/src/preprocessing.py`; `05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | config.py FEATURES_28/EXCLUDED_*; preprocessing.py func build_preprocessor(); Notebook Cell 6 (Sec 7) | **FOUND** |
| `CLM-04` | `output/reproducibility/src/data_loader.py`; `output/audits/TEST_SET_USAGE_AUDIT.md`; `05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | data_loader.py func create_locked_split(); TEST_SET_USAGE_AUDIT.md Sec 1-3; Notebook Cell 5 (Sec 6) | **FOUND** |
| `CLM-05` | `output/tables/tabel01_perbandingan_5fold_cv_10_model.csv`; `output/experiments/final/cv_10_models_summary.csv` | Row: model=='DummyClassifier (prior)'; cols: mean_cv_ap/sd_cv_ap/mean_cv_roc_auc/mean_cv_f1/mean_cv_brier | **FOUND** |
| `CLM-06` | `output/tables/tabel01_perbandingan_5fold_cv_10_model.csv`; `output/experiments/final/cv_10_models_summary.csv`; `output/decision_log/FINAL_MODEL_SELECTION.md` | tabel01 row 'LogisticRegression (C=0.3, P12)' cols mean_cv_ap/sd_cv_ap/gap_train_cv_ap/mean_cv_roc_auc/mean_cv_brier; FINAL_MODEL_SELECTION.md Sec 1-2 | **FOUND** |
| `CLM-07` | `output/tables/tabel01_perbandingan_5fold_cv_10_model.csv`; `output/tables/tabel02_selisih_berpasangan_per_fold_vs_logreg.csv` | tabel01 rows DecisionTree*; tabel02 row 'DecisionTree (tuned Nested-CV)' | **FOUND** |
| `CLM-08` | `output/tables/tabel01_perbandingan_5fold_cv_10_model.csv`; `output/tables/tabel02_selisih_berpasangan_per_fold_vs_logreg.csv` | tabel01 row 'RandomForest (tuned Nested-CV)'; tabel02 row 'RandomForest (tuned Nested-CV)' | **FOUND** |
| `CLM-09` | `output/tables/tabel01_perbandingan_5fold_cv_10_model.csv`; `output/tables/tabel02_selisih_berpasangan_per_fold_vs_logreg.csv`; `output/experiments/final/cv_10_models_per_fold.csv` | tabel01 row 'GradientBoosting (tuned Nested-CV)'; tabel02 row 'GradientBoosting (tuned Nested-CV)' | **FOUND** |
| `CLM-10` | `output/tables/tabel01_perbandingan_5fold_cv_10_model.csv`; `output/experiments/harmonized_nested_cv/harmonized_cv_summary.csv`; `output/experiments/harmonized_nested_cv/mlp_convergence_audit.csv`; `output/experiments/harmonized_nested_cv/mlp_convergence_audit.json` | harmonized_cv_summary row 'MLPClassifier (Harmonized Nested-CV, no-ES)'; mlp_convergence_audit outer_fold & inner_candidate rows | **FOUND** |
| `CLM-11` | `output/tables/tabel03_benchmark_waktu_komputasi_berulang.csv`; `output/experiments/final/timing_benchmark_dev_only.csv`; `output/experiments/final/timing_benchmark_meta.json` | Cols: model/n_fit_dev/n_pred_dev/fit_median_sec/predict_median_sec | **FOUND** |
| `CLM-12` | `output/tables/tabel09_kalibrasi_oof_development.csv`; `output/tables/tabel08_interpretabilitas_koefisien_logreg.csv`; `output/experiments/final/oof_calibration_summary.csv`; `output/figures/fig05_kalibrasi_oof_dan_koefisien_logreg.png` | tabel09 all rows; tabel08 top rows feature_clean/beta_log_odds/odds_ratio_exp_beta | **FOUND** |
| `CLM-13` | `output/experiments/harmonized_nested_cv/harmonized_cv_summary.csv`; `output/experiments/harmonized_nested_cv/harmonized_cv_per_fold.csv`; `output/decision_log/FINAL_MODEL_SELECTION.md`; `output/audits/MODEL_COMPARABILITY_AUDIT.md` | harmonized_cv_per_fold cols konfigurasi & inner_best_score_ap; FINAL_MODEL_SELECTION.md Sec 1-3 | **FOUND** |
| `CLM-14` | `output/tables/tabel04_evaluasi_test_set_lintas_keluarga.csv`; `05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb` | tabel04 all 6 family rows; Notebook Cell 9 (Sec 11) | **FOUND** |
| `CLM-15` | `output/tables/tabel04_evaluasi_test_set_lintas_keluarga.csv`; `output/tables/tabel05_studi_kasus_kesalahan_lintas_keluarga.csv` | tabel04 col fp_from_enrolled; tabel05 rows 801/535/117/38 | **FOUND** |
| `CLM-16` | `output/tables/tabel06_audit_subkelompok_wilson_95ci.csv`; `output/figures/fig04_audit_subkelompok_wilson_ci.png` | tabel06 all 13 rows (cols recall/fpr & *_ci_lower/upper, evidence_status) | **FOUND** |
| `CLM-17` | `output/tables/tabel07_sensitivitas_eksploratif_tanpa_enrolled.csv` | tabel07 all 6 rows (cols n_dev/mean_cv_ap/sd_cv_ap/test_ap_eksploratif) | **FOUND** |
