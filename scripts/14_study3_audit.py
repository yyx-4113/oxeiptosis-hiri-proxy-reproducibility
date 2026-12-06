"""Independent audit of study 3 (GSE302628), no import of analysis functions.

Reads raw FPKM matrix and result TSVs; recomputes axis score, effects, exact
permutation p by a different code path; verifies prereg integrity and per-metric
bootstrap CI distinctness (study-2 bug regression).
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

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, path  # noqa: E402

GENES = {"Keap1": "ENSMUSG00000003308", "Pgam5": "ENSMUSG00000029500",
         "Aifm1": "ENSMUSG00000036932"}
CHECKS: list[dict] = []


def rec(name: str, obs: str, exp: str, ok: bool, detail: str = "") -> None:
    CHECKS.append({"check": name, "observed": obs, "expected": exp,
                   "status": "PASS" if ok else "FAIL", "detail": detail})


def tsv(name: str) -> dict[str, dict]:
    with (path("tables") / name).open(encoding="utf-8") as f:
        return {r["metric"]: r for r in csv.DictReader(f, delimiter="\t")}


def main() -> int:
    pre = ROOT / "preregistration/prereg_study3.md"
    sha = hashlib.sha256(pre.read_bytes()).hexdigest()
    sums = (ROOT / "preregistration/SHA256SUMS_STUDY3").read_text(encoding="utf-8")
    rec("S3-0 prereg SHA256 unchanged", sha, "listed", sha in sums)

    # independent parse of FPKM matrix using gene SYMBOL column (different path
    # from analysis, which matches Ensembl IDs) -> guards ID mapping errors
    src = ROOT / "data/raw/GSE302628_all.fpkm_anno.txt.gz"
    with gzip.open(src, "rt", encoding="utf-8", errors="replace") as f:
        header = f.readline().rstrip("\n").split("\t")
        # expected sample order: sham1..6, IR1..6, IR-Ori1..6 (verified via GEO SOFT)
        names = ["sham1", "sham2", "sham3", "sham4", "sham5", "sham6",
                 "IR1", "IR2", "IR3", "IR4", "IR5", "IR6",
                 "IR-Ori1", "IR-Ori2", "IR-Ori3", "IR-Ori4", "IR-Ori5", "IR-Ori6"]
        idx = [header.index(n + "_FPKM") for n in names]
        # find gene symbol column: the column immediately after the annotation block
        # use the last textual column that equals known gene names; robust scan
        rows: dict[str, np.ndarray] = {}
        sym_col = None
        for line in f:
            p = line.rstrip("\n").split("\t")
            if sym_col is None:
                for j in range(38, len(p)):
                    if p[j] in ("Keap1", "Pgam5", "Aifm1"):
                        sym_col = j
                        break
            if sym_col is not None and p[sym_col] in ("Keap1", "Pgam5", "Aifm1"):
                rows[p[sym_col]] = np.array([float(p[i]) for i in idx])
        if sym_col is None:
            raise RuntimeError("cannot locate gene symbol column")
    missing = [g for g in GENES if g not in rows]
    rec("S3-1 gene symbol column parse", str(sym_col), "int>=38", sym_col is not None and not missing)
    if missing:
        raise RuntimeError(f"missing genes via symbol column: {missing}")

    z = {g: (np.log2(v + 1) - np.log2(v + 1).mean()) / np.log2(v + 1).std(ddof=1)
         for g, v in rows.items()}
    axis = sum(z.values()) / 3
    r3 = tsv("gse302628_h3_results.tsv")
    r3b = tsv("gse302628_h3b_results.tsv")

    # H3: IR(6:12) - sham(0:6)
    eff3 = axis[6:12].mean() - axis[:6].mean()
    rec("S3-2 H3 axis effect", f"{eff3:.6f}",
        f"{float(r3['axis_score']['effect_g1_minus_g2']):.6f}",
        abs(eff3 - float(r3["axis_score"]["effect_g1_minus_g2"])) < 1e-4,
        "recomputed via gene-symbol column")

    # independent exact permutation (itertools product of two combination sets,
    # different formulation: complement-based rather than full-vector mask)
    def perm_diff(a: np.ndarray, b: np.ndarray, obs: float) -> float:
        allv = np.r_[a, b]
        cbs = list(itertools.combinations(range(12), 6))
        null = []
        for c in cbs:
            rest = [i for i in range(12) if i not in c]
            null.append(allv[list(c)].mean() - allv[rest].mean())
        return float(np.mean(np.abs(np.array(null)) >= abs(obs) - 1e-12))

    p3 = perm_diff(axis[6:12], axis[:6], eff3)
    rec("S3-3 H3 exact perm p", f"{p3:.6f}", f"{float(r3['axis_score']['p_exact_permutation']):.6f}",
        abs(p3 - float(r3["axis_score"]["p_exact_permutation"])) < 1e-6, "n=924")

    # H3b: IR-Ori(12:18) - IR(6:12)
    eff3b = axis[12:18].mean() - axis[6:12].mean()
    rec("S3-4 H3b axis effect", f"{eff3b:.6f}",
        f"{float(r3b['axis_score']['effect_g1_minus_g2']):.6f}",
        abs(eff3b - float(r3b["axis_score"]["effect_g1_minus_g2"])) < 1e-4)
    p3b = perm_diff(axis[12:18], axis[6:12], eff3b)
    rec("S3-5 H3b exact perm p", f"{p3b:.6f}",
        f"{float(r3b['axis_score']['p_exact_permutation']):.6f}",
        abs(p3b - float(r3b["axis_score"]["p_exact_permutation"])) < 1e-6)

    # per-gene effects match (guard Ensembl-id vs symbol mapping consistency)
    for g in ("Keap1", "Pgam5", "Aifm1"):
        eff_g = z[g][6:12].mean() - z[g][:6].mean()
        rec(f"S3-6 H3 z_{g} effect", f"{eff_g:.6f}",
            f"{float(r3[f'z_{g}']['effect_g1_minus_g2']):.6f}",
            abs(eff_g - float(r3[f"z_{g}"]["effect_g1_minus_g2"])) < 1e-4)

    # study-2 regression: CIs must be metric-specific in both hypotheses
    for tag, table in (("H3", r3), ("H3b", r3b)):
        cis = {(float(r["ci95_low"]), float(r["ci95_high"])) for r in table.values()}
        rec(f"S3-7 {tag} metric-specific CIs", str(len(cis)), "4", len(cis) == 4)

    # report consistency and honest verdicts
    rpt = (ROOT / "results/study3_prereg_report.md").read_text(encoding="utf-8")
    rec("S3-8 report H3 effect present", "present" if f"{eff3:.3f}" in rpt else "absent",
        f"{eff3:.3f}", f"{eff3:.3f}" in rpt)
    rec("S3-9 honest verdicts", str(rpt.count("NOT SUPPORTED")), "2",
        rpt.count("NOT SUPPORTED") == 2)
    # H3 direction is opposite to prediction: must be reported as such
    rec("S3-10 H3 opposite direction disclosed",
        "present" if "| 否 |" in rpt else "absent", "present", "| 否 |" in rpt,
        "IR-sham effect positive; direction_as_predicted=False for axis")

    ap = path("audit") / "audit_trail_study3_audit.tsv"
    with ap.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=["check", "observed", "expected", "status", "detail"], delimiter="\t")
        w.writeheader(); w.writerows(CHECKS)
    summary = {"n_checks": len(CHECKS), "n_pass": sum(c["status"] == "PASS" for c in CHECKS),
               "n_fail": sum(c["status"] == "FAIL" for c in CHECKS),
               "failures": [c["check"] for c in CHECKS if c["status"] == "FAIL"]}
    (path("logs") / "study3_audit_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if summary["n_fail"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
