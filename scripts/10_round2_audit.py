"""Round-2 independent audit: recompute key statistics via a different path.

Usage: python scripts/10_round2_audit.py

This script does NOT import any analysis module. It reads the tabular products
and recomputes statistics from scratch (different code path, different RNG
stream), then verifies that the reported numbers match the authoritative
tables. A mismatch is a FAIL, never auto-corrected.

Checks:
  A. IRF8-cKO axis_score difference + exact permutation p (n=3 vs 3).
  B. GSE10654 young/old x sham/IR interaction on axis_score.
  C. GSE151648 IRI+/IRI- between-group difference (Welch t + Mann-Whitney).
  D. Cross-product consistency: reports vs authoritative TSVs (no hardcoded
     expected values -- expectations are derived from the tables).
  E. Gene-set SHA256 unchanged.
  F. No residual placeholder / math-identity columns in published tables.
"""

from __future__ import annotations

import csv
import hashlib
import itertools
import json
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config, path  # noqa: E402

CHECKS: list[dict] = []


def record(name: str, observed: str, expected: str, ok: bool, detail: str = "") -> None:
    CHECKS.append({
        "check": name, "observed": observed, "expected": expected,
        "status": "PASS" if ok else "FAIL", "detail": detail,
    })


def close(a: float, b: float, tol: float = 1e-4) -> bool:
    return bool(np.isfinite(a) and np.isfinite(b) and abs(a - b) <= tol)


