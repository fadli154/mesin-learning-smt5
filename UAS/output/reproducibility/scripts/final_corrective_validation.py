"""Pemeriksaan regresi teknis, sinkronisasi generator-dokumen, sapuan path pribadi, & eksekusi kernel bersih UAS(4)."""
from __future__ import annotations

import copy
import importlib.util
import json
import re
from pathlib import Path

import docx
import nbformat
from nbclient import NotebookClient
import pandas as pd


UAS_DIR = Path(__file__).resolve().parents[3]
OUT_DIR = UAS_DIR / "output"
AUDITS_DIR = OUT_DIR / "audits"
MD_PATH = OUT_DIR / "manuscript" / "Artikel_Ilmiah_UAS_Final.md"
DOCX_PATH = OUT_DIR / "manuscript" / "Artikel_Ilmiah_UAS_Final.docx"
PDF_PATH = OUT_DIR / "manuscript" / "Artikel_Ilmiah_UAS_Final.pdf"
NB_PATH = UAS_DIR / "05_UAS_Notebook_Artikel_Ilmiah_Pembelajaran_Mesin.ipynb"
MANUSCRIPT_GEN_PATH = OUT_DIR / "scripts" / "build_uas_manuscript.py"
NOTEBOOK_GEN_PATH = OUT_DIR / "scripts" / "build_uas_notebook.py"
MATRIX_PATH = OUT_DIR / "04_CLAIM_EVIDENCE_MATRIX.csv"
REPORT_PATH = AUDITS_DIR / "FINAL_CORRECTIVE_VALIDATION.md"


