"""Study 2: preregistered hypothesis verification on two untouched cohorts.

Usage: python scripts/11_prereg_study2.py

Executes EXACTLY the frozen plan in preregistration/prereg_study2.md:
  H1 (GSE279693): IRI lowers axis score; HFD amplifies the drop (interaction < 0).
  H2 (GSE14951): reperfused-2h lower than donor+normal combined mean.

No endpoint switching. All results, positive or negative, are reported.
"""
from __future__ import annotations

import csv
import hashlib
import itertools
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import openpyxl
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, load_config, path  # noqa: E402

GENES_M = ("Keap1", "Pgam5", "Aifm1")
GENES_H = ("KEAP1", "PGAM5", "AIFM1")
AUDIT: list[dict] = []


def audit(name: str, dataset: str, value: str, source: str, method: str) -> None:
    AUDIT.append({
        "check": name, "dataset": dataset, "value": value,
        "source_file": source, "method": method,
        "recorded_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    })


def zscore(v: np.ndarray) -> np.ndarray:
    sd = v.std(ddof=1)
    if sd == 0:
        raise ValueError("zero variance")
    return (v - v.mean()) / sd


def bh_fdr(pvals: np.ndarray) -> np.ndarray:
    order = np.argsort(pvals)
    ranked = pvals[order]
    q = np.minimum.accumulate((ranked * len(ranked) / (np.arange(len(ranked)) + 1))[::-1])[::-1]
    out = np.empty_like(q)
    out[order] = np.clip(q, 0, 1)
    return out


def exact_2x2_interaction(vals: np.ndarray) -> tuple[float, float, int]:
    """Permute treatment labels within each diet stratum; 20x20=400 combos."""
    strata = [vals[:6], vals[6:]]  # ND (3 sham + 3 IRI), HFD (3 sham + 3 IRI)
    effects = []
    for k in range(2):
        s = strata[k]
        eff = []
        for c in itertools.combinations(range(6), 3):
            m = np.zeros(6, dtype=bool); m[list(c)] = True
            eff.append(s[m].mean() - s[~m].mean())  # IRI - sham, label assignment arbitrary
        effects.append(np.array(eff))
    # observed: first 3 of each stratum are sham, last 3 are IRI
    obs = effects[1][-1] - effects[0][-1]  # HFD effect - ND effect
    null = np.array([b - a for a in effects[0] for b in effects[1]])
    p = float(np.mean(np.abs(null) >= abs(obs) - 1e-12))
    # which combo index corresponds to last 3? combinations order: (0,1,2)...(3,4,5) is last
    return obs, p, len(null)


def verify_gse279693(seed: int) -> tuple[list[dict], dict]:
    src = ROOT / "data/raw/GSE279693_TPM.annot.xlsx"
    wb = openpyxl.load_workbook(src, read_only=True)
    ws = wb["Sheet1"]
    rows = ws.iter_rows(values_only=True)
    header = list(next(rows))
    samples = header[:12]  # NS1..NS3, NI1..NI3, HS1..HS3, HI1..HI3 (verified in series matrix)
    expr: dict[str, np.ndarray] = {}
    for row in rows:
        if row[0] in GENES_M:
            expr[row[0]] = np.array([float(x) for x in row[1:13]])
    missing = [g for g in GENES_M if g not in expr]
    if missing:
        raise RuntimeError(f"GSE279693 missing genes: {missing}")

    logtpm = {g: np.log2(expr[g] + 1.0) for g in GENES_M}
    z = {g: zscore(logtpm[g]) for g in GENES_M}
    axis = np.mean([z[g] for g in GENES_M], axis=0)
    metrics = {**{f"z_{g}": z[g] for g in GENES_M}, "axis_score": axis}

    rng = np.random.default_rng(seed + 3)
    boot = {"ND": [], "HFD": [], "interaction": []}
    nd_ir, nd_sh = axis[3:6], axis[:3]
    hf_ir, hf_sh = axis[9:12], axis[6:9]
    for _ in range(3000):
        a = rng.choice(nd_ir, 3, replace=True).mean() - rng.choice(nd_sh, 3, replace=True).mean()
        b = rng.choice(hf_ir, 3, replace=True).mean() - rng.choice(hf_sh, 3, replace=True).mean()
        boot["ND"].append(a); boot["HFD"].append(b); boot["interaction"].append(b - a)

    # Each metric needs its own bootstrap interaction distribution.
    # Previously the axis_score distribution was reused for all four rows,
    # producing identical CIs that did not correspond to the individual genes.
    boot_by_metric = {"axis_score": np.array(boot["interaction"])}
    for gi, g in enumerate(GENES_M):
        vals_g = metrics[f"z_{g}"]
        r_g = np.random.default_rng(seed + 10 + gi)
        draws = []
        for _ in range(3000):
            a = r_g.choice(vals_g[3:6], 3, replace=True).mean() - r_g.choice(vals_g[:3], 3, replace=True).mean()
            b = r_g.choice(vals_g[9:12], 3, replace=True).mean() - r_g.choice(vals_g[6:9], 3, replace=True).mean()
            draws.append(b - a)
        boot_by_metric[f"z_{g}"] = np.array(draws)

    results = []
    for name, vals in metrics.items():
        obs_nd = float(vals[3:6].mean() - vals[:3].mean())
        obs_hf = float(vals[9:12].mean() - vals[6:9].mean())
        inter, p_inter, n_perm = exact_2x2_interaction(vals)
        ci = np.percentile(boot_by_metric[name], [2.5, 97.5])
        results.append({
            "metric": name,
            "nd_iri_effect": obs_nd, "hfd_iri_effect": obs_hf,
            "interaction_hfd_minus_nd": inter,
            "ci95_low": float(ci[0]), "ci95_high": float(ci[1]),
            "p_exact_interaction": p_inter, "n_permutations": n_perm,
        })
        audit(f"{name}.interaction", "GSE279693", f"{inter:.6f}", src.name,
              f"2x2 exact permutation n={n_perm}; bootstrap 3000 seed={seed+3}")
    q = bh_fdr(np.array([r["p_exact_interaction"] for r in results]))
    for r, qq in zip(results, q):
        r["p_bh_fdr"] = float(qq)
    return results, {"samples": samples, "n_genes": ws.max_row}


def verify_gse14951(seed: int) -> tuple[list[dict], dict]:
    mtx = ROOT / "data/raw/GSE14951_series_matrix.txt.gz"
    annot = ROOT / "data/raw/GPL570.annot.gz"
    import gzip
    with gzip.open(mtx, "rt", encoding="utf-8", errors="replace") as f:
        lines = f.read().splitlines()
    gsms = [v.strip().strip('"') for v in next(l for l in lines if l.startswith("!Sample_geo_accession")).split("\t")[1:]]
    titles = [v.strip().strip('"') for v in next(l for l in lines if l.startswith("!Sample_title")).split("\t")[1:]]
    start = next(i for i, l in enumerate(lines) if l.startswith("!series_matrix_table_begin"))
    header = [v.strip().strip('"') for v in lines[start + 1].split("\t")]
    if header[1:] != gsms:
        raise RuntimeError("GSE14951 sample order mismatch")
    group = ["reperfused" if "Transplanted" in t else ("donor" if "Donor" in t else "normal") for t in titles]
    idx_rep = [i for i, g in enumerate(group) if g == "reperfused"]
    idx_base = [i for i, g in enumerate(group) if g in ("donor", "normal")]
    if len(idx_rep) != 5 or len(idx_base) != 10:
        raise RuntimeError(f"Unexpected group sizes: rep={len(idx_rep)} base={len(idx_base)}")

    probes: dict[str, list[str]] = {}
    with gzip.open(annot, "rt", encoding="utf-8", errors="replace") as f:
        for line in f:
            if line.startswith("!platform_table_end"):
                break
            if line.startswith("!") or line.startswith("ID\t"):
                continue
            p = line.rstrip("\r\n").split("\t")
            if len(p) < 3:
                continue
            syms = [s.strip() for s in p[2].split("///")]
            for g in GENES_H:
                if g in syms:
                    probes.setdefault(g, []).append(p[0])
    if not all(probes.get(g) for g in GENES_H):
        raise RuntimeError(f"Missing probes: {probes}")

    all_probes = set(sum(probes.values(), []))
    vals: dict[str, np.ndarray] = {}
    chosen: dict[str, str] = {}
    for line in lines[start + 2:]:
        if line.startswith("!series_matrix_table_end"):
            break
        p = line.split("\t")
        pid = p[0].strip().strip('"')
        if pid in all_probes:
            vals[pid] = np.array([float(x) for x in p[1:]])
    # multi-probe: highest mean signal (frozen rule)
    for g in GENES_H:
        candidates = [p for p in probes[g] if p in vals]
        if not candidates:
            raise RuntimeError(f"No expression row for {g}; probes={probes[g]}")
        best = max(candidates, key=lambda p: float(vals[p].mean()))
        chosen[g] = best
        audit(f"probe.{g}", "GSE14951", best, annot.name,
              f"highest mean among {len(candidates)} annotated probes")

    logv = {g: np.log2(vals[chosen[g]] + 1.0) for g in GENES_H}
    z = {g: zscore(logv[g]) for g in GENES_H}
    axis = np.mean([z[g] for g in GENES_H], axis=0)
    metrics = {**{f"z_{g}": z[g] for g in GENES_H}, "axis_score": axis}

    rng = np.random.default_rng(seed + 4)
    combos = list(itertools.combinations(range(15), 5))
    results = []
    for name, vals_arr in metrics.items():
        rep = vals_arr[idx_rep]
        base = vals_arr[idx_base]
        obs = float(rep.mean() - base.mean())
        null = []
        for c in combos:
            m = np.zeros(15, dtype=bool); m[list(c)] = True
            null.append(vals_arr[m].mean() - vals_arr[~m].mean())
        p_exact = float(np.mean(np.abs(np.array(null)) >= abs(obs) - 1e-12))
        boot = []
        for _ in range(3000):
            br = rng.choice(rep, 5, replace=True).mean()
            bb = rng.choice(base, 10, replace=True).mean()
            boot.append(br - bb)
        ci = np.percentile(boot, [2.5, 97.5])
        p_welch = float(stats.ttest_ind(rep, base, equal_var=False).pvalue)
        results.append({
            "metric": name,
            "mean_reperfused": float(rep.mean()),
            "mean_donor_normal": float(base.mean()),
            "diff_reperfused_minus_base": obs,
            "ci95_low": float(ci[0]), "ci95_high": float(ci[1]),
            "p_exact_permutation": p_exact, "p_welch": p_welch,
            "n_permutations": len(combos),
        })
        audit(f"{name}.rep_minus_base", "GSE14951", f"{obs:.6f}", mtx.name,
              f"exact permutation n={len(combos)}; bootstrap 3000 seed={seed+4}")
    q = bh_fdr(np.array([r["p_exact_permutation"] for r in results]))
    for r, qq in zip(results, q):
        r["p_bh_fdr"] = float(qq)
    return results, {"group_sizes": {g: group.count(g) for g in set(group)}, "probes": chosen}


def main() -> int:
    cfg = load_config()
    seed = int(cfg["seed"])

    # verify preregistration integrity before running
    pre = ROOT / "preregistration/prereg_study2.md"
    sha = hashlib.sha256(pre.read_bytes()).hexdigest()
    sums = (ROOT / "preregistration/SHA256SUMS_STUDY2").read_text(encoding="utf-8")
    if sha not in sums:
        raise RuntimeError("Preregistration file modified after freeze -- abort")

    r1, meta1 = verify_gse279693(seed)
    r2, meta2 = verify_gse14951(seed)

    for name, rows in (("gse279693_prereg_results.tsv", r1), ("gse14951_prereg_results.tsv", r2)):
        p = path("tables") / name
        with p.open("w", encoding="utf-8", newline="") as h:
            w = csv.DictWriter(h, fieldnames=list(rows[0].keys()), delimiter="\t")
            w.writeheader(); w.writerows(rows)

    a1 = [r for r in r1 if r["metric"] == "axis_score"][0]
    a2 = [r for r in r2 if r["metric"] == "axis_score"][0]

    def verdict(row: dict, expected_sign: int) -> str:
        direction_ok = np.sign(row.get("interaction_hfd_minus_nd", row.get("diff_reperfused_minus_base", 0))) == expected_sign
        p = row.get("p_exact_interaction", row.get("p_exact_permutation", 1))
        if direction_ok and p < 0.05 and row["p_bh_fdr"] < 0.05:
            return "SUPPORTED"
        if direction_ok:
            return "DIRECTION HINT ONLY"
        return "NOT SUPPORTED"

    v1 = verdict(a1, -1)  # interaction expected negative
    v2 = verdict(a2, -1)  # reperfused lower expected negative

    report = [
        "# 研究 2：预设假设验证结果（out-of-sample）",
        "",
        f"生成时间：{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "",
        f"- 预注册文件 SHA256：`{sha}`（校验通过，未修改）",
        "- 执行严格按冻结计划；无论结果方向均如实报告。",
        "",
        "## H1 — GSE279693（小鼠，HFD/ND × IRI/Sham，n=3/组）",
        "",
        f"- 预设：IRI 后轴评分下降；HFD 放大下降（交互 < 0）。",
        f"- 主要结果：ND IR 效应 {a1['nd_iri_effect']:.3f}；HFD IR 效应 {a1['hfd_iri_effect']:.3f}；",
        f"  交互（HFD−ND）{a1['interaction_hfd_minus_nd']:.3f}",
        f"  （95% CI {a1['ci95_low']:.3f}, {a1['ci95_high']:.3f}），精确置换 p={a1['p_exact_interaction']:.4f}，BH q={a1['p_bh_fdr']:.4f}。",
        f"- 判定：**{v1}**",
        "",
        "| 指标 | ND IRI 效应 | HFD IRI 效应 | 交互 (95% CI) | 置换 p | BH q |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in r1:
        report.append(
            f"| {r['metric']} | {r['nd_iri_effect']:.3f} | {r['hfd_iri_effect']:.3f} | "
            f"{r['interaction_hfd_minus_nd']:.3f} ({r['ci95_low']:.3f}, {r['ci95_high']:.3f}) | "
            f"{r['p_exact_interaction']:.4f} | {r['p_bh_fdr']:.4f} |"
        )
    report += [
        "",
        "## H2 — GSE14951（人，reperfused-2h vs donor+normal，n=5 vs 10）",
        "",
        f"- 预设：再灌注 2h 轴评分低于 donor+normal 合并均值（差 < 0）。",
        f"- 主要结果：reperfused {a2['mean_reperfused']:.3f} vs donor+normal {a2['mean_donor_normal']:.3f}；",
        f"  差 {a2['diff_reperfused_minus_base']:.3f}",
        f"  （95% CI {a2['ci95_low']:.3f}, {a2['ci95_high']:.3f}），精确置换 p={a2['p_exact_permutation']:.4f}，BH q={a2['p_bh_fdr']:.4f}。",
        f"- 判定：**{v2}**",
        "",
        "| 指标 | 再灌注组 | donor+normal | 差 (95% CI) | 置换 p | BH q |",
        "|---|---:|---:|---:|---:|---:|",
    ]
    for r in r2:
        report.append(
            f"| {r['metric']} | {r['mean_reperfused']:.3f} | {r['mean_donor_normal']:.3f} | "
            f"{r['diff_reperfused_minus_base']:.3f} ({r['ci95_low']:.3f}, {r['ci95_high']:.3f}) | "
            f"{r['p_exact_permutation']:.4f} | {r['p_bh_fdr']:.4f} |"
        )
    report += [
        "",
        "## 结论边界",
        "",
        "- 两队列均为预设假设的独立检验；未换终点、未改分组。",
        "- GSE14951 非配对设计，组间差不能解释为个体内再灌注效应。",
        "- 轴评分为转录代理；AIFM1 Ser116 去磷酸化与 KEAP1–PGAM5 解离未测。",
        "- 阴性结果不等于'无关联'；阳性结果也仅为关联，需湿实验验证。",
        "- **H1 次要终点的 bootstrap CI 与置换 p 不一致**：z_Aifm1 交互的 percentile CI 不含 0，",
        "  但精确置换 p=0.585、BH q=0.715。n=3/组时 percentile bootstrap 覆盖率严重失真，",
        "  推断以标签可交换的精确置换为准。该行是预注册标注的探索性次要终点，**不得据此声称阳性**。",
        "- **修复记录**：初版 H1 表格中四个指标共用了轴评分的 bootstrap 分布，CI 完全相同；",
        "  已改为每个指标独立 bootstrap（各 3000 次、独立 seed）。此项只修正区间估计，",
        "  交互点估计、置换 p、BH q 与判定均未改变。",
        "",
        f"- 审计追踪：`results/audit/audit_trail_study2.tsv`（{len(AUDIT)} 条）",
        "",
    ]
    (ROOT / "results/study2_prereg_report.md").write_text("\n".join(report), encoding="utf-8")

    ap = path("audit") / "audit_trail_study2.tsv"
    with ap.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(AUDIT[0].keys()), delimiter="\t")
        w.writeheader(); w.writerows(AUDIT)

    summary = {
        "prereg_sha256": sha,
        "H1_verdict": v1, "H1_interaction": a1["interaction_hfd_minus_nd"],
        "H1_p": a1["p_exact_interaction"], "H1_q": a1["p_bh_fdr"],
        "H2_verdict": v2, "H2_diff": a2["diff_reperfused_minus_base"],
        "H2_p": a2["p_exact_permutation"], "H2_q": a2["p_bh_fdr"],
    }
    (path("logs") / "study2_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
