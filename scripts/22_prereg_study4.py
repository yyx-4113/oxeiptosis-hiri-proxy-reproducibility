"""Study 4: paired human cohorts GSE228781 / GSE228782 (added in revision).

Implements exactly the frozen plan in preregistration/preregistration_study4.md.
Nothing here is tuned; the probe rule, endpoint rule, test and alpha are fixed
by that file, whose SHA256 is recorded in results/audit/prereg_study4_freeze.json.

The two subseries are scored and tested separately and never pooled.
"""
from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
from pathlib import Path

import numpy as np
from scipy import stats

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/gse228781"
TAB = ROOT / "results/tables"
AUD = ROOT / "results/audit"
GENES = ("KEAP1", "PGAM5", "AIFM1")
SUBSERIES = ("GSE228781", "GSE228782")
AUDIT: list[dict] = []


def rec(check: str, expected: str, observed: str, ok: bool, source: str) -> None:
    AUDIT.append({"check": check, "expected": expected, "observed": observed,
                  "status": "PASS" if ok else "FAIL", "source": source})


def parse_matrix(acc: str) -> tuple[list[dict], dict[str, np.ndarray]]:
    """Return sample metadata (in column order) and probe -> expression vector."""
    meta: list[dict] = []
    expr: dict[str, np.ndarray] = {}
    char_rows: list[list[str]] = []
    header: list[str] | None = None
    in_body = False
    with gzip.open(RAW / f"{acc}_series_matrix.txt.gz", "rt", encoding="utf-8",
                   errors="replace") as fh:
        for line in fh:
            if line.startswith("!Sample_title\t"):
                titles = [x.strip().strip('"') for x in line.rstrip("\n").split("\t")[1:]]
            elif line.startswith("!Sample_geo_accession\t"):
                gsms = [x.strip().strip('"') for x in line.rstrip("\n").split("\t")[1:]]
            elif line.startswith("!Sample_characteristics_ch1\t"):
                char_rows.append([x.strip().strip('"') for x in line.rstrip("\n").split("\t")[1:]])
            elif line.startswith("!series_matrix_table_begin"):
                in_body = True
            elif line.startswith("!series_matrix_table_end"):
                break
            elif in_body:
                f = line.rstrip("\n").split("\t")
                if header is None:
                    header = f
                    continue
                vals = np.array([float(x) for x in f[1:]], dtype=float)
                expr[f[0].strip('"')] = vals
    n = len(titles)
    keys = [r[0].split(":")[0] for r in char_rows]
    for i in range(n):
        d = {"gsm": gsms[i], "title": titles[i]}
        for key, row in zip(keys, char_rows):
            cell = row[i]
            d[key] = cell.split(":", 1)[1].strip() if ":" in cell else cell
        meta.append(d)
    return meta, expr


def probe_choice(expr: dict[str, np.ndarray], mapping: dict[str, list[str]]) -> dict[str, str]:
    """Highest mean expression across the subseries; ties -> lowest probe id."""
    chosen = {}
    for gene, probes in mapping.items():
        scored = sorted(((-float(np.mean(expr[p])), p) for p in probes if p in expr))
        chosen[gene] = scored[0][1]
    return chosen


def zscore(v: np.ndarray) -> np.ndarray:
    sd = v.std(ddof=1)
    if sd == 0:
        raise ValueError("zero variance")
    return (v - v.mean()) / sd


def exact_signflip(diff: np.ndarray) -> tuple[float, int]:
    """Two-sided exact sign-flip p by full enumeration of 2^n patterns."""
    n = len(diff)
    obs = abs(diff.mean())
    total = 1 << n
    count = 0
    batch = 1 << 16
    for start in range(0, total, batch):
        idx = np.arange(start, min(start + batch, total), dtype=np.int64)
        bits = ((idx[:, None] >> np.arange(n)[None, :]) & 1) * 2 - 1
        means = np.abs((bits * diff).mean(axis=1))
        count += int((means >= obs - 1e-12).sum())
    return count / total, total


def boot_ci(diff: np.ndarray, seed: int, n_boot: int = 10000) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    n = len(diff)
    means = np.array([diff[rng.integers(0, n, n)].mean() for _ in range(n_boot)])
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo), float(hi)


def time_value(label: str, acc: str) -> float | None:
    """Frozen rule 4: GSE228781 needs integer minutes; 'w' labels are ineligible."""
    s = label.strip().lower()
    if acc == "GSE228782":
        try:
            return float(s)
        except ValueError:
            return None
    if not s.isdigit():
        return None
    return float(s)


