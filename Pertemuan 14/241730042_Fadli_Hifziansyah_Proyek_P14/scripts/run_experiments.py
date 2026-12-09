"""Menjalankan seluruh alur eksperimen end-to-end P14 secara reproducible dari awal."""
from __future__ import annotations

import datetime as dt
import hashlib
import json
from pathlib import Path
import platform
import random
import sys
import time

import joblib
import numpy as np
import pandas as pd
import sklearn
from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import (
    CV_N_SPLITS,
    EXPECTED_LF_SHA256,
    FIGURES_DIR,
    LOGS_DIR,
    MODELS_DIR,
    RAW_DATA_PATH,
    REPEATED_TIMING_RUNS,
    REPORTS_DIR,
    SEED,
    TABLES_DIR,
    THRESHOLD_DEFAULT,
    ensure_output_dirs,
    export_experiment_config,
)
from src.data_loader import (
    audit_dataset_dataframe,
    build_data_dictionary,
    compute_lf_sha256,
    create_locked_split,
    load_raw_dataset,
)
from src.evaluation import (
    benchmark_repeated_timing,
    compute_binary_metrics,
    evaluate_models_cv,
    evaluate_subgroups,
    extract_error_analysis_cases,
    manual_verify_confusion_metrics,
    run_enrolled_exclusion_sensitivity,
)
from src.models import build_decision_tree_nested_cv, get_base_candidates, tune_decision_tree_cv
from src.preprocessing import validate_feature_columns
from src.reporting import (
    collect_environment_info,
    detect_cpu_name,
    plot_cv_comparison,
    plot_eda_overview,
    plot_final_test_evaluation,
    plot_subgroup_and_error_profile,
)


