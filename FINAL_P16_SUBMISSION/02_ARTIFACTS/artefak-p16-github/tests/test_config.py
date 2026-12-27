"""Unit tests for YAML configuration loader, schema validation, and strict evidence validation."""
from __future__ import annotations

from pathlib import Path
import pytest
import yaml

from student_dropout_ml.config import CONFIG_PATH, DEFAULT_CONFIG, load_config
from student_dropout_ml.reporting import validate_evidence_status


def test_default_yaml_loads_and_matches_schema():
    cfg = load_config(CONFIG_PATH)
    assert cfg.project.seed == 42
    assert cfg.dataset.uci_id == 697
    assert cfg.split.cv_n_splits == 5
    assert cfg.split.inner_n_splits == 3
    assert cfg.split.test_size == 0.20
    assert cfg.selected_model.C == 0.3
    assert len(cfg.config_sha256) == 64
    assert cfg == DEFAULT_CONFIG


def test_invalid_yaml_values_raise_value_error(tmp_path: Path):
    raw = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    raw["split"]["test_size"] = 1.5  # invalid out-of-range
    bad_cfg = tmp_path / "bad.yaml"
    bad_cfg.write_text(yaml.safe_dump(raw), encoding="utf-8")
    with pytest.raises(ValueError, match="test_size"):
        load_config(bad_cfg)


def test_config_override_changes_experiment_parameters(tmp_path: Path):
    raw = yaml.safe_load(CONFIG_PATH.read_text(encoding="utf-8"))
    raw["project"]["seed"] = 123
    raw["selected_model"]["C"] = 1.0
    custom_cfg = tmp_path / "custom.yaml"
    custom_cfg.write_text(yaml.safe_dump(raw), encoding="utf-8")
    cfg = load_config(custom_cfg)
    assert cfg.project.seed == 123
    assert cfg.selected_model.C == 1.0
    assert cfg.config_sha256 != DEFAULT_CONFIG.config_sha256


def test_strict_evidence_validator_rejects_missing_manifest(tmp_path: Path):
    res = validate_evidence_status(metrics_dir=tmp_path)
    assert res["status"] == "NOT VERIFIED"
    assert res["checks_passed"] == 0
