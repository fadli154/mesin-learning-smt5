"""Mengunduh secara aman (staging temporer + verifikasi checksum) dataset resmi UCI #697 ke data/raw/dataset-asli.csv."""
from __future__ import annotations

import argparse
import os
from pathlib import Path
import sys
import tempfile
import urllib.error
import urllib.request
import zipfile

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from src.config import EXPECTED_LF_SHA256, RAW_DATA_PATH, UCI_ZIP_URL
from src.data_loader import compute_lf_sha256


def ensure_raw_dataset(
    force: bool = False,
    target_path: Path | None = None,
    url: str = UCI_ZIP_URL,
    expected_sha256: str = EXPECTED_LF_SHA256,
) -> Path:
    """Memastikan dataset tersedia dengan unduhan temporer, verifikasi ZIP/SHA-256, dan atomic replace."""
    dest_path = (target_path or RAW_DATA_PATH).resolve()
    dest_path.parent.mkdir(parents=True, exist_ok=True)

    if dest_path.is_file() and not force:
        actual_hash = compute_lf_sha256(dest_path)
        if actual_hash == expected_sha256:
            print(f"Dataset valid ditemukan di {dest_path} (LF SHA-256 cocok).")
            return dest_path
        raise ValueError(
            f"Checksum dataset lokal tidak cocok ({actual_hash}). Jalankan dengan '--force' untuk mengunduh ulang."
        )

    print(f"Mengunduh arsip resmi UCI #697 dari: {url}")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})

    with tempfile.TemporaryDirectory() as tmp_dir_str:
        tmp_dir = Path(tmp_dir_str)
        tmp_zip = tmp_dir / "uci_697_download.zip"
        tmp_csv = tmp_dir / "uci_697_extracted.csv"

        try:
            with urllib.request.urlopen(req, timeout=30) as resp:
                status = getattr(resp, "status", None)
                if status is not None and status != 200:
                    raise RuntimeError(f"HTTP status tidak valid saat mengunduh dataset: {status}")
                zip_bytes = resp.read()
        except (OSError, urllib.error.URLError) as exc:
            raise RuntimeError(f"Gagal mengunduh arsip resmi UCI #697: {exc}") from exc

        if not zip_bytes:
            raise ValueError("Berkas ZIP yang diunduh kosong (0 byte).")

        tmp_zip.write_bytes(zip_bytes)
        if tmp_zip.stat().st_size == 0:
            raise ValueError("Ukuran arsip ZIP temporer bernilai 0 byte.")

        try:
            with zipfile.ZipFile(tmp_zip, "r") as zf:
                bad_member = zf.testzip()
                if bad_member is not None:
                    raise ValueError(f"Integritas ZIP gagal pada entri: {bad_member}")
                csv_members = [m for m in zf.namelist() if m.lower().endswith(".csv")]
                if not csv_members:
                    raise FileNotFoundError("Arsip ZIP UCI tidak mengandung berkas CSV.")
                csv_bytes = zf.read(csv_members[0])
        except zipfile.BadZipFile as exc:
            raise RuntimeError(f"Arsip ZIP yang diunduh rusak: {exc}") from exc

        if not csv_bytes:
            raise ValueError("Berkas CSV di dalam ZIP kosong (0 byte).")

        tmp_csv.write_bytes(csv_bytes)
        downloaded_hash = compute_lf_sha256(tmp_csv)
        if downloaded_hash != expected_sha256:
            raise ValueError(
                f"Hash SHA-256 dataset unduhan ({downloaded_hash}) berbeda dari acuan ({expected_sha256}). "
                "Berkas lokal lama tidak ditimpa."
            )

        # Staging pada direktori tujuan yang sama agar os.replace bersifat atomic
        fd, staged_name = tempfile.mkstemp(prefix=".staging_dataset_", suffix=".csv.tmp", dir=dest_path.parent)
        os.close(fd)
        staged_path = Path(staged_name)
        try:
            staged_path.write_bytes(tmp_csv.read_bytes())
            if compute_lf_sha256(staged_path) != expected_sha256:
                raise ValueError("Verifikasi ulang checksum pada berkas staging gagal.")
            os.replace(staged_path, dest_path)
        finally:
            if staged_path.exists():
                staged_path.unlink()

    print(f"Dataset berhasil diunduh, diverifikasi, dan diganti atomik ke {dest_path} ({len(csv_bytes):,} byte).")
    return dest_path


def main() -> None:
    parser = argparse.ArgumentParser(description="Unduh dan verifikasi dataset UCI #697 secara aman.")
    parser.add_argument("--force", action="store_true", help="Unduh ulang meski berkas lokal sudah ada.")
    args = parser.parse_args()
    ensure_raw_dataset(force=args.force)


if __name__ == "__main__":
    main()
