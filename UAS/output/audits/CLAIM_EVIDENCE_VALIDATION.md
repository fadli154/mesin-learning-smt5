# Validasi Substantif Claim-Evidence Matrix (`CLAIM_EVIDENCE_VALIDATION.md`)

- **Kriteria Pemeriksaan (10 Aspek per Klaim):** Keberadaan berkas, keterbacaan CSV/JSON, keabsahan seksi/tabel/gambar, ketersediaan kolom sumber, ketersediaan baris model/subkelompok, kesamaan nilai klaim terhadap nilai sumber, arah perbandingan numerik, kesesuaian *subset* pembanding (termasuk `CLM-08` `RF default SD = 0,008501` vs `RF tuned SD = 0,010681` pada 3 pohon *tuned*), kemunculan pada `.docx`, dan penempatan pada blok `.md` yang dirujuk.
- **Kebijakan Status Jujur:** Klaim yang merujuk *notebook* historis P11–P12 di luar `UAS.zip` diberi status `PARTIAL` (meskipun bukti ringkasan CSV P11–P14 sudah dibundel), dan klaim dengan batas interpretasi domain/etika diberi status `MANUAL_REVIEW_REQUIRED`.

## Rekapitulasi Status Klaim (`Total = 17`)
- **`PASS`:** `11`
- **`PARTIAL`:** `4`
- **`MANUAL_REVIEW_REQUIRED`:** `2`
- **`NOT_VERIFIABLE`:** `0`
- **`FAIL`:** `0`

## Rincian Evaluasi per Klaim
| Claim ID | Article Section | Path Bukti | Blok Lokasi (`MD`/`DOCX`) | Verifikasi Nilai, Kolom, Baris, & Scope Pembanding | Status |
|---|---|---|---|---|---|
| `CLM-01` | `Abstrak & 2.1` | VALID (3 file) | VALID | 4424x37, 0 missing, 0 dupes, LF SHA-256 matched in raw data, MD, & DOCX | **`PASS`** |
| `CLM-02` | `2.1 & Tabel 1` | VALID (2 file) | VALID | Exact 3-class & binary counts/percentages matched in raw data, MD 2.1/Tabel 1, & DOCX | **`PASS`** |
| `CLM-03` | `2.2 & Tabel 1` | VALID (3 file) | VALID | ColumnTransformer fit on Dev=(3539,228) & 8 excluded cols matched in config, MD 2.2/Tabel 1, & DOCX | **`PASS`** |
| `CLM-04` | `2.3` | VALID (3 file) | VALID | Split 3539/885 & bundled P11/P12 split CSVs verified; full P11-P12 .ipynb notebooks external to UAS.zip | **`PARTIAL`** |
| `CLM-05` | `3.1 & Tabel 2` | VALID (2 file) | VALID | All 5 Dummy baseline CV metrics verified in tabel01, MD 3.1/Tabel 2, & DOCX | **`PASS`** |
| `CLM-06` | `3.1, Tabel 2 & 3` | VALID (3 file) | VALID | All 9 LogReg CV metrics & lowest predictive-model gap (+0,0256) verified; P12 C=0,3 full notebook external | **`PARTIAL`** |
| `CLM-07` | `3.1 & Tabel 2` | VALID (2 file) | VALID | DT default vs Nested-CV metrics & 0/5 fold wins verified in tabel01-02, MD, & DOCX | **`PASS`** |
| `CLM-08` | `3.1 & Tabel 2` | VALID (2 file) | VALID | RF default SD (0.008501) < RF tuned SD (0.010681, min of 3 tuned trees vs 0.022870 & 0.023156) & scope verified | **`PASS`** |
| `CLM-09` | `3.1, Tabel 2 & 3` | VALID (3 file) | VALID | GB Nested-CV metrics & paired fold diff (+0.0008±0.0133, 2 wins / 3 losses) verified | **`PASS`** |
| `CLM-10` | `3.1, 3.5 & Tabel 2` | VALID (4 file) | VALID | MLP ES vs no-ES termination statuses & 120+5=125 warning split verified | **`PASS`** |
| `CLM-11` | `3.1 & Tabel 3` | VALID (3 file) | VALID | Dev-only single-estimator fit median times & 22.2x scope verified | **`PASS`** |
| `CLM-12` | `3.1 & Gambar 5` | VALID (4 file) | VALID | Balanced OOF calibration metrics & top LogReg beta (-2.3337) verified in 3.1/Gambar 5 | **`PASS`** |
| `CLM-13` | `2.3 & Model Selection` | VALID (4 file) | VALID | Harmonized Nested-CV 4/5 C=0.3 & bundled P12 CSV verified; full P12 .ipynb external to UAS.zip | **`PARTIAL`** |
| `CLM-14` | `Abstrak, 3.2 & Tabel 4` | VALID (2 file) | VALID | All 11 historical partition metrics verified; historical P11-P12 .ipynb notebooks external | **`PARTIAL`** |
| `CLM-15` | `3.3, Tabel 4 & 5` | VALID (2 file) | VALID | All Enrolled FP ratios & 4 case rows verified (#801 timing unassumed); qualitative interpretation requires human review | **`MANUAL_REVIEW_REQUIRED`** |
| `CLM-16` | `3.4, Tabel 6 & Gambar 4` | VALID (2 file) | VALID | All subgroup counts & Wilson 95% CIs verified; ethical/fairness interpretation requires human review | **`MANUAL_REVIEW_REQUIRED`** |
| `CLM-17` | `3.4 & Tabel 7` | VALID (1 file) | VALID | Sensitivity n=2904/726, prevalence shift 32.12%->39.15% (Dummy 0.3915), & all 5 model APs verified | **`PASS`** |
