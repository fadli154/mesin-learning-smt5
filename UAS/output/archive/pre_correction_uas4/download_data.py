"""Mengunduh secara aman (temporary staging + ZIP check + SHA-256 + atomic replace) dataset UCI #697."""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile
from pathlib import Path

REPRO_ROOT = Path(__file__).resolve().parents[1]
if str(REPRO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPRO_ROOT))

from src.config import EXPECTED_LF_SHA256, RAW_DATA_PATH, UCI_ZIP_URL
from src.data_loader import compute_lf_sha256


def ensure_raw_dataset(
    force: bool = False,
    target_path: Path | None = None,
    url: str = UCI_ZIP_URL,
    expected_sha256: str = EXPECTED_LF_SHA256,
) -> Path:
    dest_path = (target_path or RAW_DATA_PATH).resolve()
    dest_path.parent.mkdir(parents=True, exist_ok=True)

    if dest_path.is_file() and not force:
        actual_hash = compute_lf_sha256(dest_path)
        if actual_hash == expected_sha256:
            print(f"Dataset valid ditemukan di {dest_path.relative_to(REPRO_ROOT)} (LF SHA-256 cocok).")
            return dest_path
        raise ValueError(f"Checksum lokal tidak cocok ({actual_hash}). Jalankan dengan --force.")

    print(f"Mengunduh arsip resmi UCI #697 dari: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with tempfile.TemporaryDirectory() as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        tmp_zip = tmp_dir / "uci_697.zip"
        tmp_csv = tmp_dir / "uci_697.csv"
        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                status = getattr(resp, "status", None)
                if status is not None and status != 200:
                    raise RuntimeError(f"HTTP status tidak valid: {status}")
                zip_bytes = resp.read()
        except (OSError, urllib.error.URLError) as exc:
            raise RuntimeError(f"Gagal mengunduh arsip resmi UCI #697: {exc}") from exc

        if not zip_bytes:
            raise ValueError("Berkas ZIP kosong.")
        tmp_zip.write_bytes(zip_bytes)

        with zipfile.ZipFile(tmp_zip, "r") as zf:
            if zf.testzip() is not None:
                raise ValueError("Integritas ZIP gagal.")
            csv_members = [m for m in zf.namelist() if m.lower().endswith(".csv")]
            if not csv_members:
                raise FileNotFoundError("Arsip ZIP tidak mengandung CSV.")
            csv_bytes = zf.read(csv_members[0])

        tmp_csv.write_bytes(csv_bytes)
        if compute_lf_sha256(tmp_csv) != expected_sha256:
            raise ValueError("Hash SHA-256 unduhan tidak cocok; berkas lokal tidak ditimpa.")

        fd, staged_name = tempfile.mkstemp(prefix=".staging_", suffix=".csv.tmp", dir=dest_path.parent)
        os.close(fd)
        staged_path = Path(staged_name)
        try:
            staged_path.write_bytes(tmp_csv.read_bytes())
            os.replace(staged_path, dest_path)
        finally:
            if staged_path.exists():
                staged_path.unlink()

    print(f"Dataset terverifikasi dan tersimpan ke {dest_path.relative_to(REPRO_ROOT)}.")
    return dest_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Unduh & verifikasi checksum dataset UCI #697.")
    parser.add_argument("--force", action="store_true", help="Unduh ulang meski berkas sudah ada.")
    args = parser.parse_args()
    ensure_raw_dataset(force=args.force)


if __name__ == "__main__":
    main()
