"""Generate dataset summary, data quality CSVs, all 5 publication figures, and reproducibility summary."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "src"))

from student_dropout_ml.config import METRICS_DIR, TABLES_DIR, TARGET_COL
from student_dropout_ml.data import audit_dataset_quality, load_raw_dataset
from student_dropout_ml.reporting import collect_environment_info, save_json
from student_dropout_ml.visualization import generate_all_figures


def main() -> int:
    TABLES_DIR.mkdir(parents=True, exist_ok=True)
    METRICS_DIR.mkdir(parents=True, exist_ok=True)

    df = load_raw_dataset(verify_hash=True)
    q = audit_dataset_quality(df)

    # 1. Dataset summary CSV
    pd.DataFrame([
        {"metric": "n_rows", "value": q["n_rows"]},
        {"metric": "n_cols_raw", "value": q["n_cols_raw"]},
        {"metric": "missing_total", "value": q["missing_total"]},
        {"metric": "exact_duplicate_rows", "value": q["exact_duplicate_rows"]},
        {"metric": "feature_28_duplicate_rows", "value": q["feature_28_duplicate_rows"]},
        {"metric": "binary_dropout_count", "value": q["binary_dropout_count"]},
        {"metric": "binary_dropout_rate", "value": round(q["binary_dropout_rate"], 6)},
        {"metric": "unique_macro_combinations", "value": q["unique_macro_combinations"]},
    ]).to_csv(TABLES_DIR / "dataset_summary.csv", index=False)

    # 2. Target distribution CSV
    vc = df[TARGET_COL].value_counts()
    pct = df[TARGET_COL].value_counts(normalize=True) * 100.0
    pd.DataFrame({
        "target_class": vc.index,
        "count": vc.values,
        "percentage": pct.values.round(4),
    }).to_csv(TABLES_DIR / "target_distribution.csv", index=False)

    # 3. Data quality report CSV (per-column dtype, missing, unique, IQR outliers)
    raw_cols = [c for c in df.columns if c != "label_dropout"]
    q_rows = []
    for c in raw_cols:
        q_rows.append({
            "column": c,
            "dtype": str(df[c].dtype),
            "missing_count": int(df[c].isna().sum()),
            "unique_count": int(df[c].nunique(dropna=False)),
            "iqr_outlier_count": int(q["iqr_outlier_counts"].get(c, 0)),
        })
    pd.DataFrame(q_rows).to_csv(TABLES_DIR / "data_quality_report.csv", index=False)

    # 4. Generate all 5 figures strictly from actual CSV outputs
    figs = generate_all_figures()

    # 5. Reproducibility summary JSON
    exp_meta = json.loads((METRICS_DIR / "experiments_meta.json").read_text(encoding="utf-8")) if (METRICS_DIR / "experiments_meta.json").is_file() else {}
    eval_meta = json.loads((METRICS_DIR / "evaluation_meta.json").read_text(encoding="utf-8")) if (METRICS_DIR / "evaluation_meta.json").is_file() else {}
    save_json({
        "status": "VERIFIED",
        "environment": collect_environment_info(),
        "tables_generated": sorted(p.name for p in TABLES_DIR.glob("*.csv")),
        "figures_generated": [p.name for p in figs],
        "experiments_meta": exp_meta,
        "evaluation_meta": eval_meta,
    }, METRICS_DIR / "reproducibility_summary.json")

    print(f"GENERATE_REPORTS_COMPLETE | figures={len(figs)} | tables={len(list(TABLES_DIR.glob('*.csv')))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
