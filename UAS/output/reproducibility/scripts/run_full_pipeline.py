"""Orchestrator end-to-end berurutan & fail-fast untuk paket penelitian UAS (Phases A - N).

Mode eksekusi:
  --mode verify-and-rebuild (bawaan):
      Memverifikasi lingkungan, data, dan artefak eksperimen berat yang sudah ada (dicatat jujur sebagai
      REUSE_OF_VERIFIED_ARTIFACTS, bukan full rerun), lalu menjalankan ulang seluruh pembangun tabel/gambar,
      generator notebook + eksekusi fresh kernel, generator manuskrip MD + DOCX, ekspor PDF Word COM (bila tersedia),
      validator Claim-Evidence, validator korektif akhir, dan pembersihan cache.
  --mode full-rerun:
      Menjalankan ulang SELURUH eksperimen ML dari dataset mentah (run_cv.py, run_benchmark.py,
      run_harmonized_nested_cv.py, audit_mlp_warnings.py) sebelum menjalankan seluruh tahap pembangunan dokumen & validasi.
  --build-zip:
      Mengemas arsip bersih bebas cache setelah seluruh tahap wajib lulus.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import platform
import shutil
import subprocess
import sys
import time
import zipfile
from pathlib import Path


REPRO_ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = REPRO_ROOT.parent
UAS_DIR = OUT_DIR.parent
LOG_JSON_PATH = OUT_DIR / "experiments" / "final" / "pipeline_execution_log.json"


def clean_caches(root: Path) -> list[str]:
    removed: list[str] = []
    for p in sorted(root.rglob("*")):
        if not p.exists():
            continue
        if p.is_dir() and p.name in {"__pycache__", ".pytest_cache", ".ipynb_checkpoints"}:
            shutil.rmtree(p, ignore_errors=True)
            removed.append(str(p.relative_to(root)))
        elif p.is_file() and (p.suffix.lower() in {".pyc", ".pyo", ".pyd"} or p.name in {".DS_Store", "Thumbs.db"}):
            p.unlink(missing_ok=True)
            removed.append(str(p.relative_to(root)))
    return removed


def run_step(
    phase_id: str,
    title: str,
    cmd: list[str],
    cwd: Path,
    expected_outputs: list[Path],
    records: list[dict],
    allow_skip_condition: str | None = None,
) -> None:
    t0 = time.perf_counter()
    started = dt.datetime.now(dt.timezone.utc).isoformat()
    cmd_str = " ".join("python" if c == sys.executable else c for c in cmd)
    cwd_rel = cwd.relative_to(UAS_DIR).as_posix() or "."
    print(f"\n=== [{phase_id}] {title} ===", flush=True)
    print(f"CWD : UAS/{cwd_rel}" if cwd_rel != "." else "CWD : UAS", flush=True)
    print(f"CMD : {cmd_str}", flush=True)

    if allow_skip_condition is not None:
        print(f"SKIP: {allow_skip_condition}", flush=True)
        records.append({
            "phase": phase_id,
            "title": title,
            "execution_mode": "SKIPPED",
            "reason": allow_skip_condition,
            "command": cmd_str,
            "exit_code": None,
            "started_utc": started,
            "finished_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
            "duration_sec": round(time.perf_counter() - t0, 4),
            "outputs_verified": [],
        })
        return

    proc = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True)
    dur = round(time.perf_counter() - t0, 4)
    finished = dt.datetime.now(dt.timezone.utc).isoformat()
    if proc.stdout:
        print(proc.stdout.strip(), flush=True)
    if proc.returncode != 0:
        if proc.stderr:
            print(proc.stderr.strip(), file=sys.stderr, flush=True)
        raise RuntimeError(f"FAIL-FAST on {phase_id} ({title}): exit_code={proc.returncode}")

    verified_outs = []
    for out_p in expected_outputs:
        if not out_p.is_file() or out_p.stat().st_size == 0:
            raise RuntimeError(f"FAIL-FAST on {phase_id}: expected output missing/empty -> {out_p}")
        verified_outs.append(str(out_p.relative_to(UAS_DIR)))

    print(f"EXIT: 0 ({dur:.2f}s) | Outputs verified: {len(verified_outs)}", flush=True)
    records.append({
        "phase": phase_id,
        "title": title,
        "execution_mode": "EXECUTED",
        "command": cmd_str,
        "exit_code": proc.returncode,
        "started_utc": started,
        "finished_utc": finished,
        "duration_sec": dur,
        "outputs_verified": verified_outs,
    })


def record_reused_phase(phase_id: str, title: str, expected_outputs: list[Path], records: list[dict]) -> None:
    now = dt.datetime.now(dt.timezone.utc).isoformat()
    verified_outs = []
    for out_p in expected_outputs:
        if not out_p.is_file() or out_p.stat().st_size == 0:
            raise RuntimeError(f"FAIL-FAST on {phase_id}: verified artifact missing for reuse -> {out_p}")
        verified_outs.append(str(out_p.relative_to(UAS_DIR)))
    print(f"\n=== [{phase_id}] {title} -> REUSE_OF_VERIFIED_ARTIFACTS ({len(verified_outs)} files) ===", flush=True)
    records.append({
        "phase": phase_id,
        "title": title,
        "execution_mode": "REUSE_OF_VERIFIED_ARTIFACTS",
        "command": None,
        "exit_code": 0,
        "started_utc": now,
        "finished_utc": now,
        "duration_sec": 0.0,
        "outputs_verified": verified_outs,
    })


def build_clean_zip(zip_path: Path) -> dict:
    clean_caches(UAS_DIR)
    excluded_dirs = {"__pycache__", ".pytest_cache", ".ipynb_checkpoints"}
    excluded_exts = {".pyc", ".pyo", ".pyd"}
    excluded_names = {".DS_Store", "Thumbs.db", zip_path.name}

    files_added = 0
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for f in sorted(UAS_DIR.rglob("*")):
            if not f.is_file():
                continue
            if any(part in excluded_dirs for part in f.parts):
                continue
            if f.suffix.lower() in excluded_exts or f.name in excluded_names:
                continue
            arcname = Path("UAS") / f.relative_to(UAS_DIR)
            zf.write(f, arcname.as_posix())
            files_added += 1

    # Inspect ZIP entries
    with zipfile.ZipFile(zip_path, "r") as zf:
        names = zf.namelist()
        bad_cache = [n for n in names if any(tok in n for tok in ("__pycache__", ".pytest_cache", ".pyc", ".ipynb_checkpoints"))]
        assert not bad_cache, f"Cache leaked into ZIP: {bad_cache}"
        for req in (
            "UAS/05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb",
            "UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.docx",
            "UAS/output/manuscript/Artikel_Ilmiah_UAS_Final.pdf",
            "UAS/output/model_card.md",
            "UAS/output/04_CLAIM_EVIDENCE_MATRIX.csv",
        ):
            assert req in names, f"Required file missing from ZIP: {req}"

    sha = hashlib.sha256(zip_path.read_bytes()).hexdigest()
    return {
        "zip_file": zip_path.name,
        "file_count": files_added,
        "size_bytes": zip_path.stat().st_size,
        "sha256": sha,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Orchestrator pipeline end-to-end proyek UAS.")
    parser.add_argument(
        "--mode",
        choices=["verify-and-rebuild", "full-rerun"],
        default="verify-and-rebuild",
        help="verify-and-rebuild memakai artefak CV berat terverifikasi (dicatat eksplisit); full-rerun menghitung ulang seluruh CV dari nol.",
    )
    parser.add_argument("--build-zip", type=str, default="", help="Path opsional output ZIP bersih (misal ../UAS_Final_Clean.zip).")
    args = parser.parse_args()

    py = sys.executable
    records: list[dict] = []
    t_all = time.perf_counter()

    # PHASE A: Environment, data checksum, & unit tests
    run_step(
        "PHASE_A1",
        "Dataset checksum verification",
        [py, "scripts/download_data.py"],
        REPRO_ROOT,
        [REPRO_ROOT / "data" / "raw" / "dataset-asli.csv"],
        records,
    )
    run_step(
        "PHASE_A2",
        "Unit tests (pytest)",
        [py, "-m", "pytest", "tests", "-v"],
        REPRO_ROOT,
        [],
        records,
    )
    run_step(
        "PHASE_A3",
        "Environment preflight & technical verification",
        [py, "scripts/verify_reproduction.py"],
        REPRO_ROOT,
        [],
        records,
    )

    # PHASES B - E: Heavy ML experiments (executed in full-rerun; explicitly marked reused in verify-and-rebuild)
    cv_outs = [
        OUT_DIR / "experiments" / "final" / "cv_10_models_summary.csv",
        OUT_DIR / "experiments" / "final" / "cv_10_models_per_fold.csv",
        OUT_DIR / "experiments" / "final" / "oof_calibration_summary.csv",
        OUT_DIR / "experiments" / "final" / "logreg_coefficients_dev.csv",
    ]
    bench_outs = [OUT_DIR / "experiments" / "final" / "timing_benchmark_dev_only.csv"]
    harm_outs = [
        OUT_DIR / "experiments" / "harmonized_nested_cv" / "harmonized_cv_summary.csv",
        OUT_DIR / "experiments" / "harmonized_nested_cv" / "harmonized_cv_per_fold.csv",
    ]
    mlp_outs = [
        OUT_DIR / "experiments" / "harmonized_nested_cv" / "mlp_convergence_audit.csv",
        OUT_DIR / "experiments" / "harmonized_nested_cv" / "mlp_convergence_audit.json",
    ]

    if args.mode == "full-rerun":
        run_step("PHASE_B", "Main 5-Fold CV & OOF Calibration", [py, "scripts/run_cv.py"], REPRO_ROOT, cv_outs, records)
        run_step("PHASE_C", "Development-Only Timing Benchmark", [py, "scripts/run_benchmark.py"], REPRO_ROOT, bench_outs, records)
        run_step("PHASE_D", "Harmonized 5x3 Nested-CV", [py, "scripts/run_harmonized_nested_cv.py"], REPRO_ROOT, harm_outs, records)
        run_step("PHASE_E", "MLP Termination & Warning Audit", [py, "scripts/audit_mlp_warnings.py"], REPRO_ROOT, mlp_outs, records)
    else:
        record_reused_phase("PHASE_B", "Main 5-Fold CV & OOF Calibration", cv_outs, records)
        record_reused_phase("PHASE_C", "Development-Only Timing Benchmark", bench_outs, records)
        record_reused_phase("PHASE_D", "Harmonized 5x3 Nested-CV", harm_outs, records)
        record_reused_phase("PHASE_E", "MLP Termination & Warning Audit", mlp_outs, records)

    # PHASE F: Rebuild publication tables & figures
    run_step(
        "PHASE_F",
        "Build publication figures (fig01..fig05) & tables (tabel01..tabel09)",
        [py, "output/scripts/build_uas_figures_and_tables.py"],
        UAS_DIR,
        [OUT_DIR / "tables" / "tabel01_perbandingan_5fold_cv_10_model.csv", OUT_DIR / "figures" / "fig02_perbandingan_cv_10_model.png"],
        records,
    )

    # PHASE G & H: Build notebook from generator & execute fresh kernel
    run_step(
        "PHASE_G_H",
        "Build official UAS notebook from generator & execute fresh kernel",
        [py, "output/scripts/build_uas_notebook.py"],
        UAS_DIR,
        [UAS_DIR / "05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb"],
        records,
    )

    # PHASE I & J: Build manuscript Markdown & DOCX from Template.docx
    run_step(
        "PHASE_I_J",
        "Build manuscript Markdown & KONSTELASI DOCX from Template.docx",
        [py, "output/scripts/build_uas_manuscript.py"],
        UAS_DIR,
        [OUT_DIR / "manuscript" / "Artikel_Ilmiah_UAS_Final.md", OUT_DIR / "manuscript" / "Artikel_Ilmiah_UAS_Final.docx"],
        records,
    )

    # PHASE K: Export PDF via Word COM (Windows)
    skip_pdf = None if platform.system() == "Windows" else "Non-Windows OS: Microsoft Word COM PDF export unavailable"
    run_step(
        "PHASE_K",
        "Export PDF via Microsoft Word COM",
        ["powershell", "-ExecutionPolicy", "Bypass", "-File", "output/scripts/export_pdf_word.ps1"],
        UAS_DIR,
        [OUT_DIR / "manuscript" / "Artikel_Ilmiah_UAS_Final.pdf"],
        records,
        allow_skip_condition=skip_pdf,
    )

    # PHASE L: Claim-Evidence validation
    run_step(
        "PHASE_L",
        "Substantive Claim-Evidence validation",
        [py, "scripts/validate_claim_evidence.py"],
        REPRO_ROOT,
        [OUT_DIR / "audits" / "CLAIM_EVIDENCE_VALIDATION.md"],
        records,
    )

    # PHASE M: Final corrective validation (includes live fresh-kernel notebook check)
    run_step(
        "PHASE_M",
        "Final corrective & cross-artifact validation",
        [py, "scripts/final_corrective_validation.py"],
        REPRO_ROOT,
        [OUT_DIR / "audits" / "FINAL_CORRECTIVE_VALIDATION.md"],
        records,
    )

    # PHASE N: Clean caches & optional clean ZIP
    removed_caches = clean_caches(UAS_DIR)
    zip_info = None
    if args.build_zip:
        zp = Path(args.build_zip).resolve()
        zip_info = build_clean_zip(zp)
        clean_caches(UAS_DIR)

    summary_payload = {
        "pipeline_mode": args.mode,
        "full_ml_rerun_executed": args.mode == "full-rerun",
        "os": f"{platform.system()} {platform.release()}",
        "python": platform.python_version(),
        "total_duration_sec": round(time.perf_counter() - t_all, 4),
        "removed_cache_entries": removed_caches,
        "clean_zip": zip_info,
        "phases": records,
    }
    LOG_JSON_PATH.write_text(json.dumps(summary_payload, indent=2), encoding="utf-8")
    clean_caches(UAS_DIR)
    print(f"\nPIPELINE COMPLETED SUCCESSFULLY in {summary_payload['total_duration_sec']:.2f}s (mode={args.mode}). Log: {LOG_JSON_PATH.relative_to(UAS_DIR)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
