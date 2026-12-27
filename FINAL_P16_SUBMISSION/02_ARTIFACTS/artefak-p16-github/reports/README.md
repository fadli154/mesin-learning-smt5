# Reports Directory (`reports/`)

Seluruh tabel (`reports/tables/*.csv`), metrik (`reports/metrics/*.json`), dan visualisasi (`reports/figures/*.png`) dihasilkan secara otomatis dari eksekusi eksperimen aktual menggunakan:

```bash
python scripts/run_experiments.py
python scripts/evaluate.py
python scripts/generate_reports.py
```

Tidak ada tabel atau grafik yang dibuat dari angka yang diketik manual.
