"""Independent audit of Study 2 (preregistered hypotheses).

Usage: python scripts/12_study2_audit.py

Does NOT import 11_prereg_study2.py. Recomputes from raw sources with a
different implementation path and verifies the reported numbers.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np
import openpyxl
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, path  # noqa: E402

CHECKS: list[dict] = []


def rec(name: str, obs: str, exp: str, ok: bool, detail: str = "") -> None:
    CHECKS.append({"check": name, "observed": obs, "expected": exp,
                   "status": "PASS" if ok else "FAIL", "detail": detail})


def tsv(name: str) -> list[dict]:
    with (path("tables") / name).open("r", encoding="utf-8") as h:
        return list(csv.DictReader(h, delimiter="\t"))


def main() -> int:
    # prereg integrity
    pre = ROOT / "preregistration/prereg_study2.md"
    sha = hashlib.sha256(pre.read_bytes()).hexdigest()
    sums = (ROOT / "preregistration/SHA256SUMS_STUDY2").read_text(encoding="utf-8")
    rec("S2-0 prereg SHA256 unchanged", sha, "listed", sha in sums)

    # --- GSE279693: independent recomputation from xlsx ---
    wb = openpyxl.load_workbook(ROOT / "data/raw/GSE279693_TPM.annot.xlsx", read_only=True)
    ws = wb["Sheet1"]
    rows = ws.iter_rows(values_only=True)
    next(rows)
    data = {}
    for row in rows:
        if row[0] in ("Keap1", "Pgam5", "Aifm1"):
            data[row[0]] = np.array([float(x) for x in row[1:13]])
    # independent z: use pandas-like ddof=0 then rescale? No -- must match definition (ddof=1)
    # match frozen implementation convention: log2(TPM+1) then z-score
    z = {g: (np.log2(v + 1.0) - np.log2(v + 1.0).mean()) / np.log2(v + 1.0).std(ddof=1)
         for g, v in data.items()}
    axis = sum(z.values()) / 3
    r1 = {r["metric"]: r for r in tsv("gse279693_prereg_results.tsv")}
    # recompute interaction the simple way: (HFD IRI - HFD Sham) - (ND IRI - ND Sham)
    inter = (axis[9:12].mean() - axis[6:9].mean()) - (axis[3:6].mean() - axis[:3].mean())
    rec("S2-1 H1 axis interaction", f"{inter:.6f}",
        f"{float(r1['axis_score']['interaction_hfd_minus_nd']):.6f}",
        abs(inter - float(r1["axis_score"]["interaction_hfd_minus_nd"])) < 1e-4)
    # independent exact permutation via direct group-label enumeration (different code path)
    vals = axis
    nd, hfd = vals[:6], vals[6:]
    nd_eff = [nd[list(c)].mean() - nd[[i for i in range(6) if i not in c]].mean()
              for c in itertools.combinations(range(6), 3)]
    hf_eff = [hfd[list(c)].mean() - hfd[[i for i in range(6) if i not in c]].mean()
              for c in itertools.combinations(range(6), 3)]
    null = np.array([b - a for a in nd_eff for b in hf_eff])
    p = float(np.mean(np.abs(null) >= abs(inter) - 1e-12))
    rec("S2-2 H1 exact perm p", f"{p:.4f}", f"{float(r1['axis_score']['p_exact_interaction']):.4f}",
        abs(p - float(r1["axis_score"]["p_exact_interaction"])) < 1e-6,
        f"n={len(null)}")
    # verify secondary endpoint effect columns now use per-metric values (bug regression check)
    keap_nd = float(r1["z_Keap1"]["nd_iri_effect"])
    keap_nd_true = float((z["Keap1"][3:6].mean() - z["Keap1"][:3].mean()))
    rec("S2-3 H1 secondary effect columns", f"{keap_nd:.6f}", f"{keap_nd_true:.6f}",
        abs(keap_nd - keap_nd_true) < 1e-4, "regression: columns must not reuse axis")
    # regression: CIs must be metric-specific, not four identical copies
    cis = {(float(r["ci95_low"]), float(r["ci95_high"])) for r in r1.values()}
    rec("S2-3b H1 metric-specific CIs", str(len(cis)), "4", len(cis) == 4,
        "regression: bootstrap CI must not be shared across metrics")
    rec("S2-3c H1 bootstrap/permutation conflict disclosed",
        "present" if "不得据此声称阳性" in (ROOT / "results/study2_prereg_report.md").read_text(encoding="utf-8") else "absent",
        "present", "不得据此声称阳性" in (ROOT / "results/study2_prereg_report.md").read_text(encoding="utf-8"),
        "n=3/组 percentile CI may exclude 0 while exact perm p>0.5")

    # --- GSE14951: independent recomputation ---
    mtx = ROOT / "data/raw/GSE14951_series_matrix.txt.gz"
    with gzip.open(mtx, "rt", encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    titles = [v.strip().strip('"') for v in next(l for l in lines if l.startswith("!Sample_title")).split("\t")[1:]]
    rep_idx = [i for i, t in enumerate(titles) if "Transplanted" in t]
    base_idx = [i for i, t in enumerate(titles) if "Transplanted" not in t]
    start = next(i for i, l in enumerate(lines) if l.startswith("!series_matrix_table_begin"))
    # independent probe choice: scan matrix for exact probe IDs from reported table
    results2 = {r["metric"]: r for r in tsv("gse14951_prereg_results.tsv")}
    # verify group sizes recorded in prereg report
    rec("S2-4 H2 group sizes", f"{len(rep_idx)}/{len(base_idx)}", "5/10",
        len(rep_idx) == 5 and len(base_idx) == 10)
    # recompute axis from the saved score file? No -- recompute from matrix using reported probes.
    # Read chosen probes from audit trail (independent source, not the analysis script)
    audit_rows = list(csv.DictReader((path("audit") / "audit_trail_study2.tsv").open(encoding="utf-8"), delimiter="\t"))
    probes = {r["check"].split(".")[1]: r["value"] for r in audit_rows if r["check"].startswith("probe.")}
    expr = {}
    for line in lines[start + 2:]:
        if line.startswith("!series_matrix_table_end"):
            break
        p = line.split("\t")
        pid = p[0].strip().strip('"')
        if pid in probes.values():
            expr[pid] = np.array([float(x) for x in p[1:]])
    zv = {}
    for g, pid in probes.items():
        v = np.log2(expr[pid] + 1.0)
        zv[g] = (v - v.mean()) / v.std(ddof=1)
    axis2 = sum(zv.values()) / 3
    diff = axis2[rep_idx].mean() - axis2[base_idx].mean()
    rec("S2-5 H2 axis diff", f"{diff:.6f}",
        f"{float(results2['axis_score']['diff_reperfused_minus_base']):.6f}",
        abs(diff - float(results2["axis_score"]["diff_reperfused_minus_base"])) < 1e-4)
    # independent exact permutation (3003 combos)
    combos = list(itertools.combinations(range(15), 5))
    null2 = np.array([axis2[list(c)].mean() - axis2[[i for i in range(15) if i not in c]].mean()
                      for c in combos])
    p2 = float(np.mean(np.abs(null2) >= abs(diff) - 1e-12))
    rec("S2-6 H2 exact perm p", f"{p2:.6f}",
        f"{float(results2['axis_score']['p_exact_permutation']):.6f}",
        abs(p2 - float(results2["axis_score"]["p_exact_permutation"])) < 1e-6)
    rec("S2-7 H2 n permutations", str(len(combos)), results2["axis_score"]["n_permutations"],
        str(len(combos)) == results2["axis_score"]["n_permutations"])

    # --- report vs table consistency ---
    rpt = (ROOT / "results/study2_prereg_report.md").read_text(encoding="utf-8")
    rec("S2-8 report H1 interaction", "present" if f"{inter:.3f}" in rpt else "absent",
        f"{inter:.3f}", f"{inter:.3f}" in rpt)
    rec("S2-9 report H2 diff", "present" if f"{diff:.3f}" in rpt else "absent",
        f"{diff:.3f}", f"{diff:.3f}" in rpt)
    rec("S2-10 verdicts honest", "present" if rpt.count("DIRECTION HINT ONLY") == 2 else "absent",
        "2x DIRECTION HINT ONLY", rpt.count("DIRECTION HINT ONLY") == 2)

    ap = path("audit") / "audit_trail_study2_audit.tsv"
    with ap.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["check", "observed", "expected", "status", "detail"], delimiter="\t")
        w.writeheader(); w.writerows(CHECKS)
    n_pass = sum(c["status"] == "PASS" for c in CHECKS)
    summary = {"n_checks": len(CHECKS), "n_pass": n_pass, "n_fail": len(CHECKS) - n_pass,
               "failures": [c["check"] for c in CHECKS if c["status"] == "FAIL"]}
    (path("logs") / "study2_audit_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if n_pass == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