def main() -> None:
    t0_total = time.perf_counter()
    random.seed(SEED)
    np.random.seed(SEED)

    ensure_output_dirs()
    export_experiment_config()

    # 1. Pemuatan & Audit Dataset
    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    lf_hash = compute_lf_sha256(RAW_DATA_PATH)
    assert lf_hash == EXPECTED_LF_SHA256
    audit_info = audit_dataset_dataframe(df)
    build_data_dictionary(df)

    df_audit = pd.DataFrame([
        {"pemeriksaan": "Jumlah baris x kolom mentah", "nilai": f"{audit_info['n_rows']} x {audit_info['n_cols_raw']}"},
        {"pemeriksaan": "Nilai hilang & duplikasi tepat", "nilai": f"missing={audit_info['missing_total']} | duplikat={audit_info['exact_duplicate_rows']}"},
        {"pemeriksaan": "Distribusi Target 3 kelas", "nilai": json.dumps(audit_info["target_counts"], ensure_ascii=False)},
        {"pemeriksaan": "Distribusi target biner (Dropout=1)", "nilai": f"{audit_info['binary_dropout_count']} (1) vs {audit_info['binary_non_dropout_count']} (0) [{audit_info['binary_dropout_rate']*100:.2f}%]"},
        {"pemeriksaan": "Kombinasi unik nilai indikator ekonomi (Unemployment, Inflation, GDP)", "nilai": str(audit_info["unique_macro_cohorts"])},
        {"pemeriksaan": "SKS Sem 1 diambil=0 / Nilai Sem 1=0", "nilai": f"enrolled=0: {audit_info['sem1_enrolled_zero_count']} | grade=0: {audit_info['sem1_grade_zero_count']}"},
        {"pemeriksaan": "Anomali Application order=0 / approved>enrolled", "nilai": f"order=0: {audit_info['application_order_zero_count']} | approved>enrolled: {audit_info['sem1_approved_gt_enrolled']}"},
    ])
    df_audit.to_csv(TABLES_DIR / "01_audit_dataset_p14.csv", index=False)

    # 2. Pembagian Data Terkunci (identik indeks dengan P11-P13)
    split_data = create_locked_split(df, seed=SEED)
    X_dev, y_dev, df_dev = split_data["X_dev"], split_data["y_dev"], split_data["df_dev"]
    X_test, y_test, df_test = split_data["X_test"], split_data["y_test"], split_data["df_test"]
    validate_feature_columns(X_dev)
    validate_feature_columns(X_test)

    # 3. Validasi Silang Adil pada Development Set (TIDAK menyentuh X_test)
    cv = StratifiedKFold(n_splits=CV_N_SPLITS, shuffle=True, random_state=SEED)

    # 3a. Referensi grid penuh Decision Tree di X_dev untuk tabel diagnostik + Nested CV untuk perbandingan CV adil
    dt_best_pipe, dt_best_params, df_dt_grid, dt_tune_sec = tune_decision_tree_cv(X_dev, y_dev, cv=cv, seed=SEED)
    df_dt_grid.to_csv(TABLES_DIR / "02_decision_tree_gridsearch_cv.csv", index=False, float_format="%.10f")

    # 3b. Susun seluruh model dengan fold CV, preprocessor, dan metrik yang identik
    all_candidates = get_base_candidates(seed=SEED)
    candidates_ordered = {
        "DummyClassifier (prior)": all_candidates["DummyClassifier (prior)"],
        "LogisticRegression (C=1.0, default)": all_candidates["LogisticRegression (C=1.0, default)"],
        "LogisticRegression (C=0.3, P12)": all_candidates["LogisticRegression (C=0.3, P12)"],
        "DecisionTree (default)": all_candidates["DecisionTree (default)"],
        "DecisionTree (tuned Nested-CV)": build_decision_tree_nested_cv(seed=SEED, inner_splits=3),
        "MLPClassifier ((32,) ReLU, ES)": all_candidates["MLPClassifier ((32,) ReLU, ES)"],
    }
    interp_notes = {
        "DummyClassifier (prior)": "Acuan proporsi kelas tanpa fitur",
        "LogisticRegression (C=1.0, default)": "Tinggi (214 param log-odds)",
        "LogisticRegression (C=0.3, P12)": "Tinggi (214 param log-odds L2)",
        "DecisionTree (default)": "Rendah akibat pohon terlalu dalam (overfitting)",
        "DecisionTree (tuned Nested-CV)": "Tinggi-Sedang (tuning inner 3-fold CV per outer fold)",
        "MLPClassifier ((32,) ReLU, ES)": "Rendah (lapisan tersembunyi ReLU)",
    }
    df_folds, df_cv_summary = evaluate_models_cv(
        candidates_ordered, X_dev, y_dev, cv=cv, threshold=THRESHOLD_DEFAULT, interpretability_notes=interp_notes
    )
    df_folds.to_csv(TABLES_DIR / "03_cv_per_fold_p14.csv", index=False, float_format="%.10f")
    df_cv_summary.to_csv(TABLES_DIR / "04_cv_model_comparison_summary.csv", index=False, float_format="%.10f")

    # 3c. Pengukuran waktu berulang (5 kali single-fit pada pipeline terkalibrasi, median/mean/SD)
    timing_candidates = {
        **{k: v for k, v in candidates_ordered.items() if k != "DecisionTree (tuned Nested-CV)"},
        "DecisionTree (tuned, refit single-fit)": clone(dt_best_pipe),
    }
    df_timing = benchmark_repeated_timing(timing_candidates, X_dev, y_dev, X_dev, n_repeats=REPEATED_TIMING_RUNS)
    df_timing.to_csv(TABLES_DIR / "05_repeated_timing_benchmark.csv", index=False, float_format="%.10f")

    # 4. Kunci Pipeline Final berdasarkan bukti CV -> LogisticRegression (C=0.3, P12) + Simpan Metadata Versi
    final_model_name = "LogisticRegression (C=0.3, P12)"
    final_pipeline = clone(candidates_ordered[final_model_name])
    t0_final_fit = time.perf_counter()
    final_pipeline.fit(X_dev, y_dev)
    final_fit_sec = time.perf_counter() - t0_final_fit
    model_artifact_path = MODELS_DIR / "final_logreg_pipeline.joblib"
    joblib.dump(final_pipeline, model_artifact_path)

    artifact_sha256 = hashlib.sha256(model_artifact_path.read_bytes()).hexdigest()
    clf_final = final_pipeline.named_steps["classifier"]
    model_meta = {
        "model_name": final_model_name,
        "artifact_filename": model_artifact_path.name,
        "artifact_sha256": artifact_sha256,
        "created_at": dt.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "python_version": platform.python_version(),
        "scikit_learn_version": sklearn.__version__,
        "numpy_version": np.__version__,
        "pandas_version": pd.__version__,
        "joblib_version": joblib.__version__,
        "seed": SEED,
        "n_train_rows": int(len(X_dev)),
        "features_28": list(X_dev.columns),
        "pipeline_params": {
            "classifier_type": type(clf_final).__name__,
            "C": clf_final.C,
            "solver": clf_final.solver,
            "max_iter": clf_final.max_iter,
        },
        "compatibility_note": (
            f"Model diserialisasi dengan scikit-learn {sklearn.__version__} dan Python {platform.python_version()}. "
            "Jangan menganggap artefak joblib portabel ke versi scikit-learn lain tanpa uji kompatibilitas."
        ),
    }
    (MODELS_DIR / "final_logreg_pipeline_meta.json").write_text(
        json.dumps(model_meta, indent=2, ensure_ascii=False), encoding="utf-8"
    )

    dummy_final = clone(candidates_ordered["DummyClassifier (prior)"])
    dummy_final.fit(X_dev, y_dev)

    # 5. Evaluasi Test Set SATU KALI setelah model dikunci
    t0_test_pred = time.perf_counter()
    prob_test_final = final_pipeline.predict_proba(X_test)[:, 1]
    test_pred_sec = time.perf_counter() - t0_test_pred
    prob_test_dummy = dummy_final.predict_proba(X_test)[:, 1]

    m_test_final = compute_binary_metrics(y_test, prob_test_final, THRESHOLD_DEFAULT)
    m_test_dummy = compute_binary_metrics(y_test, prob_test_dummy, THRESHOLD_DEFAULT)

    df_test_eval = pd.DataFrame([
        {"model": "DummyClassifier (prior)", "partisi": "Test Set (n=885, dipakai ulang sejak P11-P12)", **m_test_dummy},
        {"model": final_model_name, "partisi": "Test Set (n=885, dipakai ulang sejak P11-P12)", **m_test_final},
    ])
    df_test_eval.to_csv(TABLES_DIR / "06_final_test_evaluation_p14.csv", index=False, float_format="%.10f")

    # 6. Verifikasi Manual Confusion Matrix
    manual_check = manual_verify_confusion_metrics(
        m_test_final["tp"], m_test_final["fp"], m_test_final["tn"], m_test_final["fn"]
    )
    df_manual = pd.DataFrame([
        {
            "metrik": k,
            "rumus_dan_substitusi": manual_check["formulas"][k],
            "nilai_manual": manual_check["values"][k],
            "nilai_sklearn": m_test_final[k],
            "selisih_absolut": abs(manual_check["values"][k] - m_test_final[k]),
        }
        for k in ["precision", "recall", "specificity", "accuracy", "f1"]
    ])
    df_manual.to_csv(TABLES_DIR / "07_manual_confusion_verification.csv", index=False, float_format="%.10f")

    # 7. Error Analysis, Subgroup Check, & Sensitivitas Tanpa Enrolled
    df_errors = extract_error_analysis_cases(df_test, y_test, prob_test_final, THRESHOLD_DEFAULT)
    df_errors.to_csv(TABLES_DIR / "08_error_analysis_test_cases.csv", index=False)

    df_subgroups = evaluate_subgroups(df_test, y_test, prob_test_final, THRESHOLD_DEFAULT)
    df_subgroups.to_csv(TABLES_DIR / "09_subgroup_audit_test.csv", index=False, float_format="%.10f")

    df_sens, df_sens_folds = run_enrolled_exclusion_sensitivity(df, seed=SEED, inner_splits=3)
    df_sens.to_csv(TABLES_DIR / "10_sensitivity_no_enrolled.csv", index=False, float_format="%.10f")
    df_sens_folds.to_csv(TABLES_DIR / "11_sensitivity_no_enrolled_per_fold.csv", index=False, float_format="%.10f")

    # 8. Visualisasi 300 DPI
    plot_eda_overview(df, FIGURES_DIR / "01_eda_target_and_key_features.png")
    plot_cv_comparison(df_cv_summary, FIGURES_DIR / "02_cv_model_comparison_ap_roc_brier.png")
    plot_final_test_evaluation(y_test, prob_test_final, prob_test_dummy, FIGURES_DIR / "03_final_test_roc_pr_confusion.png")
    plot_subgroup_and_error_profile(df_subgroups, df_test, prob_test_final, FIGURES_DIR / "04_subgroup_and_error_profile.png")

    # 9. Log Eksperimen Terpadu dengan skema 13 kolom standar (memisahkan riwayat P11-P13, Nested CV per fold, refit penuh, & sensitivitas)
    run_date = dt.date.today().isoformat()
    ds_ver = f"UCI#697 (SHA256:{EXPECTED_LF_SHA256[:8]})"
    nested_df = df_folds[df_folds["model"] == "DecisionTree (tuned Nested-CV)"].copy()
    nested_folds_info = nested_df[
        [
            "fold",
            "konfigurasi",
            "inner_cv_scheme",
            "inner_best_score_ap",
            "val_ap",
            "val_roc_auc",
            "val_f1",
            "tuning_time_sec",
            "refit_time_sec",
            "fit_time_sec",
        ]
    ].to_dict(orient="records")

    exp_rows = [
        {
            "experiment_id": "HIST-P11",
            "tanggal": "P11 (Historis)",
            "dataset_version": ds_ver,
            "model": "LogisticRegression (C=1.0) + Isotonic",
            "parameter": "C=1.0, calibration=isotonic, t*=0.3483",
            "seed": SEED,
            "split": "60/20/20 (2.654/885/885)",
            "validation_scheme": "Holdout Val P11 (Historis, tidak dicampur dengan CV P14)",
            "metric": "AP / ROC-AUC / F1 / Brier",
            "result": "AP=0.8408, AUC=0.8868, F1=0.7476, Brier=0.1136 (Val)",
            "runtime": "N/A (arsip P11)",
            "status": "Historis",
            "notes": "Test P11 t*=0.3483 memberi Test AP=0.8217, F1=0.7302 (riwayat pemakaian 1 Test Set).",
        },
        {
            "experiment_id": "HIST-P12",
            "tanggal": "P12 (Historis)",
            "dataset_version": ds_ver,
            "model": "LogisticRegression (C=0.3, GridSearchCV)",
            "parameter": "C=0.3, solver=lbfgs",
            "seed": SEED,
            "split": "60/20/20 (2.654/885/885)",
            "validation_scheme": "5-fold CV di Train n=2.654 (Historis, tidak dicampur dengan CV P14)",
            "metric": "AP / ROC-AUC / F1 / Brier",
            "result": "CV AP=0.8131+-0.0136, AUC=0.8756, Val F1=0.7514, Brier=0.1140",
            "runtime": "N/A (arsip P12)",
            "status": "Historis",
            "notes": "Test P12 native AP=0.8284, AUC=0.8929 (riwayat pemakaian 2 Test Set).",
        },
        {
            "experiment_id": "HIST-P13",
            "tanggal": "P13 (Historis)",
            "dataset_version": ds_ver,
            "model": "MLPClassifier ((32,) ReLU, 3 Seed)",
            "parameter": "hidden=(32,), ReLU, alpha=0.0001, seeds=[42,123,2026]",
            "seed": "42/123/2026",
            "split": "60/20 (Train=2.654, ExtVal=885)",
            "validation_scheme": "Holdout ExtVal n=885 (Historis, tidak dicampur dengan CV P14)",
            "metric": "AP / ROC-AUC / F1 / Brier",
            "result": "Mean ExtVal AP=0.8300+-0.0095, AUC=0.8778, F1=0.7342, Brier=0.1173",
            "runtime": "0.4599s (mean ExtVal)",
            "status": "Hasil Negatif Historis",
            "notes": "Di bawah LogReg P12 (0.8396) pada partisi ExtVal sama; Test Set dilindungi tidak disentuh.",
        },
    ]
    param_desc_map = {
        "DummyClassifier (prior)": "strategy=prior",
        "LogisticRegression (C=1.0, default)": "C=1.0, solver=lbfgs, max_iter=2000",
        "LogisticRegression (C=0.3, P12)": "C=0.3, solver=lbfgs, max_iter=2000",
        "DecisionTree (default)": "max_depth=None, min_samples_leaf=1",
        "DecisionTree (tuned Nested-CV)": (
            "Nested CV (outer 5-fold, inner 3-fold GridSearchCV, 24 kombinasi; parameter dipilih per outer fold, lihat P14-NCV-F1..F5)"
        ),
        "MLPClassifier ((32,) ReLU, ES)": "hidden=(32,), ReLU, alpha=0.0001, early_stopping=True",
    }
    status_cv_map = {
        "DummyClassifier (prior)": "Baseline",
        "LogisticRegression (C=1.0, default)": "Kandidat Kuat",
        "LogisticRegression (C=0.3, P12)": "Terpilih Final",
        "DecisionTree (default)": "Hasil Negatif (Overfit)",
        "DecisionTree (tuned Nested-CV)": "Pembanding Kedua (Nested CV)",
        "MLPClassifier ((32,) ReLU, ES)": "Pembanding Tambahan (Di Bawah Linier)",
    }
    for idx_m, (_, r) in enumerate(df_cv_summary.iterrows(), start=1):
        m_name = r["model"]
        fit_sum_sec = float(df_folds[df_folds["model"] == m_name]["fit_time_sec"].sum())
        exp_rows.append({
            "experiment_id": f"P14-CV-{idx_m:02d}",
            "tanggal": run_date,
            "dataset_version": ds_ver,
            "model": m_name,
            "parameter": param_desc_map.get(m_name, "-"),
            "seed": SEED,
            "split": "80% Dev (n=3.539)",
            "validation_scheme": (
                "Nested CV: outer 5-fold StratifiedKFold + inner 3-fold GridSearchCV"
                if m_name == "DecisionTree (tuned Nested-CV)"
                else "5-fold StratifiedKFold (identik antarmodel)"
            ),
            "metric": "CV AP | ROC-AUC | F1@0.50 | Brier",
            "result": (
                f"AP={r['mean_cv_ap']:.4f}+-{r['sd_cv_ap']:.4f}, "
                f"AUC={r['mean_cv_roc_auc']:.4f}, F1={r['mean_cv_f1']:.4f}, Brier={r['mean_cv_brier']:.4f}"
            ),
            "runtime": f"{fit_sum_sec:.4f}s (total 5-fold fit)",
            "status": status_cv_map.get(m_name, "Selesai"),
            "notes": f"Train AP={r['mean_train_ap']:.4f}; Gap={r['gap_train_cv_ap']:+.4f}.",
        })

    # Rincian terpisah setiap outer fold Nested CV untuk DecisionTree
    for _, nf in nested_df.iterrows():
        exp_rows.append({
            "experiment_id": f"P14-NCV-F{int(nf['fold'])}",
            "tanggal": run_date,
            "dataset_version": ds_ver,
            "model": "DecisionTree (tuned Nested-CV)",
            "parameter": str(nf["konfigurasi"]),
            "seed": SEED,
            "split": f"Outer Fold {int(nf['fold'])} (n_train={int(nf['n_train'])}, n_val={int(nf['n_val'])})",
            "validation_scheme": f"Outer 5-fold + {nf['inner_cv_scheme']} (24 kombinasi grid)",
            "metric": "Inner CV AP | Outer Val AP | Outer AUC | Outer F1",
            "result": (
                f"inner_AP={nf['inner_best_score_ap']:.4f}, outer_AP={nf['val_ap']:.4f}, "
                f"AUC={nf['val_roc_auc']:.4f}, F1={nf['val_f1']:.4f}"
            ),
            "runtime": f"tuning={nf['tuning_time_sec']:.4f}s, refit={nf['refit_time_sec']:.4f}s, total={nf['fit_time_sec']:.4f}s",
            "status": "Nested CV Outer Fold",
            "notes": "Parameter dipilih murni pada inner CV dari outer training fold tanpa menyentuh outer val/test.",
        })

    # Baris terpisah untuk refit penuh GridSearchCV pada Development Set (bukan parameter outer fold Nested CV)
    exp_rows.append({
        "experiment_id": "P14-REF-DT-FULLDEV",
        "tanggal": run_date,
        "dataset_version": ds_ver,
        "model": "DecisionTree (refit referensi seluruh Dev Set)",
        "parameter": f"GridSearchCV 5-fold pada X_dev penuh (24 kombinasi) -> best={dt_best_params}",
        "seed": SEED,
        "split": "80% Dev penuh (n=3.539)",
        "validation_scheme": "GridSearchCV referensi (untuk diagnostic table & benchmark single-fit, bukan skor outer CV)",
        "metric": "Mean CV AP Referensi",
        "result": f"Ref_CV_AP={df_dt_grid.iloc[0]['mean_test_score']:.4f}",
        "runtime": f"{dt_tune_sec:.4f}s",
        "status": "Konfigurasi Refit Terpisah",
        "notes": "Dipisahkan tegas dari P14-CV-05 agar parameter full-data refit tidak tertukar dengan parameter per outer fold Nested CV.",
    })

    exp_rows.append({
        "experiment_id": "P14-TEST-01",
        "tanggal": run_date,
        "dataset_version": ds_ver,
        "model": final_model_name,
        "parameter": f"C=0.3, solver=lbfgs, max_iter=2000, threshold={THRESHOLD_DEFAULT}",
        "seed": SEED,
        "split": "20% Test Locked (n=885)",
        "validation_scheme": "Evaluasi Final Satu Kali (Test pernah dipakai pada P11-P12)",
        "metric": "Test AP | ROC-AUC | F1@0.50 | Brier",
        "result": (
            f"AP={m_test_final['ap']:.4f}, AUC={m_test_final['roc_auc']:.4f}, "
            f"F1={m_test_final['f1']:.4f}, Brier={m_test_final['brier']:.4f}"
        ),
        "runtime": f"fit={final_fit_sec:.4f}s, pred={test_pred_sec:.4f}s",
        "status": "Final Test (Needs Attention Independensi)",
        "notes": f"TP={m_test_final['tp']}, FP={m_test_final['fp']}, TN={m_test_final['tn']}, FN={m_test_final['fn']}.",
    })

    sens_lr_row = df_sens[df_sens["model"] == final_model_name].iloc[0]
    for s_idx, (_, sr) in enumerate(df_sens.iterrows(), start=1):
        exp_rows.append({
            "experiment_id": f"P14-SENS-{s_idx:02d}",
            "tanggal": run_date,
            "dataset_version": ds_ver,
            "model": sr["model"],
            "parameter": (
                "Nested CV inner 3-fold per outer fold (tanpa parameter Dev Set utama)"
                if sr["model"] == "DecisionTree (tuned Nested-CV)"
                else param_desc_map.get(sr["model"], "-")
            ),
            "seed": SEED,
            "split": f"Subset Dev (n={int(sr['n_dev'])}) & Test terkunci (n={int(sr['n_test'])})",
            "validation_scheme": "Analisis sensitivitas eksploratif definisi populasi target (5-fold CV tanpa Enrolled)",
            "metric": "CV AP | CV AUC | CV F1 | Test Eksploratif AP",
            "result": (
                f"CV_AP={sr['mean_cv_ap']:.4f}+-{sr['sd_cv_ap']:.4f}, "
                f"CV_AUC={sr['mean_cv_roc_auc']:.4f}, CV_F1={sr['mean_cv_f1']:.4f}, "
                f"Test_Eksploratif_AP={sr['test_ap_eksploratif']:.4f}"
            ),
            "runtime": f"mean_fit={sr['mean_fit_time_sec']:.4f}s",
            "status": "Eksploratif (Non-Kausal)",
            "notes": "Tidak dipakai memilih model utama; mengevaluasi efek definisi populasi Dropout vs Graduate.",
        })

    sens_nested_df = df_sens_folds[df_sens_folds["model"] == "DecisionTree (tuned Nested-CV)"].copy()
    sens_nested_folds_info = sens_nested_df[
        [
            "fold",
            "konfigurasi",
            "inner_cv_scheme",
            "inner_best_score_ap",
            "val_ap",
            "val_roc_auc",
            "val_f1",
            "tuning_time_sec",
            "refit_time_sec",
            "fit_time_sec",
        ]
    ].to_dict(orient="records")
    for _, snf in sens_nested_df.iterrows():
        exp_rows.append({
            "experiment_id": f"P14-SENS-NCV-F{int(snf['fold'])}",
            "tanggal": run_date,
            "dataset_version": ds_ver,
            "model": "DecisionTree (Sensitivitas Nested-CV Tanpa Enrolled)",
            "parameter": str(snf["konfigurasi"]),
            "seed": SEED,
            "split": f"Sensitivitas Outer Fold {int(snf['fold'])} (n_train={int(snf['n_train'])}, n_val={int(snf['n_val'])})",
            "validation_scheme": f"Sensitivitas Outer 5-fold + {snf['inner_cv_scheme']} (tanpa Enrolled)",
            "metric": "Inner CV AP | Outer Val AP | Outer AUC | Outer F1",
            "result": (
                f"inner_AP={snf['inner_best_score_ap']:.4f}, outer_AP={snf['val_ap']:.4f}, "
                f"AUC={snf['val_roc_auc']:.4f}, F1={snf['val_f1']:.4f}"
            ),
            "runtime": f"tuning={snf['tuning_time_sec']:.4f}s, refit={snf['refit_time_sec']:.4f}s, total={snf['fit_time_sec']:.4f}s",
            "status": "Sensitivitas Nested CV Outer Fold",
            "notes": "Parameter dipilih murni dari inner CV pada subset Dev Dropout vs Graduate tanpa selection leakage.",
        })
    pd.DataFrame(exp_rows).to_csv(REPORTS_DIR / "experiment_log.csv", index=False)

    total_sec = time.perf_counter() - t0_total
    collect_environment_info(experiment_note=f"Total runtime scripts/run_experiments.py = {total_sec:.4f}s")

    summary_payload = {
        "cpu": detect_cpu_name(),
        "seed": SEED,
        "dataset_lf_sha256": lf_hash,
        "audit": audit_info,
        "split_sizes": {"dev": int(len(X_dev)), "test": int(len(X_test)), "dev_dropout": int(y_dev.sum()), "test_dropout": int(y_test.sum())},
        "dt_tuning": {"best_params": dt_best_params, "best_cv_ap": float(df_dt_grid.iloc[0]["mean_test_score"]), "tuning_sec": dt_tune_sec},
        "nested_dt_fold_params": nested_folds_info,
        "sensitivity_nested_dt_fold_params": sens_nested_folds_info,
        "cv_summary": df_cv_summary.to_dict(orient="records"),
        "repeated_timing": df_timing.to_dict(orient="records"),
        "selected_model": final_model_name,
        "model_metadata": model_meta,
        "final_fit_sec": final_fit_sec,
        "test_predict_sec": test_pred_sec,
        "test_metrics_final": m_test_final,
        "test_metrics_dummy": m_test_dummy,
        "manual_verification_max_diff": float(df_manual["selisih_absolut"].max()),
        "sensitivity_no_enrolled": df_sens.to_dict(orient="records"),
        "total_runtime_sec": float(total_sec),
    }
    (LOGS_DIR / "run_summary.json").write_text(json.dumps(summary_payload, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Eksperimen end-to-end P14 selesai dalam {total_sec:.2f} detik.")
    print(f"Model terpilih : {final_model_name}")
    print(f"Test Set Final : AP={m_test_final['ap']:.4f}, ROC-AUC={m_test_final['roc_auc']:.4f}, F1@0.50={m_test_final['f1']:.4f}, Brier={m_test_final['brier']:.4f}")


if __name__ == "__main__":
    main()
