"""Central YAML-backed configuration with schema validation for student_dropout_ml."""
from __future__ import annotations

from dataclasses import dataclass
import hashlib
from pathlib import Path
from typing import Any

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
CONFIG_PATH = REPO_ROOT / "configs" / "default.yaml"
DATA_RAW_DIR = REPO_ROOT / "data" / "raw"
RAW_DATA_PATH = DATA_RAW_DIR / "dataset_uci_697.csv"
REPORTS_DIR = REPO_ROOT / "reports"
TABLES_DIR = REPORTS_DIR / "tables"
FIGURES_DIR = REPORTS_DIR / "figures"
METRICS_DIR = REPORTS_DIR / "metrics"
ARTIFACTS_DIR = REPO_ROOT / "artifacts"

ARTICLE_DOI = "10.3390/data7110146"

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


@dataclass(frozen=True)
class ProjectSection:
    name: str
    seed: int


@dataclass(frozen=True)
class DatasetSection:
    uci_id: int
    name: str
    url: str
    zip_url: str
    doi: str
    license: str
    expected_lf_sha256: str
    delimiter: str
    target_col: str
    binary_target_col: str


@dataclass(frozen=True)
class SplitSection:
    test_size: float
    stratify_col: str
    cv_n_splits: int
    inner_n_splits: int
    threshold_default: float
    repeated_timing_runs: int


@dataclass(frozen=True)
class SelectedModelSection:
    name: str
    C: float
    solver: str
    max_iter: int


@dataclass(frozen=True)
class ProjectConfig:
    project: ProjectSection
    dataset: DatasetSection
    split: SplitSection
    selected_model: SelectedModelSection
    config_path: Path
    config_sha256: str


def compute_config_sha256(path: Path | None = None) -> str:
    """Compute normalized LF SHA-256 of a YAML configuration file."""
    p = Path(path) if path is not None else CONFIG_PATH
    if not p.is_file():
        raise FileNotFoundError(f"Configuration file not found: {p}")
    raw = p.read_bytes().replace(b"\r\n", b"\n")
    return hashlib.sha256(raw).hexdigest()


def _require_section(raw: dict[str, Any], key: str) -> dict[str, Any]:
    val = raw.get(key)
    if not isinstance(val, dict):
        raise ValueError(f"Missing or invalid required YAML section: '{key}'")
    return val


def _require_type(section: dict[str, Any], key: str, expected_type: type | tuple[type, ...], section_name: str) -> Any:
    if key not in section:
        raise ValueError(f"Missing required config key '{section_name}.{key}'")
    val = section[key]
    if isinstance(val, bool) and expected_type in (int, float, (int, float)):
        raise ValueError(f"Invalid boolean value for numeric config key '{section_name}.{key}'")
    if not isinstance(val, expected_type):
        raise ValueError(
            f"Invalid type for '{section_name}.{key}': expected {expected_type}, got {type(val).__name__}"
        )
    return val


