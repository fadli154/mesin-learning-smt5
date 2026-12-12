# Pemeriksaan Regresi Teknis, Sinkronisasi Generator-Dokumen, & Eksekusi Kernel Bersih (`FINAL_CORRECTIVE_VALIDATION.md`)

- **Status Pemeriksaan Otomatis:** **TECHNICAL_REGRESSION_PASS (8/8)**
- **Catatan Batas Cakupan:** Hasil ini membuktikan kelulusan 8 pemeriksaan regresi teknis terprogram (termasuk *Restart Kernel & Run All* secara *live* pada salinan *notebook*, sinkronisasi teks generator ke `.md`/`.docx`/`.pdf`, kebersihan folder eksperimen, dan aturan pembatasan klaim). Pemeriksaan otomatis ini **bukan** pengganti telaah metodologi ilmiah manusia.

| Pemeriksaan Teknis | Status | Bukti Aktual |
|---|---|---|
| 1. MLP Termination-Status & Warning Split (120+5=125) | **PASS** | inner=120, outer=5, total=125 |
| 2. Manuscript Generator -> MD -> DOCX -> PDF Sync | **PASS** | ABSTRAK_ID/EN matched in MD & DOCX, docx_tables=7, pdf_size=1090712B |
| 3. Protocol/Provenance Contradiction & Metric Qualifier Check | **PASS** | forbidden_hits=[], p5_p6_qualifiers_present=True |
| 4. Live Fresh-Kernel Notebook Re-Execution & Generator Sync | **PASS** | live_executed_code_cells=11/11, live_errs=0, generator_matched=True, forbidden=[] |
| 5. Active Experiment Folder Hygiene (No Legacy 214-Param Mixup) | **PASS** | loose_root_files=[], active_214_hits=[], final_coef_rows=228 |
| 6. Claim-Evidence Matrix & Bounded Validator Scope | **PASS** | claims=17, honest_scope_disclosed=True |
| 7. Dev-Only Single-Fit Benchmark & Workspace Audit Consistency | **PASS** | LR=0.1238s, GB=2.7504s, single_fit_ratio=22.21x |
| 8. UAS Compliance Honesty & Provenance Accuracy | **PASS** | Honest partial statuses verified; P12 C=0,3 provenance & bounded validator scope accurately stated |
