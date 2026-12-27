"""Download and SHA-256 verify UCI Machine Learning Repository ID #697 dataset."""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from student_dropout_ml.config import EXPECTED_LF_SHA256, RAW_DATA_PATH
from student_dropout_ml.data import compute_lf_sha256, download_dataset


def main() -> int:
    # Check workspace parent mirror if available offline, else download from official UCI URL
    mirror = REPO_ROOT.parent / "dataset-asli.csv"
    out = download_dataset(dest=RAW_DATA_PATH, local_mirror=mirror if mirror.is_file() else None)
    sha = compute_lf_sha256(out)
    print(f"Dataset ready : {out.relative_to(REPO_ROOT)}")
    print(f"SHA-256 (LF)  : {sha} (expected={EXPECTED_LF_SHA256[:16]}..., MATCH={sha == EXPECTED_LF_SHA256})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
