"""Validasi otomatis keterlacakan bukti pada UAS/output/04_CLAIM_EVIDENCE_MATRIX.csv terhadap akar UAS/."""
from __future__ import annotations

import csv
import datetime as dt
import sys
from pathlib import Path

REPRO_ROOT = Path(__file__).resolve().parents[1]
UAS_OUT = REPRO_ROOT.parent
UAS_ROOT = UAS_OUT.parent
MATRIX_PATH = UAS_OUT / "04_CLAIM_EVIDENCE_MATRIX.csv"
REPORT_PATH = UAS_OUT / "audits" / "CLAIM_EVIDENCE_VALIDATION.md"

EXPECTED_HEADER = [
    "Claim ID",
    "Article Section",
    "Claim Text",
    "Evidence File",
    "Evidence Location",
    "Evidence Type",
    "Value",
    "Partition",
    "Fold",
    "Verification Status",
    "Limitations",
]
REQUIRED_NONEMPTY = [
    "Claim ID",
    "Article Section",
    "Claim Text",
    "Evidence File",
    "Evidence Location",
    "Value",
    "Partition",
    "Verification Status",
]


def main() -> int:
    assert MATRIX_PATH.is_file(), f"Matriks tidak ditemukan: {MATRIX_PATH}"
    with open(MATRIX_PATH, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))

    assert rows, "04_CLAIM_EVIDENCE_MATRIX.csv kosong."
    header = rows[0]
    assert header == EXPECTED_HEADER, f"Header tidak sesuai: {header}"

    data_rows = rows[1:]
    col_issues: list[str] = []
    empty_issues: list[str] = []
    missing_paths: list[tuple[str, str]] = []
    resolved_rows: list[tuple[str, list[str], str]] = []

    for r_idx, raw_row in enumerate(data_rows, start=2):
        if len(raw_row) != len(EXPECTED_HEADER):
            col_issues.append(f"Baris {r_idx}: jumlah kolom {len(raw_row)} != {len(EXPECTED_HEADER)}")
            continue
        rec = dict(zip(EXPECTED_HEADER, raw_row))
        cid = rec["Claim ID"].strip()
        for col in REQUIRED_NONEMPTY:
            if not rec[col].strip():
                empty_issues.append(f"{cid or f'Row {r_idx}'}: kolom wajib '{col}' kosong")

        file_specs = [p.strip() for p in rec["Evidence File"].split(";") if p.strip()]
        if not file_specs:
            missing_paths.append((cid, "<EMPTY>"))
        ok_list: list[str] = []
        for rel_p in file_specs:
            # Larang path singkatan atau path absolut pribadi
            if ":" in rel_p or rel_p.startswith("/") or rel_p.startswith("\\"):
                missing_paths.append((cid, f"{rel_p} (non-relatif / dilarang)"))
                continue
            target = (UAS_ROOT / rel_p).resolve()
            if not target.exists():
                missing_paths.append((cid, f"{rel_p} (tidak ditemukan di {UAS_ROOT.name}/)"))
            else:
                ok_list.append(rel_p)
        resolved_rows.append((cid, ok_list, rec["Evidence Location"]))

    passed = not (col_issues or empty_issues or missing_paths)
    status_str = "PASS" if passed else "FAIL"

    lines = [
        "# Validasi Otomatis Claim-Evidence Matrix (`CLAIM_EVIDENCE_VALIDATION.md`)",
        "",
        f"**Tanggal Validasi:** {dt.datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        "**Skrip Validator:** `output/reproducibility/scripts/validate_claim_evidence.py`",
        "**Berkas Diperiksa:** `output/04_CLAIM_EVIDENCE_MATRIX.csv`",
        f"**Akar Resolusi Path Relatif:** `{UAS_ROOT.name}/`",
        f"**Total Klaim:** `{len(data_rows)}`",
        f"**Status Keseluruhan:** **{status_str}**",
        "",
        "---",
        "",
        "## 1. Hasil Pemeriksaan Struktural",
        "",
        f"- **Kesesuaian Header (`11` kolom):** {'PASS' if header == EXPECTED_HEADER else 'FAIL'}",
        f"- **Seragam `11` Kolom per Baris:** {'PASS (0 anomali)' if not col_issues else f'FAIL ({len(col_issues)} anomali)'}",
        f"- **Kelengkapan Kolom Wajib:** {'PASS (0 kosong)' if not empty_issues else f'FAIL ({len(empty_issues)} kosong)'}",
        f"- **Resolusi Path Relatif Bukti terhadap `UAS/`:** {'PASS (100% berkas ditemukan)' if not missing_paths else f'FAIL ({len(missing_paths)} path gagal)'}",
        "",
    ]

    if col_issues or empty_issues or missing_paths:
        lines.extend(["## 2. Daftar Kegagalan", ""])
        for x in col_issues + empty_issues:
            lines.append(f"- {x}")
        for cid, mp in missing_paths:
            lines.append(f"- `{cid}`: `{mp}`")
        lines.append("")

    lines.extend([
        "## 2. Ringkasan Resolusi Bukti per Klaim",
        "",
        "| Claim ID | Berkas Bukti Tervalidasi (Relatif terhadap `UAS/`) | Lokasi Spesifik | Status Path |",
        "|---|---|---|:---:|",
    ])
    for cid, ok_list, loc in resolved_rows:
        bad_for_cid = [mp for c2, mp in missing_paths if c2 == cid]
        st = "FAIL" if bad_for_cid else "FOUND"
        files_fmt = "; ".join(f"`{p}`" for p in ok_list) if ok_list else "TIDAK ADA"
        lines.append(f"| `{cid}` | {files_fmt} | {loc} | **{st}** |")

    REPORT_PATH.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"Claim-Evidence Validation: {status_str} (claims={len(data_rows)}, missing={len(missing_paths)})")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
