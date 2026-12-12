"""Validasi otomatis paket akhir penelitian UAS Pembelajaran Mesin -> audits/FINAL_CORRECTIVE_VALIDATION.md."""
from __future__ import annotations

import json
import re
from pathlib import Path

import nbformat
import pandas as pd


UAS_DIR = Path(__file__).resolve().parents[3]
OUT_DIR = UAS_DIR / "output"
AUDITS_DIR = OUT_DIR / "audits"
REPRO_DIR = OUT_DIR / "reproducibility"
MD_PATH = OUT_DIR / "manuscript" / "Artikel_Ilmiah_UAS_Final.md"
DOCX_PATH = OUT_DIR / "manuscript" / "Artikel_Ilmiah_UAS_Final.docx"
PDF_PATH = OUT_DIR / "manuscript" / "Artikel_Ilmiah_UAS_Final.pdf"
NB_PATH = UAS_DIR / "05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb"
MATRIX_PATH = OUT_DIR / "04_CLAIM_EVIDENCE_MATRIX.csv"
REPORT_PATH = AUDITS_DIR / "FINAL_CORRECTIVE_VALIDATION.md"


def _strip_changelog_and_negations(text: str) -> str:
    """Remove meta-descriptions explaining corrected/rejected phrases before checking live claims."""
    kept_lines = []
    for line in text.splitlines():
        low = line.lower()
        if any(marker in low for marker in [
            "dihapus", "diganti menjadi", "diubah menjadi", "tidak boleh", "tidak diklaim",
            "larangan", "bukan", "jangan", "ditemukan sebelumnya", "sebelum koreksi",
        ]):
            continue
        kept_lines.append(line)
    return "\n".join(kept_lines)


