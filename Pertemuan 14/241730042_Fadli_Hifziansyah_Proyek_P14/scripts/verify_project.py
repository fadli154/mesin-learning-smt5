"""Verifikasi teknis proyek P14 (kelengkapan berkas, checksum, skema, finiteness metrik, kompatibilitas model, konsistensi, & audit statis)."""
from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
import sys
import unittest
import warnings

import joblib
import nbformat
import numpy as np
import pandas as pd
import sklearn

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import (
    BINARY_FEATURES,
    BINARY_TARGET_COL,
    EXPECTED_LF_SHA256,
    FEATURES_28,
    NOMINAL_FEATURES,
    SEED,
    TARGET_COL,
)
from src.data_loader import compute_lf_sha256, load_raw_dataset
from src.preprocessing import validate_feature_columns

REQUIRED_FILES = [
    "README.md",
    "requirements.txt",
    "requirements-lock.txt",
    "experiment_config.json",
    "environment_info.txt",
    "data/raw/README.md",
    "data/raw/dataset-asli.csv",
    "data/processed/README.md",
    "data/data_dictionary.csv",
    "notebooks/01_exploratory_data_analysis.ipynb",
    "notebooks/241730042_Fadli_Hifziansyah_P14_TugasML.ipynb",
    "src/__init__.py",
    "src/config.py",
    "src/data_loader.py",
    "src/preprocessing.py",
    "src/models.py",
    "src/evaluation.py",
    "src/reporting.py",
    "scripts/download_data.py",
    "scripts/run_experiments.py",
    "scripts/verify_project.py",
    "outputs/models/final_logreg_pipeline.joblib",
    "outputs/models/final_logreg_pipeline_meta.json",
    "tests/test_data.py",
    "tests/test_preprocessing.py",
    "tests/test_pipeline.py",
    "tests/test_verifier_and_downloader.py",
]

REQUIRED_REPORTS = [
    "reports/workspace_inventory.md",
    "reports/data_audit.md",
    "reports/experiment_log.csv",
    "reports/decision_log.md",
    "reports/evidence_map.csv",
    "reports/model_card.md",
    "reports/limitations_ethics.md",
    "reports/article_draft_metode_hasil.md",
    "reports/FINAL_AUDIT_P14.md",
    "reports/reproducibility/unit_tests.log",
    "reports/reproducibility/cli_execution.log",
    "reports/reproducibility/verifier_execution.log",
    "reports/reproducibility/notebook_p14_execution.log",
    "reports/reproducibility/clean_room_test.log",
    "reports/reproducibility/clean_room_artifact_comparison.csv",
    "reports/reproducibility/reproducibility_summary.md",
]

REQUIRED_TABLES = [
    "01_audit_dataset_p14.csv",
    "02_decision_tree_gridsearch_cv.csv",
    "03_cv_per_fold_p14.csv",
    "04_cv_model_comparison_summary.csv",
    "05_repeated_timing_benchmark.csv",
    "06_final_test_evaluation_p14.csv",
    "07_manual_confusion_verification.csv",
    "08_error_analysis_test_cases.csv",
    "09_subgroup_audit_test.csv",
    "10_sensitivity_no_enrolled.csv",
    "11_sensitivity_no_enrolled_per_fold.csv",
]

REQUIRED_FIGURES = [
    "01_eda_target_and_key_features.png",
    "02_cv_model_comparison_ap_roc_brier.png",
    "03_final_test_roc_pr_confusion.png",
    "04_subgroup_and_error_profile.png",
]


def _check_unit_interval_and_finite(val: float, label: str) -> None:
    if not isinstance(val, (int, float, np.floating, np.integer)) or not math.isfinite(float(val)):
        raise ValueError(f"Metrik '{label}' bernilai NaN atau Infinity ({val}).")
    if not (0.0 <= float(val) <= 1.0):
        raise ValueError(f"Metrik '{label}' berada di luar rentang [0, 1]: {val}.")


