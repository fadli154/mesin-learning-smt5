# Dataset Directory (`data/`)

Dataset mentah **tidak dikomit ke Git** secara default sesuai kebijakan kebersihan repositori.

- **Sumber Resmi:** UCI Machine Learning Repository ID `#697` — *Predict Students' Dropout and Academic Success*
- **URL:** https://archive.ics.uci.edu/dataset/697/predict+students+dropout+and+academic+success
- **DOI:** `10.24432/C5MC89`
- **Lisensi:** `CC BY 4.0` (Atribusi: Realinho, Vieira Martins, Machado, & Baptista, 2021/2022, *Data* 7(11), 146, DOI `10.3390/data7110146`)
- **Checksum SHA-256 (LF-normalized):** `19737f02127e85ef29af536e46888a7721b6c530c3e1c6aedfbb09109c030a71`

## Cara Mengunduh dan Memverifikasi Data

```bash
python scripts/download_data.py
```

Skrip akan mengunduh arsip resmi UCI `#697`, mengekstrak `data/raw/dataset_uci_697.csv`, dan memverifikasi SHA-256 otomatis. Lihat rincian lengkap pada `docs/DATA_CARD.md`.
