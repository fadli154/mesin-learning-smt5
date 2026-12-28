# Laporan Audit Akhir Artefak Pertemuan 16 (Remediasi Final)

Tanggal audit: `2026-12-28`  
Run ID eksperimen: `run-20261227T180413Z-f9394374`  
Repositori: `artefak-p16-github/`  
Mahasiswa: **Fadli Hifziansyah** (NIM `241730042`, Kelas `5 INF B`, Program Studi Informatika, UIN Sultan Maulana Hasanuddin Banten)

## 1. Hasil Quality Gates Otomatis (A–F)

| Gate | Cakupan Pemeriksaan | Status | Bukti Aktual |
|---|---|---|---|
| **Gate A** | Kelengkapan struktur folder, konfigurasi YAML, skrip, `docs/`, `deliverables/`, dan manifest | `PASS` | `34` berkas wajib & `experiment_manifest.json` terverifikasi tersedia. |
| **Gate B** | Tidak ada berkas `LICENSE` dibuat tanpa pilihan penulis | `PASS` | `LICENSE` belum dibuat; dijelaskan di `README.md` Bagian 21. |
| **Gate C** | Keempat notebook bebas *fallback* angka manual dan bebas error *fresh kernel* | `PASS` | `4/4` notebook lulus eksekusi *fresh kernel* (`0` error, `0` *fallback* DataFrame). |
| **Gate D** | Seluruh tabel CSV, 5 gambar artikel (`article_fig01..05.png`), dan status bukti berasal dari eksekusi aktual | `PASS` | `18` CSV + `5` PNG 300 DPI dibangkitkan oleh `run_experiments.py` (`468,02s`), `evaluate.py` (`136,96s`), dan `generate_reports.py` (`status = VERIFIED`, `14/14` cek manifest eksperimen + evaluasi). |
| **Gate E** | Nol path absolut lokal pribadi, nol API key, dan nol rahasia/token | `PASS` | Pemindaian seluruh berkas teks menemukan `0` pelanggaran. |
| **Gate F** | Kebersihan Git (`.gitignore` mengecualikan `data/raw/*.csv`, `artifacts/*.joblib`, `.venv/`, `__pycache__/`) | `PASS` | Aturan `.gitignore` terverifikasi; cache dibersihkan sebelum pengemasan. |

## 2. Verifikasi Pengujian, Referensi, dan Klaim

- **Unit & integrasi (`pytest -q`):** `20 passed` pada 6 berkas uji (`reports/testing/pytest_report.txt`, `docs/TEST_RESULTS.md`).
- **Pelacakan 5 gambar artikel:** `5/5 VERIFIED` (`docs/ARTICLE_FIGURE_TRACEABILITY.csv`).
- **Audit 17 klaim artikel:** `15 VERIFIED`, `2 PARTIAL` (`CLM-04` & `CLM-14` terkait riwayat *historical held-out* `n = 885`, seluruh nomor halaman PDF dan fungsi Python aktual cocok; `docs/CLAIMS_EVIDENCE_MATRIX.csv`).
- **Audit 30 referensi:** `29/29` DOI terverifikasi via OpenAlex API (+ 1 URL resmi JMLR tanpa DOI), `30/30` disitasi di badan artikel (`docs/audits/REFERENCE_VERIFICATION.csv`, 11 kolom tunggal).
- **Metadata DOCX artikel:** Metadata warisan template telah dibersihkan menjadi `Fadli Hifziansyah` dan PDF diekspor ulang via Microsoft Word (`15` halaman).

## 3. Ringkasan Status Jujur Checklist 12 Kriteria P16

- **`PASS` (7/12):** Kriteria 1, 2, 3, 5, 6, 7, 9.
- **`PARTIAL` (4/12):** Kriteria 4 (*historical held-out* P11–P12), Kriteria 8 (`Formal similarity verification not available in current evidence package`), Kriteria 10 (persetujuan co-author `Ahmad Tabrani` masih `PENDING`), Kriteria 11 (catatan perbedaan font 11pt template vs 12pt OJS & posisi Pendahuluan).
- **`NOT VERIFIED` (1/12):** Kriteria 12 (`NOT SUBMITTED`, belum ada ID naskah OJS / LoA).
- **`FAIL` (0/12).**