def check_model_artifact_compatibility(
    models_dir: Path,
    features_expected: list[str],
    sample_df: pd.DataFrame,
) -> dict[str, str]:
    """Memeriksa metadata versi & checksum artefak sebelum deserialisasi serta mendeteksi InconsistentVersionWarning."""
    model_path = models_dir / "final_logreg_pipeline.joblib"
    meta_path = models_dir / "final_logreg_pipeline_meta.json"
    if not model_path.is_file():
        raise FileNotFoundError(f"Artefak model final tidak ditemukan: {model_path}")
    if not meta_path.is_file():
        raise FileNotFoundError(f"Metadata versi artefak model tidak ditemukan: {meta_path}")

    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    actual_sha = hashlib.sha256(model_path.read_bytes()).hexdigest()
    if meta.get("artifact_sha256") != actual_sha:
        raise ValueError(f"Checksum SHA-256 artefak model tidak cocok dengan metadata: {actual_sha} != {meta.get('artifact_sha256')}.")

    expected_sk = str(meta.get("scikit_learn_version", ""))
    runtime_sk = str(sklearn.__version__)
    if expected_sk != runtime_sk:
        msg = (
            f"NEEDS ATTENTION: Ketidakcocokan versi scikit-learn pada artefak model "
            f"(artefak={expected_sk}, runtime={runtime_sk}). Jangan memuat model lintas versi secara diam-diam. "
            f"Gunakan Python {meta.get('python_version')} dan 'pip install -r requirements-lock.txt' lalu jalankan ulang 'python scripts/run_experiments.py'."
        )
        print(msg)
        raise RuntimeError(msg)

    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        loaded_model = joblib.load(model_path)

    version_warnings = [w for w in caught if "InconsistentVersionWarning" in type(w.message).__name__]
    if version_warnings:
        msg = (
            f"NEEDS ATTENTION: Terdeteksi InconsistentVersionWarning saat memuat {model_path.name}: "
            f"{version_warnings[0].message}. Bangun ulang lingkungan dari requirements-lock.txt."
        )
        print(msg)
        raise RuntimeError(msg)

    sample_probs = loaded_model.predict_proba(sample_df[features_expected].head(5))[:, 1]
    if len(sample_probs) != 5 or any((not math.isfinite(float(p))) or not (0.0 <= float(p) <= 1.0) for p in sample_probs):
        raise ValueError(f"Probabilitas prediksi model final tidak valid: {sample_probs}")
    return {"status": "PASS", "scikit_learn_version": runtime_sk, "artifact_sha256": actual_sha}


