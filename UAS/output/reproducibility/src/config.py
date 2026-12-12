"""Konfigurasi terpusat berbasis path relatif untuk reproduksibilitas portabel UAS."""
from __future__ import annotations

from pathlib import Path

REPRO_ROOT = Path(__file__).resolve().parents[1]
OUTPUT_ROOT = REPRO_ROOT.parent
EXPERIMENTS_DIR = OUTPUT_ROOT / "experiments"
FINAL_EXP_DIR = EXPERIMENTS_DIR / "final"
HARMONIZED_EXP_DIR = EXPERIMENTS_DIR / "harmonized_nested_cv"
ORIGINAL_EXP_DIR = EXPERIMENTS_DIR / "original"
TABLES_DIR = OUTPUT_ROOT / "tables"
FIGURES_DIR = OUTPUT_ROOT / "figures"
AUDITS_DIR = OUTPUT_ROOT / "audits"

DATA_DIR = REPRO_ROOT / "data"
RAW_DATA_PATH = DATA_DIR / "raw" / "dataset-asli.csv"
CONFIG_JSON_PATH = REPRO_ROOT / "config" / "experiment_config.json"

SEED = 42
CV_N_SPLITS = 5
INNER_N_SPLITS = 3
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