def load_config(path: Path | str | None = None) -> ProjectConfig:
    """Load and strictly validate experiment configuration from YAML."""
    cfg_path = Path(path) if path is not None else CONFIG_PATH
    if not cfg_path.is_file():
        raise FileNotFoundError(f"Configuration YAML not found: {cfg_path}")

    raw = yaml.safe_load(cfg_path.read_text(encoding="utf-8"))
    if not isinstance(raw, dict):
        raise ValueError(f"Configuration YAML must be a mapping: {cfg_path}")

    p_sec = _require_section(raw, "project")
    d_sec = _require_section(raw, "dataset")
    s_sec = _require_section(raw, "split")
    m_sec = _require_section(raw, "selected_model")

    seed = _require_type(p_sec, "seed", int, "project")
    if seed < 0:
        raise ValueError(f"project.seed must be >= 0, got {seed}")

    test_size = float(_require_type(s_sec, "test_size", (int, float), "split"))
    if not (0.0 < test_size < 1.0):
        raise ValueError(f"split.test_size must be in (0, 1), got {test_size}")

    cv_n_splits = _require_type(s_sec, "cv_n_splits", int, "split")
    inner_n_splits = _require_type(s_sec, "inner_n_splits", int, "split")
    if cv_n_splits < 2 or inner_n_splits < 2:
        raise ValueError(f"CV splits must be >= 2, got cv={cv_n_splits}, inner={inner_n_splits}")

    threshold = float(_require_type(s_sec, "threshold_default", (int, float), "split"))
    if not (0.0 < threshold < 1.0):
        raise ValueError(f"split.threshold_default must be in (0, 1), got {threshold}")

    timing_runs = _require_type(s_sec, "repeated_timing_runs", int, "split")
    if timing_runs < 1:
        raise ValueError(f"split.repeated_timing_runs must be >= 1, got {timing_runs}")

    c_val = float(_require_type(m_sec, "C", (int, float), "selected_model"))
    max_iter = _require_type(m_sec, "max_iter", int, "selected_model")
    if c_val <= 0.0 or max_iter < 1:
        raise ValueError(f"selected_model.C must be > 0 and max_iter >= 1, got C={c_val}, max_iter={max_iter}")

    sha = compute_config_sha256(cfg_path)
    return ProjectConfig(
        project=ProjectSection(
            name=_require_type(p_sec, "name", str, "project"),
            seed=seed,
        ),
        dataset=DatasetSection(
            uci_id=_require_type(d_sec, "uci_id", int, "dataset"),
            name=_require_type(d_sec, "name", str, "dataset"),
            url=_require_type(d_sec, "url", str, "dataset"),
            zip_url=_require_type(d_sec, "zip_url", str, "dataset"),
            doi=_require_type(d_sec, "doi", str, "dataset"),
            license=_require_type(d_sec, "license", str, "dataset"),
            expected_lf_sha256=_require_type(d_sec, "expected_lf_sha256", str, "dataset"),
            delimiter=_require_type(d_sec, "delimiter", str, "dataset"),
            target_col=_require_type(d_sec, "target_col", str, "dataset"),
            binary_target_col=_require_type(d_sec, "binary_target_col", str, "dataset"),
        ),
        split=SplitSection(
            test_size=test_size,
            stratify_col=_require_type(s_sec, "stratify_col", str, "split"),
            cv_n_splits=cv_n_splits,
            inner_n_splits=inner_n_splits,
            threshold_default=threshold,
            repeated_timing_runs=timing_runs,
        ),
        selected_model=SelectedModelSection(
            name=_require_type(m_sec, "name", str, "selected_model"),
            C=c_val,
            solver=_require_type(m_sec, "solver", str, "selected_model"),
            max_iter=max_iter,
        ),
        config_path=cfg_path,
        config_sha256=sha,
    )


# Single source of truth loaded dynamically from configs/default.yaml
DEFAULT_CONFIG: ProjectConfig = load_config(CONFIG_PATH)

SEED: int = DEFAULT_CONFIG.project.seed
CV_N_SPLITS: int = DEFAULT_CONFIG.split.cv_n_splits
INNER_N_SPLITS: int = DEFAULT_CONFIG.split.inner_n_splits
TEST_SIZE: float = DEFAULT_CONFIG.split.test_size
THRESHOLD_DEFAULT: float = DEFAULT_CONFIG.split.threshold_default
REPEATED_TIMING_RUNS: int = DEFAULT_CONFIG.split.repeated_timing_runs
LOGREG_SELECTED_C: float = DEFAULT_CONFIG.selected_model.C

UCI_DATASET_ID: int = DEFAULT_CONFIG.dataset.uci_id
UCI_PAGE_URL: str = DEFAULT_CONFIG.dataset.url
UCI_ZIP_URL: str = DEFAULT_CONFIG.dataset.zip_url
UCI_DOI: str = DEFAULT_CONFIG.dataset.doi
LICENSE_NAME: str = DEFAULT_CONFIG.dataset.license
EXPECTED_LF_SHA256: str = DEFAULT_CONFIG.dataset.expected_lf_sha256
TARGET_COL: str = DEFAULT_CONFIG.dataset.target_col
BINARY_TARGET_COL: str = DEFAULT_CONFIG.dataset.binary_target_col