def verify_all(
    project_root: Path | None = None,
    strict_reports: bool = True,
    run_unit_tests: bool = True,
    check_notebooks: bool = True,
    check_repro_logs: bool = True,
) -> None:
    """Memeriksa seluruh validasi teknis reproduksibilitas tanpa mensyaratkan model mengalahkan baseline."""
    root = (project_root or PROJECT_ROOT).resolve()
    tables_dir = root / "outputs" / "tables"
    figures_dir = root / "outputs" / "figures"
    logs_dir = root / "outputs" / "logs"
    models_dir = root / "outputs" / "models"
    reports_dir = root / "reports"
    raw_path = root / "data" / "raw" / "dataset-asli.csv"

    # 1. File wajib & laporan (strict_reports aktif secara default saat final validation)
    expected_files = list(REQUIRED_FILES)
    if strict_reports:
        for rep in REQUIRED_REPORTS:
            if (not check_repro_logs) and rep.startswith("reports/reproducibility/"):
                continue
            expected_files.append(rep)
    missing_core = [rel for rel in expected_files if not (root / rel).is_file()]
    if missing_core:
        raise FileNotFoundError(f"Berkas proyek wajib tidak ditemukan: {missing_core}")

    # Audit requirements-lock.txt bersih (tanpa dependensi global terlarang)
    lock_text = (root / "requirements-lock.txt").read_text(encoding="utf-8").lower()
    for bad_pkg in ["torch", "pywin32", "graphify", "mcp=="]:
        if bad_pkg in lock_text:
            raise ValueError(f"requirements-lock.txt masih mengandung dependensi tidak digunakan: {bad_pkg}")

    # 2. Checksum dataset mentah
    actual_hash = compute_lf_sha256(raw_path)
    if actual_hash != EXPECTED_LF_SHA256:
        raise ValueError(f"Hash SHA-256 LF dataset tidak cocok: {actual_hash} != {EXPECTED_LF_SHA256}")

    # 3. Skema dataset mentah & kamus data 37 kolom (nominal/biner/target harus NA pada min/max)
    df = load_raw_dataset(raw_path, verify_hash=True)
    raw_cols = [c for c in df.columns if c != BINARY_TARGET_COL]
    if df.shape[0] != 4424 or len(raw_cols) != 37:
        raise ValueError(f"Dimensi dataset tidak sesuai: {df.shape[0]} x {len(raw_cols)} (seharusnya 4424 x 37).")
    if int(df[raw_cols].isna().sum().sum()) != 0 or int(df[raw_cols].duplicated().sum()) != 0:
        raise ValueError("Dataset mentah mengandung missing value atau duplikat tak terduga.")
    validate_feature_columns(df[FEATURES_28])

    dd_df = pd.read_csv(root / "data" / "data_dictionary.csv", keep_default_na=False)
    for req_col in ["Feature", "Variable Type", "Data Type", "Description", "Role", "Used/Excluded", "Reason", "min_val", "max_val", "categories"]:
        if req_col not in dd_df.columns:
            raise ValueError(f"Kolom wajib '{req_col}' tidak ada pada data/data_dictionary.csv.")
    if len(dd_df) != 37:
        raise ValueError(f"data_dictionary.csv harus memuat 37 kolom, terukur {len(dd_df)}.")
    cat_cols = set(NOMINAL_FEATURES) | set(BINARY_FEATURES) | {TARGET_COL}
    bad_cat_dd = dd_df[dd_df["Feature"].isin(cat_cols) & ((dd_df["min_val"] != "NA") | (dd_df["max_val"] != "NA"))]
    if not bad_cat_dd.empty:
        raise ValueError(f"Kamus data kolom kategorikal masih memuat min/max numerik: {bad_cat_dd['Feature'].tolist()}")

    # 4. Kelengkapan tabel CSV & grafik PNG
    for tbl in REQUIRED_TABLES:
        p_tbl = tables_dir / tbl
        if not p_tbl.is_file():
            raise FileNotFoundError(f"Tabel luaran wajib tidak ditemukan: {p_tbl}")
    for fig in REQUIRED_FIGURES:
        p_fig = figures_dir / fig
        if not p_fig.is_file() or p_fig.stat().st_size <= 10_000:
            raise FileNotFoundError(f"Grafik luaran tidak ditemukan atau terlalu kecil: {p_fig}")

    # 5 & 6. Finiteness & rentang metrik pada seluruh CSV hasil dan run_summary.json
    df_folds = pd.read_csv(tables_dir / "03_cv_per_fold_p14.csv")
    df_cv = pd.read_csv(tables_dir / "04_cv_model_comparison_summary.csv")
    df_test = pd.read_csv(tables_dir / "06_final_test_evaluation_p14.csv")
    df_manual = pd.read_csv(tables_dir / "07_manual_confusion_verification.csv")
    df_err = pd.read_csv(tables_dir / "08_error_analysis_test_cases.csv")
    df_sub = pd.read_csv(tables_dir / "09_subgroup_audit_test.csv")
    df_sens = pd.read_csv(tables_dir / "10_sensitivity_no_enrolled.csv")
    df_sens_folds = pd.read_csv(tables_dir / "11_sensitivity_no_enrolled_per_fold.csv")

    fold_unit_cols = [
        "train_ap", "val_ap", "val_roc_auc", "val_precision", "val_recall",
        "val_specificity", "val_f1", "val_accuracy", "val_balanced_accuracy", "val_brier",
    ]
    for col in fold_unit_cols:
        for idx_r, val in enumerate(df_folds[col]):
            _check_unit_interval_and_finite(val, f"03_cv_per_fold[{idx_r}].{col}")
    if "konfigurasi" not in df_folds.columns or "inner_cv_scheme" not in df_folds.columns:
        raise ValueError("03_cv_per_fold_p14.csv harus memuat kolom 'konfigurasi' dan 'inner_cv_scheme'.")

    cv_unit_cols = [
        "mean_train_ap", "mean_cv_ap", "sd_cv_ap", "mean_cv_roc_auc", "sd_cv_roc_auc",
        "mean_cv_f1", "sd_cv_f1", "mean_cv_recall", "mean_cv_precision",
        "mean_cv_specificity", "mean_cv_accuracy", "mean_cv_balanced_acc", "mean_cv_brier", "sd_cv_brier",
    ]
    for col in cv_unit_cols:
        for idx_r, val in enumerate(df_cv[col]):
            _check_unit_interval_and_finite(val, f"04_cv_summary[{idx_r}].{col}")

    test_unit_cols = ["ap", "roc_auc", "precision", "recall", "specificity", "fpr", "f1", "accuracy", "balanced_accuracy", "brier"]
    for idx_r, row in df_test.iterrows():
        for col in test_unit_cols:
            _check_unit_interval_and_finite(row[col], f"06_final_test[{idx_r}].{col}")
        total_cm = int(row["tp"]) + int(row["fp"]) + int(row["tn"]) + int(row["fn"])
        if total_cm != int(row["n"]):
            raise ValueError(f"Jumlah TP+FP+TN+FN ({total_cm}) != n ({row['n']}) pada baris {idx_r} 06_final_test.")

    # Verifikasi error analysis & subgroup (Wilson CI + denominator + SCREENING_OK / INSUFFICIENT_EVIDENCE)
    for col in ["sumber_prediksi", "risiko_jika_diabaikan"]:
        if col not in df_err.columns:
            raise ValueError(f"08_error_analysis_test_cases.csv harus memuat kolom '{col}'.")
    req_sub_cols = [
        "subgroup_name", "subgroup_value", "n_total", "n_positive", "n_negative", "support",
        "TP", "FP", "TN", "FN", "precision", "recall", "recall_ci_lower", "recall_ci_upper",
        "specificity", "fpr", "fpr_ci_lower", "fpr_ci_upper", "f1", "evidence_status",
    ]
    for col in req_sub_cols:
        if col not in df_sub.columns:
            raise ValueError(f"09_subgroup_audit_test.csv harus memuat kolom '{col}'.")
    if bool(np.isinf(df_sub.select_dtypes(include=[np.number]).to_numpy()).any()):
        raise ValueError("09_subgroup_audit_test.csv mengandung nilai Infinity.")

    # Verifikasi sensitivitas eksploratif + Nested CV per fold
    for col in ["mean_cv_ap", "sd_cv_ap", "mean_cv_roc_auc", "mean_cv_f1", "mean_cv_brier", "test_ap_eksploratif", "test_roc_auc_eksploratif", "test_f1_eksploratif", "test_brier_eksploratif"]:
        for idx_r, val in enumerate(df_sens[col]):
            _check_unit_interval_and_finite(val, f"10_sensitivity[{idx_r}].{col}")
    if "jenis_analisis" not in df_sens.columns or not df_sens["jenis_analisis"].str.contains("eksploratif", case=False).all():
        raise ValueError("10_sensitivity_no_enrolled.csv harus menandai jenis_analisis sebagai eksploratif.")
    if "DecisionTree (tuned Nested-CV)" not in set(df_sens["model"]):
        raise ValueError("10_sensitivity_no_enrolled.csv harus memuat 'DecisionTree (tuned Nested-CV)'.")
    sens_dt_folds = df_sens_folds[df_sens_folds["model"] == "DecisionTree (tuned Nested-CV)"]
    if len(sens_dt_folds) != 5 or not sens_dt_folds["konfigurasi"].str.contains("NestedCV").all():
        raise ValueError("11_sensitivity_no_enrolled_per_fold.csv harus memuat 5 baris Nested-CV dengan konfigurasi per fold.")

    # 7 & 10. Kompatibilitas versi & validitas artefak model .joblib
    check_model_artifact_compatibility(models_dir, FEATURES_28, df)

    # 8 & 9. Konsistensi run_summary.json, experiment_config.json, CSV summary, test evaluation, & manual check
    cfg = json.loads((root / "experiment_config.json").read_text(encoding="utf-8"))
    summary_path = logs_dir / "run_summary.json"
    if not summary_path.is_file():
        raise FileNotFoundError(f"run_summary.json tidak ditemukan: {summary_path}")
    summary = json.loads(summary_path.read_text(encoding="utf-8"))

    if int(cfg["seed"]) != SEED or int(summary["seed"]) != SEED:
        raise ValueError(f"Seed tidak konsisten: config={cfg['seed']}, summary={summary['seed']}, expected={SEED}.")
    if summary["dataset_lf_sha256"] != EXPECTED_LF_SHA256:
        raise ValueError("dataset_lf_sha256 di run_summary.json tidak cocok.")

    dropout_n = int((df[BINARY_TARGET_COL] == 1).sum())
    non_dropout_n = int((df[BINARY_TARGET_COL] == 0).sum())
    if int(summary["audit"]["n_rows"]) != len(df) or int(summary["audit"]["binary_dropout_count"]) != dropout_n or int(summary["audit"]["binary_non_dropout_count"]) != non_dropout_n:
        raise ValueError("Distribusi kelas di run_summary.json tidak sesuai dataset mentah.")
    if int(summary["split_sizes"]["dev_dropout"]) + int(summary["split_sizes"]["test_dropout"]) != dropout_n:
        raise ValueError("Jumlah dropout pada split dev + test tidak sama dengan total dropout dataset.")

    sum_cv_list = summary["cv_summary"]
    if len(sum_cv_list) != len(df_cv):
        raise ValueError(f"Jumlah model di run_summary ({len(sum_cv_list)}) != 04_cv_model_comparison_summary.csv ({len(df_cv)}).")
    for s_row, (_, csv_row) in zip(sum_cv_list, df_cv.iterrows()):
        if s_row["model"] != csv_row["model"]:
            raise ValueError(f"Urutan/nama model tidak cocok: {s_row['model']} vs {csv_row['model']}.")
        for metric_key in ["mean_cv_ap", "sd_cv_ap", "mean_cv_roc_auc", "mean_cv_f1", "mean_cv_brier"]:
            _check_unit_interval_and_finite(s_row[metric_key], f"run_summary.{s_row['model']}.{metric_key}")
            if not math.isclose(float(s_row[metric_key]), float(csv_row[metric_key]), abs_tol=1e-9):
                raise ValueError(
                    f"Ketidakkonsistenan {metric_key} untuk {s_row['model']}: summary={s_row[metric_key]} vs csv={csv_row[metric_key]}."
                )

    final_name = summary["selected_model"]
    csv_final_match = df_test[df_test["model"] == final_name]
    if csv_final_match.empty:
        raise ValueError(f"Model terpilih '{final_name}' tidak ditemukan pada 06_final_test_evaluation_p14.csv.")
    csv_final = csv_final_match.iloc[0]
    for k in test_unit_cols:
        _check_unit_interval_and_finite(summary["test_metrics_final"][k], f"summary.test_metrics_final.{k}")
        if not math.isclose(float(summary["test_metrics_final"][k]), float(csv_final[k]), abs_tol=1e-9):
            raise ValueError(f"Ketidakkonsistenan test.{k}: summary={summary['test_metrics_final'][k]} vs csv={csv_final[k]}.")
    if float(summary["manual_verification_max_diff"]) >= 1e-12 or float(df_manual["selisih_absolut"].max()) >= 1e-12:
        raise ValueError("Verifikasi manual confusion matrix melebihi toleransi 1e-12.")

    if strict_reports:
        df_exp_log = pd.read_csv(reports_dir / "experiment_log.csv")
        req_exp_cols = [
            "experiment_id", "tanggal", "dataset_version", "model", "parameter",
            "seed", "split", "validation_scheme", "metric", "result", "runtime", "status", "notes",
        ]
        missing_exp = [c for c in req_exp_cols if c not in df_exp_log.columns]
        if missing_exp:
            raise ValueError(f"Kolom experiment_log.csv tidak lengkap: {missing_exp}")
        for f_num in range(1, 6):
            if f"P14-NCV-F{f_num}" not in set(df_exp_log["experiment_id"]):
                raise ValueError(f"Baris Nested CV per-fold 'P14-NCV-F{f_num}' tidak ada pada experiment_log.csv.")
            if f"P14-SENS-NCV-F{f_num}" not in set(df_exp_log["experiment_id"]):
                raise ValueError(f"Baris Nested CV sensitivitas 'P14-SENS-NCV-F{f_num}' tidak ada pada experiment_log.csv.")

    # 11. Audit statis kode & integritas notebook tanpa hidden state
    for sub in ["src", "scripts", "tests", "notebooks"]:
        for path_f in (root / sub).rglob("*"):
            if path_f.is_file() and path_f.suffix in {".py", ".ipynb"}:
                if path_f.name == "verify_project.py":
                    continue
                txt = path_f.read_text(encoding="utf-8")
                txt_low = txt.lower()
                for forbidden in ["c:\\\\fadli", "c:\\fadli", "c:/fadli", "c:\\\\users", "c:\\users", "c:/users", "except exception:"]:
                    if forbidden in txt_low:
                        raise ValueError(f"Terdeteksi pola terlarang '{forbidden}' pada {path_f.relative_to(root)}.")

    if check_notebooks:
        for nb_rel in ["notebooks/01_exploratory_data_analysis.ipynb", "notebooks/241730042_Fadli_Hifziansyah_P14_TugasML.ipynb"]:
            nb_path = root / nb_rel
            nb_obj = nbformat.read(nb_path, as_version=4)
            code_cells = [c for c in nb_obj.cells if c.cell_type == "code"]
            execs = [c.execution_count for c in code_cells]
            if execs != list(range(1, len(code_cells) + 1)):
                raise ValueError(f"Urutan eksekusi notebook {nb_rel} tidak berurutan (indikasi hidden state): {execs}.")
            errs = [o for c in code_cells for o in c.outputs if o.output_type == "error"]
            if errs:
                raise ValueError(f"Notebook {nb_rel} masih mengandung output error: {errs[0].get('ename')}.")

    # 10. Unit test suite (opsional saat dipanggil dari dalam unit test agar tidak rekursif)
    if run_unit_tests:
        suite = unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_*.py")
        res = unittest.TextTestRunner(verbosity=2).run(suite)
        if not res.wasSuccessful():
            raise AssertionError("Sebagian unit test gagal pada verify_project.py.")

    print("VERIFY_PROJECT: LULUS seluruh validasi teknis reproduksibilitas, kompatibilitas model, konsistensi, dan integritas.")


def main() -> None:
    skip_reports = "--skip-reports" in sys.argv
    verify_all(
        project_root=PROJECT_ROOT,
        strict_reports=not skip_reports,
        run_unit_tests=True,
        check_notebooks=True,
        check_repro_logs=not skip_reports,
    )


if __name__ == "__main__":
    main()
