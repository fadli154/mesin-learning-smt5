# Pemeriksaan Regresi Teknis, Sapuan Path Lokal, & Eksekusi Kernel Bersih (`FINAL_CORRECTIVE_VALIDATION.md`)

- **Status Pemeriksaan Regresi Teknis:** **TECHNICAL_REGRESSION_PASS (8/8)**
- **Catatan Batas Cakupan:** Lulusnya 8 pemeriksaan regresi teknis ini memverifikasi konsistensi angka, generator -> dokumen, ketiadaan path pribadi aktif, serta keberhasilan *Restart Kernel & Run All* pada *notebook* di lingkungan terkunci, tetapi **bukan** pengganti telaah metodologi ilmiah manusia.

| Pemeriksaan Teknis | Status | Bukti Aktual |
|---|---|---|
| 1. RF SD Numeric Hierarchy (RF_def 0.008501 < RF_tuned 0.010681 < GB/DT_tuned) | **PASS** | RF_def=0.008501, RF_tuned=0.010681, GB_tuned=0.022870, DT_tuned=0.023156 |
| 2. MLP Termination-Status & Warning Split (120+5=125) | **PASS** | inner=120, outer=5, total=125 |
| 3. Manuscript Generator -> MD -> DOCX -> PDF Sync & 30-Ref 1-to-1 Parity | **PASS** | ABSTRAK_ID/EN matched, docx_tables=7, refs_30_match=True, pdf_size=1030370B |
| 4. Scientific Claim Scope, #801 Timing, & Protocol Separation Check | **PASS** | forbidden_hits=[], positive_fixes=True |
| 5. Live Fresh-Kernel Notebook Re-Execution & Preflight Guard | **PASS** | live_code_cells=11/11, live_errs=0, gen_match=True, bad=[] |
| 6. Active Documentation & Code Personal-Path Sweep (0 Local User or URI Paths) | **PASS** | inspected_active_files=100, local_path_hits=0 ([]) |
| 7. Bundled P11-P14 Provenance, 214-vs-228 Audit, & Orchestrator Presence | **PASS** | bundled_p11_p14_csvs=7, loose_exp_root_files=[] |
| 8. Non-Inflated Claim-Evidence & UAS Compliance Statuses | **PASS** | Claim validator reports PASS/PARTIAL/MANUAL_REVIEW_REQUIRED with FAIL=0; Compliance=4 PASS / 5 PARTIAL / 1 N/A |
