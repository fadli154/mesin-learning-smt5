"""Konfigurasi terpusat eksperimen Pertemuan 14."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
RAW_DATA_PATH = RAW_DATA_DIR / "dataset-asli.csv"
DATA_DICTIONARY_PATH = DATA_DIR / "data_dictionary.csv"

OUTPUTS_DIR = PROJECT_ROOT / "outputs"
TABLES_DIR = OUTPUTS_DIR / "tables"
FIGURES_DIR = OUTPUTS_DIR / "figures"
LOGS_DIR = OUTPUTS_DIR / "logs"
MODELS_DIR = OUTPUTS_DIR / "models"
REPORTS_DIR = PROJECT_ROOT / "reports"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

SEED = 42
CV_N_SPLITS = 5
TEST_SIZE = 0.20
THRESHOLD_DEFAULT = 0.50
REPEATED_TIMING_RUNS = 5
LOGREG_SELECTED_C = 0.3

UCI_DATASET_ID = 697
UCI_PAGE_URL = "https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success"
UCI_ZIP_URL = "https://archive.ics.uci.edu/static/public/697/predict+students+dropout+and+academic+success.zip"
UCI_DOI = "10.24432/C5MC89"
ARTICLE_DOI = "10.3390/data7110146"
LICENSE_NAME = "CC BY 4.0"
EXPECTED_LF_SHA256 = "19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71"

TARGET_COL = "Target"
BINARY_TARGET_COL = "label_dropout"

NUMERIC_FEATURES: list[str] = [
    "Application order",
    "Previous qualification (grade)",
    "Admission grade",
    "Age at enrollment",
    "Unemployment rate",
    "Inflation rate",
    "GDP",
    "Curricular units 1st sem (credited)",
    "Curricular units 1st sem (enrolled)",
    "Curricular units 1st sem (evaluations)",
    "Curricular units 1st sem (approved)",
    "Curricular units 1st sem (grade)",
    "Curricular units 1st sem (without evaluations)",
]

BINARY_FEATURES: list[str] = [
    "Daytime/evening attendance",
    "Displaced",
    "Educational special needs",
    "Gender",
    "Scholarship holder",
    "International",
]

NOMINAL_FEATURES: list[str] = [
    "Marital status",
    "Application mode",
    "Course",
    "Previous qualification",
    "Nacionality",
    "Mother's qualification",
    "Father's qualification",
    "Mother's occupation",
    "Father's occupation",
]

FEATURES_28: list[str] = NUMERIC_FEATURES + BINARY_FEATURES + NOMINAL_FEATURES

EXCLUDED_SEM2_FEATURES: list[str] = [
    "Curricular units 2nd sem (credited)",
    "Curricular units 2nd sem (enrolled)",
    "Curricular units 2nd sem (evaluations)",
    "Curricular units 2nd sem (approved)",
    "Curricular units 2nd sem (grade)",
    "Curricular units 2nd sem (without evaluations)",
]

EXCLUDED_PAYMENT_FEATURES: list[str] = [
    "Debtor",
    "Tuition fees up to date",
]

SUBGROUP_COLS: list[str] = [
    "Gender",
    "Scholarship holder",
    "Displaced",
    "Age at enrollment",
]


def ensure_output_dirs() -> None:
    """Membuat seluruh direktori keluaran proyek bila belum tersedia."""
    for folder in (TABLES_DIR, FIGURES_DIR, LOGS_DIR, MODELS_DIR, REPORTS_DIR):
        folder.mkdir(parents=True, exist_ok=True)


def build_experiment_config_dict() -> dict[str, Any]:
    """Menyusun konfigurasi eksperimen terpusat dalam struktur JSON-serializable."""
    return {
        "project_name": "Prediksi Risiko Dropout Mahasiswa Berdasarkan Data Akhir Semester Pertama",
        "author": {"nama": "Fadli Hifziansyah", "nim": "241730042", "kelas": "5 INF B"},
        "seed": SEED,
        "cv_scheme": f"StratifiedKFold(n_splits={CV_N_SPLITS}, shuffle=True, random_state={SEED})",
        "cv_n_splits": CV_N_SPLITS,
        "test_size": TEST_SIZE,
        "threshold_default": THRESHOLD_DEFAULT,
        "repeated_timing_runs": REPEATED_TIMING_RUNS,
        "primary_metric": "average_precision",
        "target_col": TARGET_COL,
        "binary_target_col": BINARY_TARGET_COL,
        "binary_mapping": {"Dropout": 1, "Graduate": 0, "Enrolled": 0},
        "dataset": {
            "uci_id": UCI_DATASET_ID,
            "uci_page_url": UCI_PAGE_URL,
            "uci_zip_url": UCI_ZIP_URL,
            "doi": UCI_DOI,
            "article_doi": ARTICLE_DOI,
            "license": LICENSE_NAME,
            "expected_lf_sha256": EXPECTED_LF_SHA256,
            "raw_relative_path": "data/raw/dataset-asli.csv",
        },
        "features": {
            "total_selected": len(FEATURES_28),
            "numeric": NUMERIC_FEATURES,
            "binary": BINARY_FEATURES,
            "nominal": NOMINAL_FEATURES,
            "excluded_sem2": EXCLUDED_SEM2_FEATURES,
            "excluded_payment_ambiguous_time": EXCLUDED_PAYMENT_FEATURES,
        },
        "models_compared": [
            "DummyClassifier (prior)",
            "LogisticRegression (C=1.0, default)",
            "LogisticRegression (C=0.3, P12)",
            "DecisionTree (default)",
            "DecisionTree (tuned Nested-CV)",
            "MLPClassifier ((32,) ReLU, ES)",
        ],
        "selected_final_model": f"LogisticRegression (C={LOGREG_SELECTED_C}, solver=lbfgs, max_iter=2000)",
    }


def export_experiment_config(output_path: Path | None = None) -> Path:
    """Menyimpan konfigurasi eksperimen ke experiment_config.json."""
    target = output_path or (PROJECT_ROOT / "experiment_config.json")
    target.write_text(json.dumps(build_experiment_config_dict(), indent=2, ensure_ascii=False), encoding="utf-8")
    return target
