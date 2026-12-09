"""Unit test validitas verify_project.py (netral-baseline, file hilang, NaN, inkonsisten, kompatibilitas model) & keamanan download_data.py."""
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import unittest
import zipfile

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from scripts.download_data import ensure_raw_dataset
from scripts.verify_project import verify_all


def _copy_project_for_verifier_test(dst_root: Path) -> Path:
    dst_root.mkdir(parents=True, exist_ok=True)
    excl_dirs = {".venv", "__pycache__", ".ipynb_checkpoints", ".pytest_cache"}
    for item in PROJECT_ROOT.iterdir():
        if item.name in excl_dirs:
            continue
        dest = dst_root / item.name
        if item.is_dir():
            shutil.copytree(item, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".ipynb_checkpoints"))
        elif item.is_file():
            shutil.copy2(item, dest)
    return dst_root


class TestVerifierAndDownloader(unittest.TestCase):
    def test_verifier_passes_even_when_model_scores_lower_than_dummy(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_str:
            proj = _copy_project_for_verifier_test(Path(tmp_str) / "proj")
            sum_path = proj / "outputs" / "logs" / "run_summary.json"
            summary = json.loads(sum_path.read_text(encoding="utf-8"))
            low_ap = 0.2500
            summary["test_metrics_final"]["ap"] = low_ap
            sum_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")

            csv_test_path = proj / "outputs" / "tables" / "06_final_test_evaluation_p14.csv"
            df_t = pd.read_csv(csv_test_path)
            df_t.loc[df_t["model"] == summary["selected_model"], "ap"] = low_ap
            df_t.to_csv(csv_test_path, index=False)

            verify_all(
                project_root=proj,
                strict_reports=True,
                run_unit_tests=False,
                check_notebooks=False,
                check_repro_logs=False,
            )

    def test_verifier_fails_when_required_file_missing(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_str:
            proj = _copy_project_for_verifier_test(Path(tmp_str) / "proj")
            (proj / "reports" / "model_card.md").unlink()
            with self.assertRaises(FileNotFoundError):
                verify_all(
                    project_root=proj,
                    strict_reports=True,
                    run_unit_tests=False,
                    check_notebooks=False,
                    check_repro_logs=False,
                )

    def test_verifier_fails_when_metric_is_nan_or_inf(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_str:
            proj = _copy_project_for_verifier_test(Path(tmp_str) / "proj")
            csv_cv_path = proj / "outputs" / "tables" / "04_cv_model_comparison_summary.csv"
            df_cv = pd.read_csv(csv_cv_path)
            df_cv.loc[0, "mean_cv_ap"] = float("nan")
            df_cv.to_csv(csv_cv_path, index=False)
            with self.assertRaises(ValueError):
                verify_all(
                    project_root=proj,
                    strict_reports=True,
                    run_unit_tests=False,
                    check_notebooks=False,
                    check_repro_logs=False,
                )

    def test_verifier_fails_on_summary_and_csv_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_str:
            proj = _copy_project_for_verifier_test(Path(tmp_str) / "proj")
            sum_path = proj / "outputs" / "logs" / "run_summary.json"
            summary = json.loads(sum_path.read_text(encoding="utf-8"))
            summary["test_metrics_final"]["ap"] = 0.5000
            sum_path.write_text(json.dumps(summary, indent=2), encoding="utf-8")
            with self.assertRaises(ValueError):
                verify_all(
                    project_root=proj,
                    strict_reports=True,
                    run_unit_tests=False,
                    check_notebooks=False,
                    check_repro_logs=False,
                )

    def test_verifier_detects_model_version_mismatch(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_str:
            proj = _copy_project_for_verifier_test(Path(tmp_str) / "proj")
            meta_path = proj / "outputs" / "models" / "final_logreg_pipeline_meta.json"
            meta = json.loads(meta_path.read_text(encoding="utf-8"))
            meta["scikit_learn_version"] = "1.8.0"
            meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
            with self.assertRaises(RuntimeError) as ctx:
                verify_all(
                    project_root=proj,
                    strict_reports=True,
                    run_unit_tests=False,
                    check_notebooks=False,
                    check_repro_logs=False,
                )
            self.assertIn("NEEDS ATTENTION", str(ctx.exception))
            self.assertIn("1.8.0", str(ctx.exception))

    def test_downloader_preserves_existing_file_when_checksum_wrong(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_str:
            tmp_dir = Path(tmp_str)
            existing_csv = tmp_dir / "dataset-asli.csv"
            original_bytes = b"valid_header;Target\n1;Graduate\n"
            existing_csv.write_bytes(original_bytes)
            expected_sha = hashlib.sha256(original_bytes.replace(b"\r\n", b"\n")).hexdigest()

            bad_zip = tmp_dir / "bad_payload.zip"
            with zipfile.ZipFile(bad_zip, "w") as zf:
                zf.writestr("data.csv", b"corrupted;Target\n9;Dropout\n")

            with self.assertRaises(ValueError):
                ensure_raw_dataset(
                    force=True,
                    target_path=existing_csv,
                    url=bad_zip.resolve().as_uri(),
                    expected_sha256=expected_sha,
                )
            self.assertEqual(existing_csv.read_bytes(), original_bytes)
            self.assertEqual(list(tmp_dir.glob(".staging_dataset_*")), [])


if __name__ == "__main__":
    unittest.main()
