# Early Student Dropout Prediction (First-Semester Restricted Features)

Reproducible end-to-end machine learning research repository comparing regularized Logistic Regression, Decision Trees, Random Forests, Gradient Boosting, and Multilayer Perceptron (MLP) for early student dropout risk prediction using only features available at the end of the first semester.

> **Public Release Note:** This is the sanitized public-ready README template (student ID, class section, and institutional/personal emails omitted). Before publishing to a public GitHub repository, choose and add a `LICENSE` file and confirm public visibility preferences.

## Overview

- **Dataset:** *Predict Students' Dropout and Academic Success* (UCI Machine Learning Repository ID `#697`, DOI `10.24432/C5MC89`, license `CC BY 4.0`, `N = 4,424`, `37` columns, `0` missing values, `0` exact duplicates).
- **Task:** Binary probabilistic classification (`Dropout = 1` [32.12%] vs combined `Graduate` + `Enrolled` = `0` [67.88%]) restricted to `28` first-semester features (`6` second-semester features and `2` undated payment columns excluded to prevent temporal leakage).
- **Validation:** 80/20 stratified split (`SEED = 42`, Development Set `n = 3,539`, Historical Held-Out `n = 885`), 5-Fold Stratified CV + Harmonized 5×3 Nested-CV (with explicitly documented unequal search budgets: `LogReg 6`, `DT 24`, `RF 18`, `GB 24`, `MLP no-ES 8`).
- **Primary Metric:** Average Precision (AP), accompanied by ROC-AUC, F1, Brier Score, ECE-10, calibration slope/intercept, and Dev-only repeated single-fit timing.

## Quickstart

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# Linux / macOS: source .venv/bin/activate
pip install -r requirements.txt
pip install -e .

python scripts/download_data.py
python scripts/run_experiments.py
python scripts/evaluate.py
python scripts/generate_reports.py
pytest -q
```

## Architecture & Reproducibility

- **Configuration:** Single YAML source of truth in `configs/default.yaml`, validated by `src/student_dropout_ml/config.py::load_config`.
- **Leakage Prevention:** All learned preprocessing (`SimpleImputer`, `StandardScaler`, `OneHotEncoder(handle_unknown="ignore")`) is encapsulated inside `sklearn.pipeline.Pipeline`.
- **Manifest Validation:** `scripts/run_experiments.py` and `scripts/evaluate.py` emit hash-verified manifests (`experiment_manifest.json`, `evaluation_manifest.json`) checked by `validate_evidence_status()` (`14/14` strict checks).
- **Notebooks:** `notebooks/01_data_audit.ipynb` through `04_p16_final_review.ipynb` audit generated artifacts directly without manual fallback DataFrames.

## Key Limitations & Ethical Boundaries

- The `n = 885` held-out partition was previously accessed during earlier course iterations and is reported strictly as a **historical held-out evaluation**, not an untouched blind test or external validation.
- Right-censored `Enrolled` students account for `65.79%–83.33%` of operational false positives across model families.
- This research prototype is strictly for human-in-the-loop voluntary academic outreach and **must not** be used for automated dismissal, scholarship revocation, or punitive labeling.

## License

- **Dataset (UCI `#697`):** Creative Commons Attribution 4.0 International (`CC BY 4.0`).
- **Code & Documentation:** License pending author selection prior to public GitHub release.
