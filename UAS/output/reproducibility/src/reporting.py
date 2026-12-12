"""Pelaporan environment runtime untuk reproduksibilitas UAS."""
from __future__ import annotations

import datetime as dt
import importlib.metadata
import json
import os
import platform
import subprocess
import sys
from pathlib import Path
from typing import Any

import joblib
import matplotlib
import numpy as np
import pandas as pd
import scipy
import sklearn

from .config import EXPECTED_LF_SHA256, REPRO_ROOT, SEED


def detect_cpu_name() -> str:
    """Mendeteksi nama prosesor perangkat secara aman."""
    cpu = platform.processor() or "Tidak terdeteksi"
    if platform.system() == "Windows":
        try:
            out = subprocess.check_output(
                ["powershell", "-NoProfile", "-Command", "(Get-CimInstance Win32_Processor | Select-Object -First 1).Name"],
                text=True,
                timeout=5,
            ).strip()
            if out:
                cpu = out
        except (OSError, subprocess.SubprocessError):
            pass
    return cpu


def _pkg_ver(name: str) -> str:
    try:
        return importlib.metadata.version(name)
    except importlib.metadata.PackageNotFoundError:
        return "not installed"


def collect_runtime_environment(save_path: Path | None = None) -> dict[str, Any]:
    """Mengumpulkan dan menulis metadata lingkungan aktual ke JSON."""
    info = {
        "timestamp_iso": dt.datetime.now().isoformat(),
        "os": f"{platform.system()} {platform.release()} ({platform.machine()})",
        "platform_detail": platform.platform(),
        "cpu": detect_cpu_name(),
        "logical_cores": int(os.cpu_count() or 1),
        "python": sys.version.split()[0],
        "packages": {
            "numpy": np.__version__,
            "pandas": pd.__version__,
            "scikit_learn": sklearn.__version__,
            "scipy": scipy.__version__,
            "matplotlib": matplotlib.__version__,
            "joblib": joblib.__version__,
            "pytest": _pkg_ver("pytest"),
            "nbformat": _pkg_ver("nbformat"),
            "nbclient": _pkg_ver("nbclient"),
            "python_docx": _pkg_ver("python-docx"),
        },
        "seed": SEED,
        "dataset_lf_sha256": EXPECTED_LF_SHA256,
    }
    target = save_path or (REPRO_ROOT / "environment.json")
    target.write_text(json.dumps(info, indent=2, ensure_ascii=False), encoding="utf-8")
    return info