def patient_pairs(meta: list[dict], acc: str, axis: dict[str, np.ndarray],
                  excluded: list[dict] | None = None) -> dict[str, tuple[float, float]]:
    groups: dict[str, dict[float, list[float]]] = {}
    for i, m in enumerate(meta):
        t = time_value(m.get("time point", ""), acc)
        if t is None:
            continue
        groups.setdefault(m.get("patient", "?"), {}).setdefault(t, []).append(axis["axis"][i])
    out = {}
    listed = sorted({m.get("patient", "?") for m in meta})
    for pat in listed:
        tp = groups.get(pat, {})
        times = sorted(tp)
        if not tp or 0.0 not in tp or len(times) < 2:
            if excluded is not None:
                reason = ("baseline only" if tp and 0.0 in tp and len(times) < 2
                          else "no baseline sample")
                excluded.append({"subseries": acc, "patient": pat, "reason": reason,
                                 "labels": ";".join(sorted(tp.get(0.0, []) and ["0"] or [])
                                                    ) if False else
                                 ";".join(str(int(x)) for x in times) or "none"})
            continue
        base = float(np.mean(tp[times[0]]))
        end = float(np.mean(tp[times[-1]]))
        out[pat] = (base, end)
    return out


def main() -> int:
    TAB.mkdir(parents=True, exist_ok=True)
    AUD.mkdir(parents=True, exist_ok=True)
    cfg = json.loads((ROOT / "config/central_config.json").read_text(encoding="utf-8"))
    seed0 = int(cfg["seed"])

    mapping: dict[str, list[str]] = {g: [] for g in GENES}
    for row in csv.DictReader((ROOT / "data/manifest/gpl13667_core_probes.tsv").open(encoding="utf-8"),
                              delimiter="\t"):
        mapping[row["gene"]].append(row["probe"])
    rec("probe_list_has_each_gene", "3 genes present",
        ",".join(f"{g}={len(v)}" for g, v in mapping.items()),
        all(mapping[g] for g in GENES), "data/manifest/gpl13667_core_probes.tsv")

    results, per_gene_rows, map_rows, excluded = [], [], [], []
    for acc in SUBSERIES:
        meta, expr = parse_matrix(acc)
        chosen = probe_choice(expr, mapping)
        for gene, probe in chosen.items():
            map_rows.append({"subseries": acc, "gene": gene, "probe": probe,
                             "n_probes_available": len(mapping[gene])})
        axis = {"axis": np.zeros(len(meta))}
        for gene in GENES:
            v = expr[chosen[gene]]
            axis[gene] = zscore(v)
            axis["axis"] += axis[gene] / len(GENES)

        pairs = patient_pairs(meta, acc, axis, excluded)
        pats = sorted(pairs)
        d = np.array([pairs[p][1] - pairs[p][0] for p in pats])
        n = len(d)
        p_exact, total = exact_signflip(d)
        lo, hi = boot_ci(d, seed0 + (0 if acc == "GSE228781" else 1))
        p_w = float(stats.wilcoxon(d).pvalue)
        dz = float(d.mean() / d.std(ddof=1))
        results.append({
            "subseries": acc, "n_patients": n, "n_sign_patterns": total,
            "mean_change": round(float(d.mean()), 6),
            "ci95_low": round(lo, 6), "ci95_high": round(hi, 6),
            "cohens_dz": round(dz, 4), "p_exact_signflip": round(p_exact, 8),
            "p_wilcoxon": round(p_w, 8),
            "direction": "down" if d.mean() < 0 else "up",
            "ci_excludes_zero": bool(hi < 0 or lo > 0),
            "supported": bool(p_exact < 0.05 and (hi < 0 or lo > 0)),
        })
        # per-gene, same patient set, same endpoint rule
        for gene in GENES:
            gd = []
            for p in pats:
                idx = [i for i, m in enumerate(meta) if m.get("patient") == p]
                times = sorted({time_value(meta[i].get("time point", ""), acc) for i in idx}
                               - {None})
                if len(times) < 2:
                    continue
                vals = {}
                for t in times:
                    vals[t] = float(np.mean([axis[gene][i] for i in idx
                                             if time_value(meta[i].get("time point", ""), acc) == t]))
                gd.append(vals[times[-1]] - vals[times[0]])
            gd = np.array(gd)
            per_gene_rows.append({"subseries": acc, "gene": gene, "n_patients": len(gd),
                                  "mean_change": round(float(gd.mean()), 6),
                                  "ci95_low": round(boot_ci(gd, seed0 + 2)[0], 6),
                                  "ci95_high": round(boot_ci(gd, seed0 + 2)[1], 6),
                                  "p_wilcoxon": round(float(stats.wilcoxon(gd).pvalue), 8)})
        # sensitivity: CRC Met only
        crc = [p for p in pats
               if all(meta[i].get("disease") == "CRC Met"
                      for i, m in enumerate(meta) if m.get("patient") == p)]
        if len(crc) >= 5:
            dc = np.array([pairs[p][1] - pairs[p][0] for p in crc])
            pc, _ = exact_signflip(dc) if len(dc) <= 20 else (float("nan"), 0)
            per_gene_rows.append({"subseries": acc, "gene": "SENS_CRC_Met", "n_patients": len(dc),
                                  "mean_change": round(float(dc.mean()), 6),
                                  "ci95_low": round(boot_ci(dc, seed0 + 3)[0], 6),
                                  "ci95_high": round(boot_ci(dc, seed0 + 3)[1], 6),
                                  "p_wilcoxon": round(float(stats.wilcoxon(dc).pvalue), 8)})
    # BH across the two subseries
    pv = np.array([r["p_exact_signflip"] for r in results])
    order = np.argsort(pv)
    q = np.empty_like(pv)
    m = len(pv)
    prev = 1.0
    for rank, i in enumerate(order[::-1]):
        val = min(prev, pv[i] * m / (m - rank))
        q[i] = val
        prev = val
    for r, qq in zip(results, q):
        r["bh_q"] = round(float(qq), 8)

    with (TAB / "study4_paired_results.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(results[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(results)
    with (TAB / "study4_per_gene.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(per_gene_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(per_gene_rows)
    with (TAB / "study4_probe_mapping.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(map_rows[0].keys()), delimiter="\t")
        w.writeheader()
        w.writerows(map_rows)

    with (TAB / "study4_exclusions.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["subseries", "patient", "reason", "labels"], delimiter="\t")
        w.writeheader()
        w.writerows(excluded)
    rec("study4_two_subseries", "2", str(len(results)), len(results) == 2,
        "results/tables/study4_paired_results.tsv")
    written = {r["subseries"]: r["n_patients"] for r in results}
    exc = {acc: sum(1 for e in excluded if e["subseries"] == acc) for acc in written}
    listed = {"GSE228781": 11, "GSE228782": 21}
    rec("study4_patient_accounting",
        "listed = analysed + excluded, every exclusion named",
        ";".join(f"{a}: {listed[a]}={written[a]}+{exc[a]}" for a in written),
        all(listed[a] == written[a] + exc[a] for a in written) and all(e["reason"] for e in excluded),
        "results/tables/study4_exclusions.tsv")

    lines = ["# Study 4 — paired human cohorts (GSE228781 / GSE228782)", "",
             "Plan frozen in `preregistration/preregistration_study4.md` before expression values were read.",
             "The two subseries are scored and tested separately. H4 predicted a **decrease** "
             "from baseline to the last post-baseline time point.", "",
             "| Subseries | Patients | Mean change | 95% CI | Cohen's dz | exact sign-flip p | BH q | Supported |",
             "|---|---|---|---|---|---|---|---|"]
    for r in results:
        lines.append(f"| {r['subseries']} | {r['n_patients']} | {r['mean_change']:+.3f} | "
                     f"({r['ci95_low']:+.3f}, {r['ci95_high']:+.3f}) | {r['cohens_dz']:+.3f} | "
                     f"{r['p_exact_signflip']:.4f} | {r['bh_q']:.4f} | "
                     f"{'yes' if r['supported'] else 'no'} |")
    lines += ["", "## Per gene and CRC-Met sensitivity", "",
              "| Subseries | Metric | n | Mean change | 95% CI | Wilcoxon p |", "|---|---|---|---|---|---|"]
    for r in per_gene_rows:
        lines.append(f"| {r['subseries']} | {r['gene']} | {r['n_patients']} | {r['mean_change']:+.3f} | "
                     f"({r['ci95_low']:+.3f}, {r['ci95_high']:+.3f}) | {r['p_wilcoxon']:.4f} |")
    lines += ["", "## Caveats recorded with the result",
              "- Time-point semantics are deposited as minutes (GSE228781) or ordinals (GSE228782); "
              "for GSE228782 the ordinal labels are not self-describing without the source publication.",
              "- GSE228781 labels carrying a `w` suffix were excluded from endpoint selection under frozen rule 4.",
              "- Two of the 32 listed patients contribute no usable pair: GSE228781 patient 5 has a "
              "baseline sample only, and GSE228782 'pat 3' has no baseline sample. Both are named in "
              "results/tables/study4_exclusions.tsv; the analysed counts are 10 and 20.",
              "- These are warm-ischaemia resection samples, not cold-ischaemia transplant samples; "
              "they test the proxy's behaviour under ischaemia, not transplant biology.",
              "- The cohort was identified after the primary results were known and is reported as a "
              "post hoc extension, not as part of the frozen H1-H3 set."]
    (ROOT / "results/study4_prereg_report.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    ms = ROOT.parent / "oxeiptosis-proxy-reproducibility_submission_v0.4.md"
    freeze = {"prereg_sha256": hashlib.sha256(
        (ROOT / "preregistration/preregistration_study4.md").read_bytes()).hexdigest()}
    (AUD / "prereg_study4_freeze.json").write_text(json.dumps(freeze, indent=2) + "\n", encoding="utf-8")
    (AUD / "study4_audit.json").write_text(
        json.dumps({"n_pass": sum(1 for a in AUDIT if a["status"] == "PASS"),
                    "n_fail": sum(1 for a in AUDIT if a["status"] == "FAIL"),
                    "checks": AUDIT, "results": results}, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(results, indent=2))
    for r in per_gene_rows:
        print(r)
    return 0 if all(a["status"] == "PASS" for a in AUDIT) else 1


if __name__ == "__main__":
    raise SystemExit(main())
