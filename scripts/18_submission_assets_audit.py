"""Audit manuscript figure/table citations and asset-to-source consistency."""
from __future__ import annotations

import csv
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parent
_MANUSCRIPT_NAME = "oxeiptosis-proxy-reproducibility_submission_v0.5.md"
MS = (PROJECT / _MANUSCRIPT_NAME
      if (PROJECT / _MANUSCRIPT_NAME).exists()
      else ROOT / "manuscript" / _MANUSCRIPT_NAME)
FIGDIR = ROOT / "submission/figures"
TABDIR = ROOT / "submission/tables"
OUT = ROOT / "results/audit/submission_assets_audit.tsv"

checks: list[dict] = []


def rec(item: str, expected: str, observed: str, ok: bool, source: str) -> None:
    checks.append({"item": item, "expected": expected, "observed": observed,
                   "status": "PASS" if ok else "FAIL", "source": source})


def main() -> None:
    ms = MS.read_text(encoding="utf-8")
    for i in range(1, 5):
        for kind, folder in (("Fig", FIGDIR), ("Table", TABDIR)):
            citation = f"{kind} {i}"
            n = ms.count(citation)
            rec(f"citation:{citation}", ">=1", str(n), n >= 1, str(MS.name))
        n_caption = ms.count(f"**Fig {i}.") if False else ms.count(f"**Fig {i}.")
        rec(f"caption:Fig {i}", ">=1", str(n_caption), n_caption >= 1, str(MS.name))
        n_caption = ms.count(f"**Table {i}.")
        rec(f"caption:Table {i}", ">=1", str(n_caption), n_caption >= 1, str(MS.name))
    for path in sorted(FIGDIR.glob("*.png")):
        ok = path.stat().st_size > 10000
        # relative, stable source path so re-running in a clean clone produces
        # byte-identical output (MANIFEST integrity must survive reproduction)
        rec(f"asset:{path.name}", ">10 kB", str(path.stat().st_size), ok,
            f"submission/figures/{path.name}")
    for path in sorted(TABDIR.glob("*.tsv")):
        with path.open(encoding="utf-8", newline="") as fh:
            rows = list(csv.reader(fh, delimiter="\t"))
        ok = len(rows) >= 2 and all(len(r) == len(rows[0]) for r in rows)
        rec(f"asset:{path.name}", "consistent columns", f"{len(rows)} rows x {len(rows[0])} cols",
            ok, f"submission/tables/{path.name}")

    # Table 1 must include all 11 cohorts and the GSE302628 row from preregistration.
    with (TABDIR / "table1_cohorts.tsv").open(encoding="utf-8", newline="") as fh:
        t1 = list(csv.DictReader(fh, delimiter="\t"))
    rec("table1:13_cohorts", "13 (11 frozen + 2 post hoc subseries)", str(len(t1)), len(t1) == 13,
        "table1_cohorts.tsv")
    g302 = [r for r in t1 if r["GSE"] == "GSE302628"]
    rec("table1:GSE302628", "present", str(len(g302)), len(g302) == 1 and g302[0]["n_samples"] == "18",
        "prereg_study3.md")

    # Table 3 effect columns must match the frozen result tables.
    with (TABDIR / "table3_preregistered.tsv").open(encoding="utf-8", newline="") as fh:
        t3 = list(csv.DictReader(fh, delimiter="\t"))
    src_map = {
        "H1": ("gse279693_prereg_results.tsv", "interaction_hfd_minus_nd", "p_exact_interaction"),
        "H2": ("gse14951_prereg_results.tsv", "diff_reperfused_minus_base", "p_exact_permutation"),
        "H3": ("gse302628_h3_results.tsv", "effect_g1_minus_g2", "p_exact_permutation"),
        "H3b": ("gse302628_h3b_results.tsv", "effect_g1_minus_g2", "p_exact_permutation"),
        "H4a": ("study4_paired_results.tsv", "mean_change", "p_exact_signflip"),
        "H4b": ("study4_paired_results.tsv", "mean_change", "p_exact_signflip"),
    }
    subseries = {"H4a": "GSE228781", "H4b": "GSE228782"}
    for r in t3:
        src, key, pkey = src_map[r["Hypothesis"]]
        with (ROOT / "results/tables" / src).open(encoding="utf-8", newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        row = (next(x for x in rows if x["subseries"] == subseries[r["Hypothesis"]])
               if r["Hypothesis"] in subseries
               else next(x for x in rows if x["metric"] == "axis_score"))
        est_ok = abs(float(r["Effect"]) - float(row[key])) < 0.0006
        p_ok = abs(float(r["Exact permutation p"]) - float(row[pkey])) < 0.00006
        rec(f"table3:{r['Hypothesis']}_matches_source", "effect and p match",
            f"est={est_ok} p={p_ok}", est_ok and p_ok, src)

    # Manuscript table 4 must list eight recommendations (rounds 5-6 added three).
    t4_block = ms.split("**Table 4.")[1].split("This study has limitations")[0]
    n_recs = sum(1 for k in range(1, 9) if f"| {k} |" in t4_block)
    rec("table4:eight_recommendations", "8", str(n_recs), n_recs == 8, str(MS.name))

    # The submission DOCX must be regenerable from source and carry line numbers.
    docx_path = ROOT / "submission" / "oxeiptosis-proxy-reproducibility_submission_v0.5.docx"
    size = docx_path.stat().st_size if docx_path.exists() else 0
    rec("docx:present", ">20 kB", str(size), docx_path.exists() and size > 20000,
        "scripts/21_build_docx.py")
    if docx_path.exists():
        with zipfile.ZipFile(docx_path) as zf:
            doc_xml = zf.read("word/document.xml").decode("utf-8")
        rec("docx:line_numbers", "w:lnNumType present",
            "present" if "w:lnNumType" in doc_xml else "absent",
            "w:lnNumType" in doc_xml, "scripts/19_add_line_numbers.py")
        n_tbl = doc_xml.count("<w:tbl>")
        rec("docx:tables", "4", str(n_tbl), n_tbl == 4, str(MS.name))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["item", "expected", "observed", "status", "source"],
                           delimiter="\t", lineterminator="\n")
        w.writeheader(); w.writerows(checks)
    n_pass = sum(1 for c in checks if c["status"] == "PASS")
    for c in checks:
        if c["status"] == "FAIL":
            print(f"FAIL {c['item']}: {c['observed']} ({c['source']})")
    print(f"submission_assets_audit: {n_pass}/{len(checks)} PASS, {len(checks) - n_pass} FAIL")
    print(f"audit table: {OUT}")
    if n_pass != len(checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
