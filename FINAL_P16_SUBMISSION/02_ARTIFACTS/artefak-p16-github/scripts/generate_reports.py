"""Generate dataset summary, data quality CSVs, 5 article figures, and strictly validated reproducibility summary."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from student_dropout_ml.config import CONFIG_PATH, METRICS_DIR, RAW_DATA_PATH, TABLES_DIR, load_config
from student_dropout_ml.data import audit_dataset_quality, load_raw_dataset
from student_dropout_ml.reporting import collect_environment_info, save_json, validate_evidence_status
from student_dropout_ml.visualization import generate_all_article_figures


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate quality tables, 5 article figures, and strict reproducibility report.")
    parser.add_argument("--config", type=Path, default=CONFIG_PATH, help="Path to YAML configuration file.")
    args = parser.parse_args()

    cfg = load_config(args.config)
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_raw_dataset(RAW_DATA_PATH, verify_hash=True)
    q = audit_dataset_quality(df)

    p_ds = TABLES_DIR / "dataset_summary.csv"
    pd.DataFrame([
        {"metric": "n_rows", "value": q["n_rows"]},
        {"metric": "n_cols_raw", "value": q["n_cols_raw"]},
        {"metric": "missing_total", "value": q["missing_total"]},
        {"metric": "exact_duplicate_rows", "value": q["exact_duplicate_rows"]},
        {"metric": "feature_28_duplicate_rows", "value": q["feature_28_duplicate_rows"]},
        {"metric": "binary_dropout_count", "value": q["binary_dropout_count"]},
        {"metric": "binary_dropout_rate", "value": round(q["binary_dropout_rate"], 6)},
        {"metric": "unique_macro_combinations", "value": q["unique_macro_combinations"]},
    ]).to_csv(p_ds, index=False)

    vc = df[cfg.dataset.target_col].value_counts()
    pct = df[cfg.dataset.target_col].value_counts(normalize=True) * 100.0
    p_td = TABLES_DIR / "target_distribution.csv"
    pd.DataFrame({
        "target_class": vc.index,
        "count": vc.values,
        "percentage": pct.values.round(4),
    }).to_csv(p_td, index=False)

    raw_cols = [c for c in df.columns if c != cfg.dataset.binary_target_col]
    q_rows = []
    for c in raw_cols:
        q_rows.append({
            "column": c,
            "dtype": str(df[c].dtype),
            "missing_count": int(df[c].isna().sum()),
            "unique_count": int(df[c].nunique(dropna=False)),
            "iqr_outlier_count": int(q["iqr_outlier_counts"].get(c, 0)),
        })
    p_dq = TABLES_DIR / "data_quality_report.csv"
    pd.DataFrame(q_rows).to_csv(p_dq, index=False)

    figs = generate_all_article_figures()

    # Strict evidence validation — NEVER defaults to VERIFIED on missing metadata
    ev = validate_evidence_status(
        metrics_dir=METRICS_DIR,
        config=cfg,
        required_files=[p_ds, p_td, p_dq, *figs],
    )

    exp_meta = json.loads((METRICS_DIR / "experiments_meta.json").read_text(encoding="utf-8")) if (METRICS_DIR / "experiments_meta.json").is_file() else None
    eval_meta = json.loads((METRICS_DIR / "evaluation_meta.json").read_text(encoding="utf-8")) if (METRICS_DIR / "evaluation_meta.json").is_file() else None

    save_json({
        "status": ev["status"],
        "evidence_validation": ev,
        "environment": collect_environment_info(cfg),
        "tables_generated": sorted(p.name for p in TABLES_DIR.glob("*.csv")),
        "figures_generated": [p.name for p in figs],
        "experiments_meta": exp_meta,
        "evaluation_meta": eval_meta,
    }, METRICS_DIR / "reproducibility_summary.json")

    print(f"GENERATE_REPORTS_COMPLETE | status={ev['status']} | figures={len(figs)} | tables={len(list(TABLES_DIR.glob('*.csv')))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
