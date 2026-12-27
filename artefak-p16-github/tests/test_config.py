"""Unit tests for YAML configuration loader, schema validation, and strict 14-check manifest validator."""
from __future__ import annotations

import json
from pathlib import Path
import pytest
import yaml

from student_dropout_ml.config import CONFIG_PATH, DEFAULT_CONFIG, load_config
from student_dropout_ml.reporting import (
    build_evaluation_manifest,
    build_experiment_manifest,
    save_json,
    validate_evidence_status,
)


def _setup_valid_manifests(tmp_path: Path) -> tuple[Path, Path, Path]:
    metrics = tmp_path / "metrics"
    metrics.mkdir(parents=True, exist_ok=True)
    f_exp = tmp_path / "exp_out.csv"
    f_eval = tmp_path / "eval_out.csv"
    f_exp.write_text("col\n1\n", encoding="utf-8")
    f_eval.write_text("col\n2\n", encoding="utf-8")

    exp_m = build_experiment_manifest(
        config=DEFAULT_CONFIG,
        dataset_sha256=DEFAULT_CONFIG.dataset.expected_lf_sha256,
        output_files=[f_exp],
        model_name=DEFAULT_CONFIG.selected_model.name,
        model_parameters={"C": 0.3},
        validation_strategy="5-fold Stratified CV",
        run_id="run-test-001",
        repo_root=tmp_path,
    )
    eval_m = build_evaluation_manifest(
        run_id="run-test-001",
        config=DEFAULT_CONFIG,
        dataset_sha256=DEFAULT_CONFIG.dataset.expected_lf_sha256,
        output_files=[f_eval],
        historical_test_note="Historical held-out",
        repo_root=tmp_path,
    )
    save_json(exp_m, metrics / "experiment_manifest.json")
    save_json(eval_m, metrics / "evaluation_manifest.json")
    return metrics, f_exp, f_eval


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
    raw["split"]["test_size"] = 1.5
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


def test_manifest_verified_only_when_all_requirements_met(tmp_path: Path):
    metrics, _, _ = _setup_valid_manifests(tmp_path)
    res = validate_evidence_status(metrics_dir=metrics, config=DEFAULT_CONFIG, repo_root=tmp_path)
    assert res["status"] == "VERIFIED"
    assert res["checks_passed"] == res["checks_total"]


def test_manifest_missing_metadata_returns_not_verified(tmp_path: Path):
    res = validate_evidence_status(metrics_dir=tmp_path, config=DEFAULT_CONFIG, repo_root=tmp_path)
    assert res["status"] == "NOT_VERIFIED"
    assert res["checks_passed"] == 0


def test_manifest_wrong_output_hash_returns_failed(tmp_path: Path):
    metrics, _, f_eval = _setup_valid_manifests(tmp_path)
    f_eval.write_text("col\n999\n", encoding="utf-8")  # tamper output after manifest
    res = validate_evidence_status(metrics_dir=metrics, config=DEFAULT_CONFIG, repo_root=tmp_path)
    assert res["status"] == "FAILED"


def test_manifest_mismatched_run_id_returns_failed(tmp_path: Path):
    metrics, _, _ = _setup_valid_manifests(tmp_path)
    p = metrics / "evaluation_manifest.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    data["run_id"] = "run-other-999"
    p.write_text(json.dumps(data), encoding="utf-8")
    res = validate_evidence_status(metrics_dir=metrics, config=DEFAULT_CONFIG, repo_root=tmp_path)
    assert res["status"] == "FAILED"


def test_manifest_missing_output_file_returns_failed(tmp_path: Path):
    metrics, f_exp, _ = _setup_valid_manifests(tmp_path)
    f_exp.unlink()
    res = validate_evidence_status(metrics_dir=metrics, config=DEFAULT_CONFIG, repo_root=tmp_path)
    assert res["status"] == "FAILED"


def test_manifest_changed_config_returns_failed(tmp_path: Path):
    metrics, _, _ = _setup_valid_manifests(tmp_path)
    p = metrics / "experiment_manifest.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    data["config_sha256"] = "0" * 64
    p.write_text(json.dumps(data), encoding="utf-8")
    res = validate_evidence_status(metrics_dir=metrics, config=DEFAULT_CONFIG, repo_root=tmp_path)
    assert res["status"] == "FAILED"


def test_manifest_changed_dataset_hash_returns_failed(tmp_path: Path):
    metrics, _, _ = _setup_valid_manifests(tmp_path)
    p = metrics / "experiment_manifest.json"
    data = json.loads(p.read_text(encoding="utf-8"))
    data["dataset_sha256"] = "f" * 64
    p.write_text(json.dumps(data), encoding="utf-8")
    res = validate_evidence_status(metrics_dir=metrics, config=DEFAULT_CONFIG, repo_root=tmp_path)
    assert res["status"] == "FAILED"