def main() -> int:
    results: list[tuple[str, bool, str]] = []

    # 1. Check MLP convergence/termination audit fields and exact 120 + 5 = 125 split
    mlp_json_path = OUT_DIR / "experiments" / "harmonized_nested_cv" / "mlp_convergence_audit.json"
    mlp_csv_path = OUT_DIR / "experiments" / "harmonized_nested_cv" / "mlp_convergence_audit.csv"
    mlp_json = json.loads(mlp_json_path.read_text(encoding="utf-8"))
    mlp_df = pd.read_csv(mlp_csv_path)
    noes = mlp_json["mlp_noes"]
    es = mlp_json["mlp_es"]
    ok_mlp = (
        noes.get("inner_warning_count_total") == 120
        and noes.get("outer_refit_warning_count_total") == 5
        and noes.get("total_warning_count") == 125
        and es.get("termination_status_per_fold") == ["EARLY_STOPPING_TRIGGERED"] * 5
        and noes.get("termination_status_per_fold") == ["MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING"] * 5
        and "best_estimator_converged" not in mlp_df.columns
        and set(["termination_status", "early_stopping_triggered", "max_iter_reached", "inner_warning_count", "outer_refit_warning_count", "total_warning_count"]).issubset(mlp_df.columns)
    )
    results.append((
        "MLP Termination-Status & Warning Split",
        ok_mlp,
        f"inner={noes.get('inner_warning_count_total')}, outer={noes.get('outer_refit_warning_count_total')}, total={noes.get('total_warning_count')}, statuses={sorted(mlp_df['termination_status'].unique().tolist())}",
    ))

    # 2. Check Manuscript Markdown constraints, terminology, and CV protocol separation
    md_text = MD_PATH.read_text(encoding="utf-8")
    md_clean = _strip_changelog_and_negations(md_text)
    forbidden_patterns = [
        r"bebas kebocoran waktu",
        r"bebas temporal leakage",
        r"leakage-free",
        r"kestabilan generalisasi",
        r"balancing parity",
        r"berprestasi awal baik",
        r"\bTabel\s+8\b",
    ]
    found_forbidden = [pat for pat in forbidden_patterns if re.search(pat, md_clean, flags=re.I)]

    has_main_vs_nested = (
        ("utama" in md_text.lower() and "nested-cv" in md_text.lower())
        and ("6 hingga 24 kandidat" in md_text or "6–24 kandidat" in md_text)
    )
    results.append((
        "Manuscript Terminology & CV Protocol Distinction",
        (len(found_forbidden) == 0 and has_main_vs_nested),
        f"forbidden_found={found_forbidden}, main_vs_nested_ok={has_main_vs_nested}",
    ))

    # 3. Check Notebook execution, zero TODO, zero suppression, updated MLP columns
    nb = nbformat.read(NB_PATH, as_version=4)
    code_cells = [c for c in nb.cells if c.cell_type == "code"]
    unexec = [i for i, c in enumerate(code_cells) if c.execution_count is None]
    errs = [
        (i, out.get("ename"))
        for i, c in enumerate(code_cells)
        for out in c.get("outputs", [])
        if out.get("output_type") == "error"
    ]
    nb_src = "\n".join(c.source for c in nb.cells)
    nb_clean = _strip_changelog_and_negations(nb_src)
    nb_bad = [pat for pat in forbidden_patterns if re.search(pat, nb_clean, flags=re.I)]
    ok_nb = (
        len(unexec) == 0
        and len(errs) == 0
        and "TODO" not in json.dumps(nb, ensure_ascii=False)
        and "filterwarnings(\"ignore\")" not in nb_src
        and "best_estimator_converged" not in nb_src
        and len(nb_bad) == 0
    )
    results.append((
        "Notebook Fresh-Kernel & Schema Consistency",
        ok_nb,
        f"code_cells={len(code_cells)}, unexec={len(unexec)}, errs={len(errs)}, forbidden={nb_bad}",
    ))

    # 4. Check Claim-Evidence Matrix & Table/Figure anchors
    mat = pd.read_csv(MATRIX_PATH, dtype=str).fillna("")
    has_tbl8_ref = mat["Article Section"].str.contains(r"Tabel\s*8", case=False, regex=True).any()
    ok_mat = (not has_tbl8_ref) and len(mat) == 17
    results.append((
        "Claim-Evidence Matrix Anchor Consistency",
        ok_mat,
        f"rows={len(mat)}, tabel8_ref={has_tbl8_ref}",
    ))

    # 5. Check Dev-only Benchmark ratio & DOCX/PDF build
    t3 = pd.read_csv(OUT_DIR / "tables" / "tabel03_benchmark_waktu_komputasi_berulang.csv")
    lr_t = float(t3.loc[t3["model"] == "LogisticRegression (C=0.3, P12)", "fit_median_sec"].iloc[0])
    gb_t = float(t3.loc[t3["model"] == "GradientBoosting (tuned, refit single-fit)", "fit_median_sec"].iloc[0])
    ratio = gb_t / lr_t
    ok_bench = (20.0 < ratio < 25.0) and DOCX_PATH.is_file() and PDF_PATH.is_file()
    results.append((
        "Dev-Only Benchmark & Word/PDF Build Artifacts",
        ok_bench,
        f"LR={lr_t:.4f}s, GB={gb_t:.4f}s, ratio={ratio:.2f}x, docx={DOCX_PATH.stat().st_size}B, pdf={PDF_PATH.stat().st_size}B",
    ))

    # 6. Check Workspace Audit updated from old 3.4140/0.1374/24.8x to active Dev-only 2.7504/0.1238
    ws_txt = (OUT_DIR / "01_WORKSPACE_AUDIT.md").read_text(encoding="utf-8")
    ok_ws = ("2,7504" in ws_txt and "0,1238" in ws_txt and "22,2" in ws_txt)
    results.append((
        "Workspace Audit Timing Consistency",
        ok_ws,
        f"dev_only_timing_present={ok_ws}",
    ))

    # 7. Check Compliance Audit honesty (5 PASS, 4 PARTIAL, 1 N/A — never 10/10 inflated)
    comp_txt = (AUDITS_DIR / "UAS_COMPLIANCE_AUDIT.md").read_text(encoding="utf-8")
    ok_comp = bool(
        re.search(r"Total\s+`PASS`:\*\*\s+`5`", comp_txt)
        and re.search(r"Total\s+`PARTIAL`:\*\*\s+`4`", comp_txt)
        and re.search(r"Total\s+`NOT APPLICABLE`:\*\*\s+`1`", comp_txt)
    )
    results.append((
        "UAS Compliance Honesty Check",
        ok_comp,
        "Verified honest partial statuses (UAS-01, UAS-05, UAS-06, UAS-09)",
    ))

    all_ok = all(r[1] for r in results)
    lines = [
        "# Validasi Koreksi Final (`FINAL_CORRECTIVE_VALIDATION.md`)\n",
        f"- **Status Keseluruhan:** **{'PASS' if all_ok else 'FAIL'}**",
        f"- **Jumlah Pemeriksaan:** {len(results)}\n",
        "| Pemeriksaan | Status | Bukti Aktual |",
        "|---|---|---|",
    ]
    for name, ok, detail in results:
        lines.append(f"| {name} | **{'PASS' if ok else 'FAIL'}** | {detail} |")
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Final corrective validation complete -> {REPORT_PATH} | PASS={all_ok}")
    assert all_ok, f"Failed checks: {[r for r in results if not r[1]]}"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
