# Paket Reproduksibilitas Mandiri (`UAS/output/reproducibility/`)

Direktori ini berisi paket kode mandiri berbasis *relative path* (`pathlib.Path`) tanpa ketergantungan path absolut maupun impor lintas folder dari `Pertemuan 14/`.

## Struktur Direktori

```text
reproducibility/
├── README.md
├── requirements-lock.txt        # Versi pustaka runtime & uji yang terkunci dari lingkungan terverifikasi
├── environment.json             # Spesifikasi OS, CPU, Python, dan pustaka aktual saat eksekusi
├── config/experiment_config.json
├── data/
│   ├── README.md
│   ├── checksums.sha256
│   └── raw/dataset-asli.csv
├── src/                         # config, data_loader, preprocessing, models, evaluation, reporting
├── scripts/
│   ├── download_data.py         # Pengunduh aman (temp staging + ZIP check + LF SHA-256 + atomic replace)
│   ├── run_cv.py                # 5-fold CV (10 model), kalibrasi OOF Dev, koefisien LogReg
│   ├── run_harmonized_nested_cv.py # Eksperimen Harmonized 5x3 Nested-CV pada semua keluarga model
│   ├── run_benchmark.py         # Benchmark waktu single-fit murni pada Development Set (NOL akses X_test)
│   └── verify_reproduction.py   # Verifikasi teknis integritas data, fitur, metrik, dan isolasi benchmark
└── tests/                       # Pengujian otomatis data, 28 fitur, pipeline, Wilson CI, & timing Dev-only
```

## Perintah Menjalankan Ulang (dari direktori `UAS/output/reproducibility/`)

```bash
python -m pip install -r requirements-lock.txt
python scripts/download_data.py
python scripts/run_benchmark.py
python scripts/run_cv.py
python scripts/run_harmonized_nested_cv.py
pytest tests/ -v
python scripts/verify_reproduction.py
```

*Catatan:* Waktu komputasi bergantung pada perangkat keras dan beban sistem saat dijalankan; metrik klasifikasi dan hasil *cross-validation* harus cocok karena seluruh *random seed* (`SEED = 42`) terkunci.