def read_tsv(name: str) -> list[dict]:
    with (path("tables") / name).open("r", encoding="utf-8") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def main() -> int:
    cfg = load_config()
    seed = int(cfg["seed"])

    # ---- A. IRF8-cKO independent recomputation ----------------------------
    score_rows = read_tsv("axis_scores_gse171982.tsv")
    ko = np.array([float(r["axis_score"]) for r in score_rows if r["group"] == "IRF8-cKO"])
    wt = np.array([float(r["axis_score"]) for r in score_rows if r["group"] == "WT"])
    obs_a = float(ko.mean() - wt.mean())
    pooled = np.concatenate([ko, wt])
    n = len(pooled)
    combos = list(itertools.combinations(range(n), len(ko)))
    null = []
    for combo in combos:
        mask = np.zeros(n, dtype=bool)
        mask[list(combo)] = True
        null.append(pooled[mask].mean() - pooled[~mask].mean())
    p_a = float(np.mean(np.abs(np.array(null)) >= abs(obs_a) - 1e-12))
    table_a = {r["metric"]: r for r in read_tsv("irf8_perturbation.tsv")}["axis_score"]
    record("A1 IRF8 axis delta", f"{obs_a:.6f}", f"{float(table_a['mean_kO_minus_wt']):.6f}",
           close(obs_a, float(table_a["mean_kO_minus_wt"])))
    record("A2 IRF8 exact p", f"{p_a:.4f}", f"{float(table_a['p_exact_two_sided']):.4f}",
           close(p_a, float(table_a["p_exact_two_sided"]), 1e-6))
    record("A3 IRF8 n_permutations", str(len(combos)), table_a["n_permutations"],
           str(len(combos)) == table_a["n_permutations"])

    # ---- B. GSE10654 interaction independent recomputation ---------------
    rows_54 = read_tsv("axis_scores_gse10654.tsv")
    grp: dict[tuple[str, str], list[float]] = {}
    for r in rows_54:
        grp.setdefault((r["age"], r["treatment"]), []).append(float(r["axis_score"]))
    young_ir = np.array(grp[("young", "IR")])
    young_sham = np.array(grp[("young", "sham")])
    old_ir = np.array(grp[("old", "IR")])
    old_sham = np.array(grp[("old", "sham")])
    if min(len(x) for x in (young_ir, young_sham, old_ir, old_sham)) != 3:
        raise RuntimeError(f"Unexpected GSE10654 group sizes: "
                           f"{[len(x) for x in (young_ir, young_sham, old_ir, old_sham)]}")
    eff_young = float(young_ir.mean() - young_sham.mean())
    eff_old = float(old_ir.mean() - old_sham.mean())
    obs_b = eff_old - eff_young
    table_b = {r["metric"]: r for r in read_tsv("age_interaction_gse10654.tsv")}["axis_score"]
    record("B1 GSE10654 interaction", f"{obs_b:.6f}",
           f"{float(table_b['observed_interaction']):.6f}",
           close(obs_b, float(table_b["observed_interaction"])))
    record("B2 young IR effect", f"{eff_young:.6f}",
           f"{float(table_b['young_ir_effect']):.6f}",
           close(eff_young, float(table_b["young_ir_effect"])))
    record("B3 old IR effect", f"{eff_old:.6f}",
           f"{float(table_b['old_ir_effect']):.6f}",
           close(eff_old, float(table_b["old_ir_effect"])))
    # permutation null: exchange treatment labels within each age stratum
    strata = [np.concatenate([a, b]) for a, b in ((young_ir, young_sham), (old_ir, old_sham))]
    null_b = []
    for c1 in itertools.combinations(range(6), 3):
        m1 = np.zeros(6, dtype=bool); m1[list(c1)] = True
        e1 = strata[0][m1].mean() - strata[0][~m1].mean()
        for c2 in itertools.combinations(range(6), 3):
            m2 = np.zeros(6, dtype=bool); m2[list(c2)] = True
            e2 = strata[1][m2].mean() - strata[1][~m2].mean()
            null_b.append(e2 - e1)
    p_b = float(np.mean(np.abs(np.array(null_b)) >= abs(obs_b) - 1e-12))
    record("B4 GSE10654 perm p", f"{p_b:.4f}", f"{float(table_b['p_exact_two_sided']):.4f}",
           close(p_b, float(table_b["p_exact_two_sided"]), 1e-6),
           f"n={len(null_b)}")

    # ---- C. IRI severity independent recomputation -----------------------
    train_rows = read_tsv("axis_scores_train.tsv")
    with (path("manifest") / "gsm_characteristics.tsv").open("r", encoding="utf-8") as handle:
        iri_map = {r["title"]: r["value"] for r in csv.DictReader(handle, delimiter="\t")
                   if r["gse"] == "GSE151648" and r["key"] == "iri"}
    by_patient: dict[str, dict[str, dict]] = {}
    for r in train_rows:
        pid = r["sample_id"].split("-")[0]
        ph = "Pre" if r["phase"].startswith("Pre") else ("Post" if r["phase"].startswith("Post") else "")
        by_patient.setdefault(pid, {})[ph] = r
    deltas = {"IRI+": [], "IRI-": []}
    for pid, phases in sorted(by_patient.items()):
        if "Pre" not in phases or "Post" not in phases:
            continue
        labels = {iri_map.get(phases[p]["sample_id"], "") for p in ("Pre", "Post")}
        if len(labels) != 1:
            continue
        label = labels.pop()
        deltas[label].append(float(phases["Post"]["axis_score"]) - float(phases["Pre"]["axis_score"]))
    pos = np.array(deltas["IRI+"]); neg = np.array(deltas["IRI-"])
    obs_c = float(pos.mean() - neg.mean())
    p_welch = float(stats.ttest_ind(pos, neg, equal_var=False).pvalue)
    p_mw = float(stats.mannwhitneyu(pos, neg, alternative="two-sided").pvalue)
    table_c = {r["metric"]: r for r in read_tsv("iri_severity_stratification.tsv")}["axis_score"]
    record("C1 IRI n_pos", str(len(pos)), table_c["n_IRI_pos"], str(len(pos)) == table_c["n_IRI_pos"])
    record("C2 IRI n_neg", str(len(neg)), table_c["n_IRI_neg"], str(len(neg)) == table_c["n_IRI_neg"])
    record("C3 IRI between-group diff", f"{obs_c:.6f}",
           f"{float(table_c['between_group_diff']):.6f}",
           close(obs_c, float(table_c["between_group_diff"])))
    record("C4 IRI Welch p", f"{p_welch:.6f}", f"{float(table_c['p_welch_t']):.6f}",
           close(p_welch, float(table_c["p_welch_t"]), 1e-5))
    record("C5 IRI Mann-Whitney p", f"{p_mw:.6f}", f"{float(table_c['p_mannwhitney']):.6f}",
           close(p_mw, float(table_c["p_mannwhitney"]), 1e-6))
    # bootstrap CI with a DIFFERENT seed stream -- should be close, not identical
    boot_rng = np.random.default_rng(seed + 97)
    boot = [boot_rng.choice(pos, len(pos), replace=True).mean() -
            boot_rng.choice(neg, len(neg), replace=True).mean() for _ in range(2000)]
    lo, hi = np.percentile(boot, [2.5, 97.5])
    record("C6 IRI bootstrap CI overlap", f"({lo:.3f},{hi:.3f})",
           f"({float(table_c['ci95_low']):.3f},{float(table_c['ci95_high']):.3f})",
           bool(lo < float(table_c["ci95_high"]) and hi > float(table_c["ci95_low"])),
           "different seed, 2000 vs 1000 draws -- intervals should overlap")
    # MC permutation p with different seed stream -- tolerance = 4*MC SE
    perm_rng = np.random.default_rng(seed + 98)
    all_d = np.concatenate([pos, neg])
    extreme = 0
    for _ in range(20000):
        perm = perm_rng.permutation(len(all_d))
        d = all_d[perm[:len(pos)]].mean() - all_d[perm[len(pos):]].mean()
        if abs(d) >= abs(obs_c) - 1e-12:
            extreme += 1
    p_c2 = (extreme + 1) / 20001
    p_c1 = float(table_c["p_mc_permutation"])
    tol_c = 4 * max(float(table_c["mc_se"]), np.sqrt(p_c1 * (1 - p_c1) / 20001))
    record("C7 IRI MC perm p (diff seed)", f"{p_c2:.4f}", f"{p_c1:.4f}",
           bool(abs(p_c2 - p_c1) <= tol_c), f"tolerance +/-{tol_c:.4f} = 4x MC SE")

    # ---- D. Report vs table consistency (expectations derived, not hardcoded)
    rpt_iri = (ROOT / "results" / "iri_severity_report.md").read_text(encoding="utf-8")
    rpt_axis = (ROOT / "results" / "axis_consistency_report.md").read_text(encoding="utf-8")
    rpt_age = (ROOT / "results" / "age_timecourse_report.md").read_text(encoding="utf-8")
    rpt_irf8 = (ROOT / "results" / "irf8_perturbation_report.md").read_text(encoding="utf-8")
    rpt_scrna = (ROOT / "results" / "scrna_localization_report.md").read_text(encoding="utf-8")
    rpt_prop = (ROOT.parent / "oxeiptosis-hiri-bioinformatics-proposals_v0.3.md").read_text(encoding="utf-8")

    def has_num(text: str, val: float, decimals: int = 3) -> bool:
        return f"{val:.{decimals}f}" in text

    record("D1 report IRI axis diff", "present" if has_num(rpt_iri, obs_c) else "absent",
           f"{obs_c:.3f}", has_num(rpt_iri, obs_c))
    record("D2 report IRI sample counts", "present" if "23 对 IRI+ 与 17 对 IRI−" in rpt_iri else "absent",
           "23/17", "23 对 IRI+ 与 17 对 IRI−" in rpt_iri)
    record("D3 report axis train delta", "present" if has_num(rpt_axis, float(
        {r["metric"]: r for r in read_tsv("direction_consistency.tsv")}["axis_score"]["mean_post_minus_pre"])) else "absent",
        "match TSV", has_num(rpt_axis, float(
            {r["metric"]: r for r in read_tsv("direction_consistency.tsv")}["axis_score"]["mean_post_minus_pre"])))
    record("D4 report IRF8 delta", "present" if has_num(rpt_irf8, obs_a) else "absent",
           f"{obs_a:.3f}", has_num(rpt_irf8, obs_a))
    record("D5 report GSE10654 interaction", "present" if has_num(rpt_age, obs_b) else "absent",
           f"{obs_b:.3f}", has_num(rpt_age, obs_b))
    record("D6 proposal no stale GSE12720 11/9", "absent" if "11 post / 9 pre" not in rpt_prop else "present",
           "absent", "11 post / 9 pre" not in rpt_prop)
    # derive the detection-limit figures from the authoritative TSV, not hardcoded
    dist_rows = read_tsv("scrna_axis_distribution.tsv")
    all_core_fracs = [float(r["frac_cells_expressing_all_core"]) for r in dist_rows]
    min_all, max_all = min(all_core_fracs), max(all_core_fracs)
    d7_ok = (f"{min_all:.4f}" in rpt_scrna and f"{max_all:.4f}" in rpt_scrna
             and "未检出" in rpt_scrna)
    record("D7 scRNA report detection limit stated", "present" if d7_ok else "absent",
           f"{min_all:.4f}-{max_all:.4f} + stated limit", d7_ok)

    # ---- E. Gene set SHA256 ----------------------------------------------
    gmt = ROOT / "genesets" / "oxeiptosis_axis_human.gmt"
    sha = hashlib.sha256(gmt.read_bytes()).hexdigest()
    sums = (ROOT / "genesets" / "SHA256SUMS").read_text(encoding="utf-8")
    record("E1 GMT SHA256", sha, "listed in SHA256SUMS", sha in sums)

    # ---- F. No math-identity columns in authoritative tables -------------
    dist_fields = list(read_tsv("scrna_axis_distribution.tsv")[0].keys())
    record("F1 no frac_axis_positive_expressing in TSV",
           "absent" if "frac_axis_positive_expressing" not in dist_fields else "present",
           "absent", "frac_axis_positive_expressing" not in dist_fields)

    # ---- write ------------------------------------------------------------
    audit_path = path("audit") / "audit_trail_round2.tsv"
    with audit_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=["check", "observed", "expected", "status", "detail"],
                                delimiter="\t")
        writer.writeheader(); writer.writerows(CHECKS)
    n_pass = sum(c["status"] == "PASS" for c in CHECKS)
    summary = {"n_checks": len(CHECKS), "n_pass": n_pass, "n_fail": len(CHECKS) - n_pass,
               "failures": [c["check"] for c in CHECKS if c["status"] == "FAIL"],
               "audit": str(audit_path)}
    (path("logs") / "round2_audit_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if n_pass == len(CHECKS) else 1


if __name__ == "__main__":
    raise SystemExit(main())
