# Artifacts Directory (`artifacts/`)

File model biner terserialisasi (`.joblib`) dikecualikan dari Git melalui `.gitignore` agar repositori tetap ringan.

Untuk meregenerasi model acuan `artifacts/logreg_c03_pipeline.joblib` (~10 KB), jalankan:

```bash
python scripts/download_data.py
python scripts/evaluate.py
```
