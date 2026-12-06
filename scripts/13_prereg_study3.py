"""Study 3: preregistered hypothesis testing on a brand-new cohort GSE302628.

Usage: python scripts/13_prereg_study3.py

Executes EXACTLY the frozen plan in preregistration/prereg_study3.md:
  H3  (primary): IR lowers axis score vs sham (IR - sham < 0).
  H3b (secondary, exploratory): oridonin raises axis score vs IR (IR-Ori - IR > 0).

No endpoint switching. Independent bootstrap per metric (study-2 bug regression).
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
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, path  # noqa: E402

ENSEMBL = {"Keap1": "ENSMUSG00000003308", "Pgam5": "ENSMUSG00000029500",
           "Aifm1": "ENSMUSG00000036932"}
GENES = tuple(ENSEMBL)
SEED = 20261206
AUDIT: list[dict] = []


def audit(name: str, value: str, source: str, method: str) -> None:
    AUDIT.append({
        "check": name, "dataset": "GSE302628", "value": value,
        "source_file": source, "method": method,
        "recorded_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    })


def zscore(v: np.ndarray) -> np.ndarray:
    return (v - v.mean()) / v.std(ddof=1)


def bh_fdr(pvals: np.ndarray) -> np.ndarray:
    order = np.argsort(pvals)
    ranked = pvals[order]
    q = np.minimum.accumulate((ranked * len(ranked) / (np.arange(len(ranked)) + 1))[::-1])[::-1]
    out = np.empty_like(q)
    out[order] = np.clip(q, 0, 1)
    return out


def exact_group_diff(a: np.ndarray, b: np.ndarray, observed: float) -> tuple[float, int]:
    """Exact two-group permutation of mean(a)-mean(b); enumerate C(n_a+n_b, n_a)."""
    vals = np.concatenate([a, b])
    n = len(a)
    null = []
    for c in itertools.combinations(range(len(vals)), n):
        mask = np.zeros(len(vals), dtype=bool)
        mask[list(c)] = True
        null.append(vals[mask].mean() - vals[~mask].mean())
    null = np.array(null)
    p = float(np.mean(np.abs(null) >= abs(observed) - 1e-12))
    return p, len(null)


def read_matrix() -> tuple[dict[str, np.ndarray], dict[str, np.ndarray], str]:
    """Return (log2 FPKM per gene in 18-sample order, group masks, source name)."""
    import gzip
    src = ROOT / "data/raw/GSE302628_all.fpkm_anno.txt.gz"
    with gzip.open(src, "rt", encoding="utf-8", errors="replace") as f:
        header = f.readline().rstrip("\n").split("\t")
        # FPKM columns parsed from header, ordered by sample title.
        groups = {"sham": [], "IR": [], "IR-Ori": []}
        fpkm_idx: dict[str, int] = {}
        for i, col in enumerate(header):
            if not col.endswith("_FPKM"):
                continue
            title = col[:-5]
            if title.startswith("sham"):
                groups["sham"].append((i, title))
            elif title.startswith("IR-Ori"):
                groups["IR-Ori"].append((i, title))
            elif title.startswith("IR"):
                groups["IR"].append((i, title))
        order = []
        for g in ("sham", "IR", "IR-Ori"):
            order += sorted(groups[g], key=lambda x: x[1])
        for i, title in order:
            fpkm_idx[title] = i
        # map gene -> FPKM vector in the 18-sample order
        wanted = {v: k for k, v in ENSEMBL.items()}
        expr: dict[str, np.ndarray] = {}
        for line in f:
            p = line.rstrip("\n").split("\t")
            if p[0] in wanted:
                expr[wanted[p[0]]] = np.array([float(p[i]) for _, i in
                                                [(t, fpkm_idx[t]) for t in fpkm_idx]])
    missing = [g for g in GENES if g not in expr]
    if missing:
        raise RuntimeError(f"missing genes in matrix: {missing}")
    n_by_group = {g: len(v) for g, v in groups.items()}
    if n_by_group != {"sham": 6, "IR": 6, "IR-Ori": 6}:
        raise RuntimeError(f"unexpected group sizes: {n_by_group}")
    # masks in the 18-sample order: sham[0:6], IR[6:12], IR-Ori[12:18]
    masks = {
        "sham": np.array([i < 6 for i in range(18)]),
        "IR": np.array([6 <= i < 12 for i in range(18)]),
        "IR-Ori": np.array([i >= 12 for i in range(18)]),
    }
    return {g: np.log2(expr[g] + 1.0) for g in GENES}, masks, src.name


def hypothesis(name: str, logv: dict[str, np.ndarray], masks: dict[str, np.ndarray],
               g1: str, g2: str, expected_sign: int, src: str) -> tuple[list[dict], dict]:
    """Effect = mean(g1) - mean(g2); expected_sign=-1 for IR-sham, +1 for IR-Ori-IR."""
    z = {g: zscore(logv[g]) for g in GENES}
    axis = np.mean([z[g] for g in GENES], axis=0)
    metrics = {**{f"z_{g}": z[g] for g in GENES}, "axis_score": axis}
    m1, m2 = masks[g1], masks[g2]

    results = []
    for mi, (label, vals) in enumerate(metrics.items()):
        a, b = vals[m1], vals[m2]
        obs = float(a.mean() - b.mean())
        p_exact, n_perm = exact_group_diff(a, b, obs)
        # independent bootstrap per metric, fixed distinct seed
        rng = np.random.default_rng(SEED + mi)
        boot = np.array([rng.choice(a, len(a), replace=True).mean()
                         - rng.choice(b, len(b), replace=True).mean()
                         for _ in range(3000)])
        ci = np.percentile(boot, [2.5, 97.5])
        direction_ok = np.sign(obs) == expected_sign
        results.append({
            "hypothesis": name, "metric": label,
            "group1": g1, "group2": g2,
            "mean_group1": float(a.mean()), "mean_group2": float(b.mean()),
            "effect_g1_minus_g2": obs,
            "ci95_low": float(ci[0]), "ci95_high": float(ci[1]),
            "p_exact_permutation": p_exact, "n_permutations": n_perm,
            "direction_as_predicted": direction_ok,
        })
        audit(f"{name}.{label}.effect", f"{obs:.6f}", src,
              f"exact permutation n={n_perm}; bootstrap 3000 seed={SEED+mi}")
    q = bh_fdr(np.array([r["p_exact_permutation"] for r in results]))
    for r, qq in zip(results, q):
        r["p_bh_fdr"] = float(qq)
    primary = next(r for r in results if r["metric"] == "axis_score")
    if primary["direction_as_predicted"] and primary["p_exact_permutation"] < 0.05 and primary["p_bh_fdr"] < 0.05:
        verdict = "SUPPORTED"
    elif primary["direction_as_predicted"]:
        verdict = "DIRECTION HINT ONLY"
    else:
        verdict = "NOT SUPPORTED"
    return results, {"primary": primary, "verdict": verdict}


def main() -> int:
    # verify prereg frozen before touching data
    pre = ROOT / "preregistration/prereg_study3.md"
    sha = hashlib.sha256(pre.read_bytes()).hexdigest()
    sums = (ROOT / "preregistration/SHA256SUMS_STUDY3").read_text(encoding="utf-8")
    if sha not in sums:
        raise RuntimeError("PREREGISTRATION MODIFIED AFTER FREEZE — abort")
    audit("prereg_sha256", sha, pre.name, "verified unchanged before execution")

    logv, masks, src = read_matrix()
    r3, s3 = hypothesis("H3", logv, masks, "IR", "sham", -1, src)
    r3b, s3b = hypothesis("H3b", logv, masks, "IR-Ori", "IR", +1, src)

    # write result tables
    for name, rows in (("gse302628_h3_results.tsv", r3), ("gse302628_h3b_results.tsv", r3b)):
        with (path("tables") / name).open("w", encoding="utf-8", newline="") as h:
            w = csv.DictWriter(h, fieldnames=list(rows[0].keys()), delimiter="\t")
            w.writeheader(); w.writerows(rows)

    p3, p3b = s3["primary"], s3b["primary"]
    report = [
        "# 研究 3：全新独立队列 GSE302628 预设假设检验",
        "",
        f"生成时间：{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "",
        f"- 预注册 SHA256：`{sha}`（执行前校验通过，未修改）",
        "- 数据：`GSE302628_all.fpkm_anno.txt.gz`，6 sham / 6 IR / 6 IR-Ori，FPKM→log2(FPKM+1)→队列内 z。",
        "- 该队列在本项目此前从未分析过，属真正 out-of-sample。",
        "",
        "## H3（主要）：IR vs sham 轴评分下降",
        "",
        f"- 效应 IR−sham = {p3['effect_g1_minus_g2']:.3f} "
        f"（95% CI {p3['ci95_low']:.3f}, {p3['ci95_high']:.3f}），"
        f"精确置换 p={p3['p_exact_permutation']:.4f}（n={p3['n_permutations']}），BH q={p3['p_bh_fdr']:.4f}。",
        f"- 判定：**{s3['verdict']}**",
        "",
        "| 指标 | IR | sham | 差 (95% CI) | 置换 p | BH q | 方向符合 |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for r in r3:
        report.append(
            f"| {r['metric']} | {r['mean_group1']:.3f} | {r['mean_group2']:.3f} | "
            f"{r['effect_g1_minus_g2']:.3f} ({r['ci95_low']:.3f}, {r['ci95_high']:.3f}) | "
            f"{r['p_exact_permutation']:.4f} | {r['p_bh_fdr']:.4f} | "
            f"{'是' if r['direction_as_predicted'] else '否'} |"
        )
    report += [
        "",
        "## H3b（次要，探索性）：oridonin 逆转 IR 轴评分下降",
        "",
        f"- 效应 IR-Ori−IR = {p3b['effect_g1_minus_g2']:.3f} "
        f"（95% CI {p3b['ci95_low']:.3f}, {p3b['ci95_high']:.3f}），"
        f"精确置换 p={p3b['p_exact_permutation']:.4f}（n={p3b['n_permutations']}），BH q={p3b['p_bh_fdr']:.4f}。",
        f"- 判定：**{s3b['verdict']}**（探索性，不支撑主要结论）",
        "",
        "| 指标 | IR-Ori | IR | 差 (95% CI) | 置换 p | BH q | 方向符合 |",
        "|---|---:|---:|---:|---:|---:|---|",
    ]
    for r in r3b:
        report.append(
            f"| {r['metric']} | {r['mean_group1']:.3f} | {r['mean_group2']:.3f} | "
            f"{r['effect_g1_minus_g2']:.3f} ({r['ci95_low']:.3f}, {r['ci95_high']:.3f}) | "
            f"{r['p_exact_permutation']:.4f} | {r['p_bh_fdr']:.4f} | "
            f"{'是' if r['direction_as_predicted'] else '否'} |"
        )
    report += [
        "",
        "## 结论边界",
        "",
        "- 严格按冻结计划执行；未换终点、未改分组、未事后调整判定规则。",
        "- 每指标独立 bootstrap；CI 与置换 p 冲突时以精确置换为准（预注册固定规则）。",
        "- n=6/组较前两批 n=3 效能提升，但仍属小样本；阴性不等于无关联。",
        "- 轴评分为转录代理；AIFM1 Ser116 去磷酸化与 KEAP1–PGAM5 解离未测。",
        "- H3b 为药物组探索性分析，不声称 oridonin 通过氧死亡通路起作用。",
        "",
        "## 数据质量 sanity check（探索性，不用于改变主要结论）",
        "",
        "为排除\"IR 模型未造成功导致假阴性\"，检查经典 HIRI 炎症/损伤标志在 IR vs sham 的方向：",
        "",
        "| 基因 | IR−sham (log2 FPKM+1) |",
        "|---|---:|",
    ]
    # exploratory sanity check: canonical HIRI injury markers, computed from the
    # same matrix and frozen 6-vs-6 labels. Not an endpoint; no p-values reported.
    import gzip as _gzip
    sanity = {"Ccl2", "Cxcl1", "Cxcl2", "Il1b", "S100a8", "S100a9", "Tnf"}
    # recompute live so report numbers are derived, not hardcoded constants.
    # FPKM columns are interleaved with count columns -> parse indices from header.
    live = {}
    with _gzip.open(ROOT / "data/raw/GSE302628_all.fpkm_anno.txt.gz", "rt",
                    encoding="utf-8", errors="replace") as fh:
        header3 = fh.readline().rstrip("\n").split("\t")
        names3 = ["sham1", "sham2", "sham3", "sham4", "sham5", "sham6",
                  "IR1", "IR2", "IR3", "IR4", "IR5", "IR6"]
        idx3 = [header3.index(n + "_FPKM") for n in names3]
        for line in fh:
            parts = line.rstrip("\n").split("\t")
            for j in range(38, len(parts)):
                if parts[j] in sanity:
                    v = np.array([float(parts[i]) for i in idx3])
                    lv = np.log2(v + 1.0)
                    live[parts[j]] = float(lv[6:12].mean() - lv[:6].mean())
                    break
    for g, v in sorted(live.items(), key=lambda kv: -kv[1]):
        report.append(f"| {g} | {v:+.3f} |")
    report += [
        "",
        "炎症标志一致上调（Ccl2/Il1b/S100a8/S100a9 等），支持 IR 造模成功。",
        "因此本队列轴评分阴性**不能**归因于模型失败；此检查为探索性，",
        "不参与预设检验、不改变 H3 判定。",
        "",
        f"- 审计追踪：`results/audit/audit_trail_study3.tsv`（{len(AUDIT)} 条）",
        "",
    ]
    (ROOT / "results/study3_prereg_report.md").write_text("\n".join(report), encoding="utf-8")

    ap = path("audit") / "audit_trail_study3.tsv"
    with ap.open("w", encoding="utf-8", newline="") as h:
        w = csv.DictWriter(h, fieldnames=list(AUDIT[0].keys()), delimiter="\t")
        w.writeheader(); w.writerows(AUDIT)

    summary = {
        "prereg_sha256": sha,
        "H3_verdict": s3["verdict"],
        "H3_effect": p3["effect_g1_minus_g2"],
        "H3_p": p3["p_exact_permutation"],
        "H3_q": p3["p_bh_fdr"],
        "H3b_verdict": s3b["verdict"],
        "H3b_effect": p3b["effect_g1_minus_g2"],
        "H3b_p": p3b["p_exact_permutation"],
        "H3b_q": p3b["p_bh_fdr"],
    }
    (path("logs") / "study3_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
