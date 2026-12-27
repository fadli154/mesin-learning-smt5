# Data Source & Verification (`UAS/output/reproducibility/data/`)

- **Dataset Name:** Predict Students' Dropout and Academic Success
- **Source:** UCI Machine Learning Repository, Dataset ID `#697`
- **Official URL:** https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success
- **Direct ZIP Download URL:** https://archive.ics.uci.edu/static/public/697/predict+students+dropout+and+academic+success.zip
- **Dataset DOI:** `10.24432/C5MC89`
- **Source Article:** Realinho, V., Machado, J., Baptista, L., & Martins, M. V. (2022). *Predicting Student Dropout and Academic Success*. *Data*, 7(11), 146. `https://doi.org/10.3390/data7110146`
- **License:** Creative Commons Attribution 4.0 International (**CC BY 4.0**) — permits sharing and adaptation with attribution.
- **Format:** Semicolon-delimited CSV (`sep=";"`, UTF-8), 4,424 rows × 37 columns.
- **Verified Checksums (`checksums.sha256`):**
  - LF-normalized SHA-256: `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`
  - Raw CRLF bytes SHA-256: `3ef126de5cefff26eb11fbb4237f1a1401cb64b488e2f1d598c23cedeb4c45ae`

To verify or re-download from the official UCI repository into `data/raw/dataset-asli.csv`:

```bash
python scripts/download_data.py
```
