"""Environment reporting, SHA-256 hashing, experiment/evaluation manifests, and strict evidence validation."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
import platform
from pathlib import Path
from typing import Any
import uuid

import joblib
import matplotlib
import numpy as np
import pandas as pd
import scipy
import sklearn

from .config import DEFAULT_CONFIG, FEATURES_28, ProjectConfig, REPO_ROOT


def compute_file_sha256(path: Path) -> str:
    """Compute exact binary SHA-256 digest of a file."""
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def collect_environment_info(config: ProjectConfig | None = None) -> dict[str, Any]:
    """Capture runtime software/hardware metadata without exposing local usernames."""
    cfg = config or DEFAULT_CONFIG
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "python_version": platform.python_version(),
        "os_platform": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "logical_cpu_cores": os.cpu_count(),
        "package_versions": {
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scipy": scipy.__version__,
            "scikit_learn": sklearn.__version__,
            "matplotlib": matplotlib.__version__,
            "joblib": joblib.__version__,
        },
        "seed": cfg.project.seed,
        "dataset_expected_lf_sha256": cfg.dataset.expected_lf_sha256,
        "config_sha256": cfg.config_sha256,
    }


def save_json(payload: dict[str, Any], path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    return path


def _hash_output_entries(output_files: list[Path], repo_root: Path = REPO_ROOT) -> list[dict[str, Any]]:
    entries: list[dict[str, Any]] = []
    for p in output_files:
        full = p if p.is_absolute() else (repo_root / p)
        if not full.is_file():
            raise FileNotFoundError(f"Cannot register missing output file in manifest: {full}")
        rel = full.relative_to(repo_root).as_posix()
        entries.append({
            "path": rel,
            "sha256": compute_file_sha256(full),
            "size_bytes": full.stat().st_size,
        })
    return entries


def build_experiment_manifest(
    *,
    config: ProjectConfig,
    dataset_sha256: str,
    output_files: list[Path],
    model_name: str,
    model_parameters: dict[str, Any],
    validation_strategy: str,
    execution_status: str = "COMPLETED",
    run_id: str | None = None,
    repo_root: Path = REPO_ROOT,
) -> dict[str, Any]:
    """Build a standardized, traceable experiment manifest from actual runtime outputs."""
    env = collect_environment_info(config)
    return {
        "run_id": run_id or f"run-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8]}",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "dataset_identifier": f"UCI ML Repository ID {config.dataset.uci_id}",
        "dataset_sha256": dataset_sha256,
        "config_sha256": config.config_sha256,
        "seed": config.project.seed,
        "python_version": env["python_version"],
        "os_platform": env["os_platform"],
        "logical_cpu_cores": env["logical_cpu_cores"],
        "package_versions": env["package_versions"],
        "feature_count": len(FEATURES_28),
        "target_variable": f"{config.dataset.target_col} -> {config.dataset.binary_target_col}",
        "preprocessing_configuration": "Pipeline(ColumnTransformer: numeric median+StandardScaler, binary most_frequent, nominal most_frequent+OneHotEncoder(handle_unknown='ignore'))",
        "model_name": model_name,
        "model_parameters": model_parameters,
        "model_selection_method": "Development-set multi-criteria selection (CV AP, OOF calibration, Train-CV gap, Dev-only fit time, log-odds interpretability)",
        "validation_strategy": validation_strategy,
        "expected_output_count": len(output_files),
        "output_files": _hash_output_entries(output_files, repo_root=repo_root),
        "execution_status": execution_status,
    }


def build_evaluation_manifest(
    *,
    run_id: str,
    config: ProjectConfig,
    dataset_sha256: str,
    output_files: list[Path],
    historical_test_note: str,
    execution_status: str = "COMPLETED",
    repo_root: Path = REPO_ROOT,
) -> dict[str, Any]:
    """Build a hash-verified evaluation manifest linked to the parent experiment run_id."""
    return {
        "run_id": run_id,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "dataset_sha256": dataset_sha256,
        "config_sha256": config.config_sha256,
        "seed": config.project.seed,
        "threshold_default": config.split.threshold_default,
        "historical_test_note": historical_test_note,
        "expected_output_count": len(output_files),
        "output_files": _hash_output_entries(output_files, repo_root=repo_root),
        "execution_status": execution_status,
    }


def _verify_file_entries(entries: Any, expected_count: int | None, repo_root: Path, label: str, issues: list[str]) -> tuple[bool, bool]:
    if not isinstance(entries, list) or len(entries) == 0:
        issues.append(f"{label}: output_files list is empty.")
        return False, False
    if expected_count is not None and len(entries) != expected_count:
        issues.append(f"{label}: expected {expected_count} outputs, found {len(entries)}.")
        return False, False
    all_exist = True
    all_match = True
    for entry in entries:
        rel = entry.get("path", "")
        fp = repo_root / rel
        if not fp.is_file():
            all_exist = False
            issues.append(f"{label}: missing output file {rel}")
        elif compute_file_sha256(fp) != entry.get("sha256"):
            all_match = False
            issues.append(f"{label}: SHA-256 mismatch for {rel}")
    return all_exist, all_exist and all_match


def validate_evidence_status(
    *,
    metrics_dir: Path,
    config: ProjectConfig | None = None,
    required_files: list[Path] | None = None,
    repo_root: Path = REPO_ROOT,
) -> dict[str, Any]:
    """Strictly validate both experiment_manifest.json and evaluation_manifest.json + all output hashes.

    Allowed statuses: VERIFIED, PARTIAL, NOT_VERIFIED, BLOCKED, FAILED.
    """
    cfg = config or DEFAULT_CONFIG
    exp_path = metrics_dir / "experiment_manifest.json"
    eval_path = metrics_dir / "evaluation_manifest.json"
    issues: list[str] = []

    if not exp_path.is_file():
        return {
            "status": "NOT_VERIFIED",
            "verification_scope": "experiment_manifest + evaluation_manifest + report artifacts",
            "issues": ["Missing required experiment_manifest.json; run scripts/run_experiments.py first."],
            "checks_passed": 0,
            "checks_total": 14,
        }

    exp_m = json.loads(exp_path.read_text(encoding="utf-8"))
    eval_m = json.loads(eval_path.read_text(encoding="utf-8")) if eval_path.is_file() else None

    exp_exist, exp_hash_ok = _verify_file_entries(
        exp_m.get("output_files"), exp_m.get("expected_output_count"), repo_root, "experiment_manifest", issues
    )
    if eval_m is not None:
        eval_exist, eval_hash_ok = _verify_file_entries(
            eval_m.get("output_files"), eval_m.get("expected_output_count"), repo_root, "evaluation_manifest", issues
        )
    else:
        eval_exist, eval_hash_ok = False, False
        issues.append("Missing evaluation_manifest.json; run scripts/evaluate.py first.")

    checks = {
        "exp_manifest_present": True,
        "eval_manifest_present": eval_m is not None,
        "run_id_present": bool(exp_m.get("run_id")),
        "run_id_consistent": eval_m is not None and bool(exp_m.get("run_id")) and exp_m.get("run_id") == eval_m.get("run_id"),
        "dataset_sha256_valid": exp_m.get("dataset_sha256") == cfg.dataset.expected_lf_sha256 and (eval_m is None or eval_m.get("dataset_sha256") == cfg.dataset.expected_lf_sha256),
        "config_sha256_valid": exp_m.get("config_sha256") == cfg.config_sha256 and (eval_m is None or eval_m.get("config_sha256") == cfg.config_sha256),
        "seed_present": exp_m.get("seed") == cfg.project.seed,
        "model_parameters_present": isinstance(exp_m.get("model_parameters"), dict) and len(exp_m["model_parameters"]) > 0,
        "validation_strategy_present": bool(exp_m.get("validation_strategy")),
        "package_versions_present": isinstance(exp_m.get("package_versions"), dict) and len(exp_m["package_versions"]) > 0,
        "exp_outputs_present": exp_exist,
        "exp_output_hashes_valid": exp_hash_ok,
        "eval_outputs_present": eval_exist,
        "eval_output_hashes_valid": eval_hash_ok,
    }

    if required_files:
        for req in required_files:
            if not req.is_file():
                checks["exp_outputs_present"] = False
                issues.append(f"Required report artifact missing: {req.name}")

    for k, ok in checks.items():
        if not ok and not any(k in msg for msg in issues):
            issues.append(f"Evidence check failed: {k}")

    passed = sum(1 for v in checks.values() if v)
    total = len(checks)
    if passed == total and not issues:
        status = "VERIFIED"
    elif (
        not checks["dataset_sha256_valid"]
        or not checks["config_sha256_valid"]
        or not checks["exp_output_hashes_valid"]
        or (eval_m is not None and not checks["eval_output_hashes_valid"])
        or (eval_m is not None and not checks["run_id_consistent"])
    ):
        status = "FAILED"
    elif passed >= 8:
        status = "PARTIAL"
    else:
        status = "NOT_VERIFIED"

    return {
        "status": status,
        "run_id": exp_m.get("run_id"),
        "verification_scope": "10 experiment CSVs (experiment_manifest) + 5 evaluation CSVs (evaluation_manifest) + 5 article figures & quality CSVs",
        "checks": checks,
        "checks_passed": passed,
        "checks_total": total,
        "issues": issues,
    }