def _load_module(path: Path, name: str):
    spec = importlib.util.spec_from_file_location(name, path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _strip_md_formatting(text: str) -> str:
    return text.replace("***", "").replace("**", "").replace("*", "").replace("`", "").strip()


def _strip_changelog_and_negations(text: str) -> str:
    kept = []
    in_banned_list = False
    for line in text.splitlines():
        low = line.lower()
        if "banned_phrases = [" in low or "forbidden_patterns = [" in low:
            in_banned_list = True
            continue
        if in_banned_list:
            if "]" in line:
                in_banned_list = False
            continue
        if any(m in low for m in [
            "dihapus", "diganti menjadi", "diubah menjadi", "tidak boleh", "tidak diklaim",
            "larangan", "bukan verifikasi semantik", "bukan pembuktian semantik", "jangan",
            "ditemukan sebelumnya", "sebelum koreksi", "kondisi sebelumnya", "klaim salah",
        ]):
            continue
        kept.append(line)
    return "\n".join(kept)


def sweep_personal_paths() -> tuple[int, list[str]]:
    """Sweep all active files in UAS/ (excluding frozen archive/ and experiments/original/) for local paths."""
    pat = re.compile(r"(file:///|[cC]:[/\\][uU]sers[/\\]|[cC]:[/\\]fadli)", re.I)
    inspected = 0
    hits: list[str] = []
    skip_scripts = {"verify_reproduction.py", "final_corrective_validation.py"}
    for p in sorted(UAS_DIR.rglob("*")):
        if not p.is_file():
            continue
        rel_parts = p.relative_to(UAS_DIR).parts
        if "archive" in rel_parts or ("experiments" in rel_parts and "original" in rel_parts):
            continue
        if p.name in skip_scripts:
            continue
        if p.suffix.lower() not in {".md", ".py", ".csv", ".json", ".txt", ".ipynb", ".ps1", ".bib"}:
            continue
        inspected += 1
        for idx, line in enumerate(p.read_text(encoding="utf-8", errors="ignore").splitlines(), start=1):
            if pat.search(line):
                hits.append(f"{p.relative_to(UAS_DIR).as_posix()}:L{idx}")
    return inspected, hits


def main() -> int:
    results: list[tuple[str, bool, str]] = []

    # 1. RF SD Numeric Truth & Comparator Scope (CORRECTION 01)
    t1 = pd.read_csv(OUT_DIR / "tables" / "tabel01_perbandingan_5fold_cv_10_model.csv")
    rf_def_sd = float(t1.loc[t1["model"] == "RandomForest (default, n=200)", "sd_cv_ap"].iloc[0])
    rf_tun_sd = float(t1.loc[t1["model"] == "RandomForest (tuned Nested-CV)", "sd_cv_ap"].iloc[0])
    dt_tun_sd = float(t1.loc[t1["model"] == "DecisionTree (tuned Nested-CV)", "sd_cv_ap"].iloc[0])
    gb_tun_sd = float(t1.loc[t1["model"] == "GradientBoosting (tuned Nested-CV)", "sd_cv_ap"].iloc[0])
    ok_rf = (rf_def_sd < rf_tun_sd) and (rf_tun_sd < gb_tun_sd < dt_tun_sd)
    results.append((
        "1. RF SD Numeric Hierarchy (RF_def 0.008501 < RF_tuned 0.010681 < GB/DT_tuned)",
        ok_rf,
        f"RF_def={rf_def_sd:.6f}, RF_tuned={rf_tun_sd:.6f}, GB_tuned={gb_tun_sd:.6f}, DT_tuned={dt_tun_sd:.6f}",
    ))

    # 2. MLP Termination-Status & Warning Split
    mlp_json = json.loads((OUT_DIR / "experiments" / "harmonized_nested_cv" / "mlp_convergence_audit.json").read_text(encoding="utf-8"))
    noes, es = mlp_json["mlp_noes"], mlp_json["mlp_es"]
    ok_mlp = (
        noes.get("inner_warning_count_total") == 120
        and noes.get("outer_refit_warning_count_total") == 5
        and noes.get("total_warning_count") == 125
        and es.get("termination_status_per_fold") == ["EARLY_STOPPING_TRIGGERED"] * 5
        and noes.get("termination_status_per_fold") == ["MAX_ITER_REACHED_WITH_CONVERGENCE_WARNING"] * 5
    )
    results.append((
        "2. MLP Termination-Status & Warning Split (120+5=125)",
        ok_mlp,
        f"inner={noes.get('inner_warning_count_total')}, outer={noes.get('outer_refit_warning_count_total')}, total={noes.get('total_warning_count')}",
    ))

    # 3. Generator -> MD -> DOCX -> PDF Sync + 1-to-1 References Parity
    ms_gen = _load_module(MANUSCRIPT_GEN_PATH, "build_uas_manuscript")
    md_text = MD_PATH.read_text(encoding="utf-8")
    doc = docx.Document(DOCX_PATH)
    docx_full_text = "\n".join([p.text for p in doc.paragraphs] + [" | ".join(c.text.strip() for c in r.cells) for t in doc.tables for r in t.rows])
    refs_df = pd.read_csv(OUT_DIR / "references_verified.csv")
    refs_match = (
        len(refs_df) == len(ms_gen.REFERENCES_IEEE) == 30
        and all(
            ms_gen.REFERENCES_IEEE[i].startswith(f"[{int(row['ref_num'])}]\t")
            and str(int(row["year"])) in ms_gen.REFERENCES_IEEE[i]
            and (pd.isna(row["doi"]) or str(row["doi"]).strip() == "" or str(row["doi"]).lower() in ms_gen.REFERENCES_IEEE[i].lower())
            for i, (_, row) in enumerate(refs_df.iterrows())
        )
    )
    ok_sync = (
        ms_gen.ABSTRAK_ID in md_text
        and ms_gen.ABSTRACT_EN in md_text
        and _strip_md_formatting(ms_gen.ABSTRAK_ID) in docx_full_text
        and _strip_md_formatting(ms_gen.ABSTRACT_EN) in docx_full_text
        and len(doc.tables) == 7
        and refs_match
        and PDF_PATH.is_file()
        and PDF_PATH.stat().st_size > 500_000
        and PDF_PATH.stat().st_mtime >= DOCX_PATH.stat().st_mtime - 1.0
    )
    results.append((
        "3. Manuscript Generator -> MD -> DOCX -> PDF Sync & 30-Ref 1-to-1 Parity",
        ok_sync,
        f"ABSTRAK_ID/EN matched, docx_tables={len(doc.tables)}, refs_30_match={refs_match}, pdf_size={PDF_PATH.stat().st_size}B",
    ))

    # 4. Forbidden Claims & Contradictions Sweep (Generators + MD + DOCX + Audits)
    forbidden_patterns = [
        r"simpangan baku[^\n]{0,45}terkecil di antara(?: seluruh)? model pembelajar",
        r"SD[^\n]{0,25}terkecil di antara(?: seluruh)? model pembelajar",
        r"5×3 Nested-CV khusus tiga model pohon dan \*?MLP\*? konfigurasi tetap",
        r"MLP[^\n]{0,40}berprotokol\s+\*?Nested",
        r"bertumpu murni pada validasi silang di \*?Development Set",
        r"seluruh pemilihan model[^\n]{0,50}bertumpu murni",
        r"seluruh pemilihan model[^\n]{0,50}diisolasi di \*?Development",
        r"Satu blok perintah untuk meregenerasi seluruh tabel CSV",
        r"putus studi pasca-Sem\.\s*1",
        r"bebas kebocoran waktu",
        r"bebas temporal leakage",
        r"leakage-free",
        r"kestabilan generalisasi",
        r"balancing parity",
        r"berprestasi awal baik",
        r"validasi semantik menyeluruh",
        r"validasi semantik otomatis",
        r"mengungkap mengapa peningkatan kapasitas nonlinier",
        r"pola yang persis sama",
        r"\bTabel\s+8\b",
    ]
    ms_gen_src = MANUSCRIPT_GEN_PATH.read_text(encoding="utf-8")
    nb_gen_src = NOTEBOOK_GEN_PATH.read_text(encoding="utf-8")
    ws_src = (OUT_DIR / "01_WORKSPACE_AUDIT.md").read_text(encoding="utf-8")
    sci_src = (AUDITS_DIR / "SCIENTIFIC_AUDIT.md").read_text(encoding="utf-8")
    bad_hits: list[str] = []
    for label, txt in [
        ("build_uas_manuscript.py", ms_gen_src),
        ("build_uas_notebook.py", nb_gen_src),
        ("MD", md_text),
        ("DOCX", docx_full_text),
        ("01_WORKSPACE_AUDIT.md", ws_src),
        ("SCIENTIFIC_AUDIT.md", sci_src),
    ]:
        cleaned = _strip_changelog_and_negations(txt)
        for pat in forbidden_patterns:
            if re.search(pat, cleaned, flags=re.I):
                bad_hits.append(f"{label}:{pat}")

    has_positive_fixes = (
        "tiga konfigurasi pohon yang menjalani *Nested-CV* pada protokol utama" in md_text
        and "0,0085" in md_text
        and "waktu terjadinya *dropout*" in md_text
        and "tidak menghasilkan pola kesalahan yang identik" in md_text
        and "tanpa memakai skor partisi uji historis" in md_text
        and "Harmonized 5×3 Nested Cross-Validation" in nb_gen_src
    )
    results.append((
        "4. Scientific Claim Scope, #801 Timing, & Protocol Separation Check",
        (len(bad_hits) == 0 and has_positive_fixes),
        f"forbidden_hits={bad_hits}, positive_fixes={has_positive_fixes}",
    ))

    # 5. LIVE Fresh-Kernel Execution of Saved Notebook + Generator Sync
    nb_gen = _load_module(NOTEBOOK_GEN_PATH, "build_uas_notebook")
    nb_saved = nbformat.read(NB_PATH, as_version=4)
    nb_src_joined = "\n".join(c.source for c in nb_saved.cells)
    nb_bad = [pat for pat in forbidden_patterns if re.search(pat, _strip_changelog_and_negations(nb_src_joined), flags=re.I)]
    gen_match = (nb_gen.SUMMARY_200_300 in nb_src_joined and nb_gen.CONCLUSION_300_500 in nb_src_joined)

    nb_fresh = copy.deepcopy(nb_saved)
    for c in nb_fresh.cells:
        if c.cell_type == "code":
            c.outputs = []
            c.execution_count = None
    client = NotebookClient(nb_fresh, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(UAS_DIR)}})
    client.execute()
    code_cells = [c for c in nb_fresh.cells if c.cell_type == "code"]
    live_errs = [
        (i, out.get("ename"), out.get("evalue"))
        for i, c in enumerate(code_cells)
        for out in c.get("outputs", [])
        if out.get("output_type") == "error"
    ]
    ok_nb = (
        gen_match
        and len(nb_bad) == 0
        and all(c.execution_count is not None for c in code_cells)
        and len(live_errs) == 0
        and "TODO" not in json.dumps(nb_saved, ensure_ascii=False)
        and "NOT_VERIFIABLE_ENVIRONMENT_MISMATCH" in nb_src_joined
    )
    results.append((
        "5. Live Fresh-Kernel Notebook Re-Execution & Preflight Guard",
        ok_nb,
        f"live_code_cells={len(code_cells)}/11, live_errs={len(live_errs)}, gen_match={gen_match}, bad={nb_bad}",
    ))

    # 6. Personal / Absolute Path Sweep (CORRECTION 08)
    inspected_files, path_hits = sweep_personal_paths()
    results.append((
        "6. Active Documentation & Code Personal-Path Sweep (0 Local User or URI Paths)",
        len(path_hits) == 0,
        f"inspected_active_files={inspected_files}, local_path_hits={len(path_hits)} ({path_hits})",
    ))

    # 7. Provenance & Coefficient Audits + Active Folder Hygiene (CORRECTION 07, 10, 11)
    exp_dir = OUT_DIR / "experiments"
    loose_files = [f.name for f in exp_dir.iterdir() if f.is_file() and f.name != "README.md"]
    prov_bundled = list((OUT_DIR / "provenance" / "bundled_p11_p14_evidence").glob("*.csv"))
    ok_prov = (
        len(loose_files) == 0
        and len(prov_bundled) >= 6
        and (OUT_DIR / "provenance" / "historical_experiment_provenance.md").is_file()
        and (AUDITS_DIR / "COEFFICIENT_PROVENANCE_AUDIT.md").is_file()
        and (AUDITS_DIR / "INDEPENDENT_ENVIRONMENT_VERIFICATION.md").is_file()
        and (OUT_DIR / "reproducibility" / "scripts" / "run_full_pipeline.py").is_file()
    )
    results.append((
        "7. Bundled P11-P14 Provenance, 214-vs-228 Audit, & Orchestrator Presence",
        ok_prov,
        f"bundled_p11_p14_csvs={len(prov_bundled)}, loose_exp_root_files={loose_files}",
    ))

    # 8. Honest Claim-Evidence & UAS Compliance Non-Inflation Check
    cev_txt = (AUDITS_DIR / "CLAIM_EVIDENCE_VALIDATION.md").read_text(encoding="utf-8")
    comp_txt = (AUDITS_DIR / "UAS_COMPLIANCE_AUDIT.md").read_text(encoding="utf-8")
    ok_honest = (
        "`PARTIAL`:" in cev_txt
        and "`MANUAL_REVIEW_REQUIRED`:" in cev_txt
        and "`FAIL`:** `0`" in cev_txt
        and bool(re.search(r"Total\s+`PASS`:\*\*\s+`4`", comp_txt))
        and bool(re.search(r"Total\s+`PARTIAL`:\*\*\s+`5`", comp_txt))
    )
    results.append((
        "8. Non-Inflated Claim-Evidence & UAS Compliance Statuses",
        ok_honest,
        "Claim validator reports PASS/PARTIAL/MANUAL_REVIEW_REQUIRED with FAIL=0; Compliance=4 PASS / 5 PARTIAL / 1 N/A",
    ))

    all_ok = all(r[1] for r in results)
    lines = [
        "# Pemeriksaan Regresi Teknis, Sapuan Path Lokal, & Eksekusi Kernel Bersih (`FINAL_CORRECTIVE_VALIDATION.md`)\n",
        "- **Status Pemeriksaan Regresi Teknis:** **" + ("TECHNICAL_REGRESSION_PASS (8/8)" if all_ok else "FAIL") + "**",
        "- **Catatan Batas Cakupan:** Lulusnya 8 pemeriksaan regresi teknis ini memverifikasi konsistensi angka, generator -> dokumen, ketiadaan path pribadi aktif, serta keberhasilan *Restart Kernel & Run All* pada *notebook* di lingkungan terkunci, tetapi **bukan** pengganti telaah metodologi ilmiah manusia.\n",
        "| Pemeriksaan Teknis | Status | Bukti Aktual |",
        "|---|---|---|",
    ]
    for name, ok, detail in results:
        lines.append(f"| {name} | **{'PASS' if ok else 'FAIL'}** | {detail} |")
    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Final corrective validation complete -> {REPORT_PATH.relative_to(UAS_DIR).as_posix()} | PASS={all_ok}")
    assert all_ok, f"Failed checks: {[r for r in results if not r[1]]}"
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
