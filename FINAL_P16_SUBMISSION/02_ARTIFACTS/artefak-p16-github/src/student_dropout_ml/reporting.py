"""Environment reporting, SHA-256 hashing, experiment manifest, and strict evidence validation."""
from __future__ import annotations

from datetime import datetime, timezone
import hashlib
import json
import os
import platform
import sys
from pathlib import Path
from typing import Any
import uuid

import joblib
import matplotlib
import numpy as np
import pandas as pd
import scipy
import sklearn

from .config import DEFAULT_CONFIG, ProjectConfig, REPO_ROOT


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
) -> dict[str, Any]:
    """Build a standardized, traceable experiment manifest from actual runtime outputs."""
    env = collect_environment_info(config)
    file_entries = []
    for p in output_files:
        rel = p.relative_to(REPO_ROOT).as_posix() if p.is_absolute() else p.as_posix()
        full = p if p.is_absolute() else (REPO_ROOT / p)
        if not full.is_file():
            raise FileNotFoundError(f"Cannot register missing output file in manifest: {full}")
        file_entries.append({
            "path": rel,
            "sha256": compute_file_sha256(full),
            "size_bytes": full.stat().st_size,
        })

    return {
        "run_id": run_id or f"run-{datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')}-{uuid.uuid4().hex[:8]}",
        "created_at": datetime.now(timezone.utc).isoformat(),
        "seed": config.project.seed,
        "dataset_sha256": dataset_sha256,
        "config_sha256": config.config_sha256,
        "python_version": env["python_version"],
        "package_versions": env["package_versions"],
        "model_name": model_name,
        "model_parameters": model_parameters,
        "validation_strategy": validation_strategy,
        "output_files": file_entries,
        "execution_status": execution_status,
    }


def validate_evidence_status(
    *,
    metrics_dir: Path,
    config: ProjectConfig | None = None,
    required_files: list[Path] | None = None,
) -> dict[str, Any]:
    """Strictly validate experiment manifest and output hashes before assigning VERIFIED.

    Never returns VERIFIED if manifest/metadata is missing or any file hash mismatches.
    """
    cfg = config or DEFAULT_CONFIG
    manifest_path = metrics_dir / "experiment_manifest.json"
    eval_manifest_path = metrics_dir / "evaluation_meta.json"
    issues: list[str] = []

    if not manifest_path.is_file():
        return {
            "status": "NOT VERIFIED",
            "issues": ["Missing required experiment_manifest.json; run scripts/run_experiments.py first."],
            "checks_passed": 0,
            "checks_total": 10,
        }

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    checks = {
        "manifest_present": True,
        "run_id_present": bool(manifest.get("run_id")),
        "dataset_sha256_valid": manifest.get("dataset_sha256") == cfg.dataset.expected_lf_sha256,
        "config_sha256_valid": manifest.get("config_sha256") == cfg.config_sha256,
        "seed_present": manifest.get("seed") == cfg.project.seed,
        "model_parameters_present": isinstance(manifest.get("model_parameters"), dict) and len(manifest["model_parameters"]) > 0,
        "validation_strategy_present": bool(manifest.get("validation_strategy")),
        "package_versions_present": isinstance(manifest.get("package_versions"), dict) and len(manifest["package_versions"]) > 0,
        "output_files_present": False,
        "output_file_hashes_valid": False,
    }

    entries = manifest.get("output_files", [])
    if isinstance(entries, list) and len(entries) > 0:
        all_exist = True
        all_match = True
        for entry in entries:
            fp = REPO_ROOT / entry["path"]
            if not fp.is_file():
                all_exist = False
                issues.append(f"Manifest output file missing: {entry['path']}")
            elif compute_file_sha256(fp) != entry.get("sha256"):
                all_match = False
                issues.append(f"SHA-256 mismatch for manifest output file: {entry['path']}")
        checks["output_files_present"] = all_exist
        checks["output_file_hashes_valid"] = all_exist and all_match
    else:
        issues.append("Manifest has empty output_files list.")

    if required_files:
        for req in required_files:
            if not req.is_file():
                checks["output_files_present"] = False
                issues.append(f"Required report file missing: {req.name}")

    if not eval_manifest_path.is_file():
        issues.append("Missing evaluation_meta.json; run scripts/evaluate.py first.")

    for k, ok in checks.items():
        if not ok and not any(k in msg for msg in issues):
            issues.append(f"Evidence check failed: {k}")

    passed = sum(1 for v in checks.values() if v)
    total = len(checks)
    if passed == total and eval_manifest_path.is_file() and not issues:
        status = "VERIFIED"
    elif not checks["output_files_present"] or not checks["output_file_hashes_valid"]:
        status = "FAILED"
    elif passed >= 5:
        status = "PARTIAL"
    else:
        status = "NOT VERIFIED"

    return {
        "status": status,
        "run_id": manifest.get("run_id"),
        "checks": checks,
        "checks_passed": passed,
        "checks_total": total,
        "issues": issues,
    }
