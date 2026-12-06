"""Step 9 (KANBAN #12): does the oxeiptosis axis track IRI severity?

Usage: python scripts/09_iri_stratification.py

GSE151648 has 40 paired Pre/Post patients; 23 IRI+ and 17 IRI- by GEO
submitter annotation. We compare the paired Post-Pre axis change between the
two severity groups. Bootstrap CI for the between-group difference, Monte
Carlo permutation p (label exchangeability), and BH-FDR across 5 metrics.

NOTE: C(40,23) ~ 8.9e10 label assignments cannot be enumerated exactly.
We use a fixed-seed Monte Carlo permutation (default 20000 draws) and report
the Monte Carlo standard error. This is a sampling-based p, not exact.
"""

from __future__ import annotations

import csv
import itertools
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, load_config, path  # noqa: E402

GENES = ("KEAP1", "PGAM5", "AIFM1")
METRICS = [f"z_{g}" for g in GENES] + ["axis_score", "directional_proxy"]
AUDIT: list[dict] = []


def audit(metric: str, value: str, source: str, method: str) -> None:
    AUDIT.append({
        "metric": metric, "dataset": "GSE151648", "value": value,
        "source_file": source, "method": method,
        "recorded_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    })


def main() -> int:
    cfg = load_config()
    seed = int(cfg["seed"])
    boot_n = int(cfg["analysis"]["bootstrap_n"])

    scores_path = path("tables") / "axis_scores_train.tsv"
    with scores_path.open("r", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))
    chars_path = path("manifest") / "gsm_characteristics.tsv"
    iri_by_title: dict[str, str] = {}
    with chars_path.open("r", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["gse"] == "GSE151648" and row["key"] == "iri":
                iri_by_title[row["title"]] = row["value"]

    by_patient: dict[str, dict[str, dict]] = {}
    for row in rows:
        patient = row["sample_id"].split("-")[0]
        raw_phase = row["phase"]
        phase = "Pre" if raw_phase.startswith("Pre") else ("Post" if raw_phase.startswith("Post") else "")
        by_patient.setdefault(patient, {})[phase] = row

    deltas: dict[str, list[float]] = {m: [] for m in METRICS}
    labels: list[str] = []
    for patient, phases in sorted(by_patient.items()):
        if "Pre" not in phases or "Post" not in phases:
            continue
        iri_set = {iri_by_title.get(phases[p]["sample_id"], "") for p in ("Pre", "Post")}
        if len(iri_set) != 1:
            continue
        labels.append(iri_set.pop())
        for metric in METRICS:
            deltas[metric].append(
                float(phases["Post"][metric]) - float(phases["Pre"][metric])
            )

    labels = np.array(labels)
    if set(labels) != {"IRI+", "IRI-"}:
        raise RuntimeError(f"Unexpected severity labels: {set(labels)}")
    n_pos = int((labels == "IRI+").sum())
    n_neg = int((labels == "IRI-").sum())
    audit("n_pairs_IRI_pos", str(n_pos), chars_path.name, "GEO submitter annotation")
    audit("n_pairs_IRI_neg", str(n_neg), chars_path.name, "GEO submitter annotation")

    boot_rng = np.random.default_rng(seed)
    perm_rng = np.random.default_rng(seed + 1)  # independent stream from bootstrap
    perm_n = 20000  # Monte Carlo draws; exact enumeration C(40,23) is infeasible
    results = []
    for metric in METRICS:
        values = np.array(deltas[metric])
        a = values[labels == "IRI+"]
        b = values[labels == "IRI-"]
        observed = float(a.mean() - b.mean())

        boot = []
        for _ in range(boot_n):
            ia = boot_rng.integers(0, len(a), len(a))
            ib = boot_rng.integers(0, len(b), len(b))
            boot.append(a[ia].mean() - b[ib].mean())
        ci = np.percentile(boot, [2.5, 97.5])

        t_stat, p_t = stats.ttest_ind(a, b, equal_var=False)
        p_w = float(stats.mannwhitneyu(a, b, alternative="two-sided").pvalue)

        # Monte Carlo permutation of severity labels across all patients.
        # Exact enumeration is C(40,23) ~ 8.9e10, computationally infeasible.
        n = len(values)
        extreme = 0
        for _ in range(perm_n):
            perm = perm_rng.permutation(n)
            null_diff = values[perm[:n_pos]].mean() - values[perm[n_pos:]].mean()
            if abs(null_diff) >= abs(observed) - 1e-12:
                extreme += 1
        p_perm = (extreme + 1) / (perm_n + 1)  #加一校正，保证 p>0
        mc_se = float(np.sqrt(p_perm * (1 - p_perm) / (perm_n + 1)))

        results.append({
            "metric": metric,
            "n_IRI_pos": n_pos, "n_IRI_neg": n_neg,
            "mean_delta_IRI_pos": float(a.mean()),
            "mean_delta_IRI_neg": float(b.mean()),
            "between_group_diff": observed,
            "ci95_low": float(ci[0]), "ci95_high": float(ci[1]),
            "p_welch_t": float(p_t), "p_mannwhitney": p_w,
            "p_mc_permutation": p_perm, "mc_se": mc_se,
            "n_permutations": perm_n,
        })
        for key in ("between_group_diff", "ci95_low", "ci95_high", "p_mc_permutation"):
            audit(f"{metric}.{key}", f"{results[-1][key]:.6f}", scores_path.name,
                  f"between-group; bootstrap n={boot_n}; seed={seed}")

    pvals = np.array([r["p_mc_permutation"] for r in results])
    order = np.argsort(pvals)
    ranked = pvals[order]
    q_sorted = np.minimum.accumulate((ranked * len(ranked) / (np.arange(len(ranked)) + 1))[::-1])[::-1]
    qvals = np.empty_like(q_sorted)
    qvals[order] = np.clip(q_sorted, 0, 1)
    for row, q in zip(results, qvals):
        row["p_bh_fdr"] = float(q)

    result_path = path("tables") / "iri_severity_stratification.tsv"
    with result_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(results)

    audit_path = path("audit") / "audit_trail_iri_strat.tsv"
    with audit_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(AUDIT[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(AUDIT)

    report = [
        "# IRI 严重度分层敏感性分析",
        "",
        f"生成时间：{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "",
        "## 设计",
        "",
        f"- GSE151648：{n_pos} 对 IRI+ 与 {n_neg} 对 IRI−（按 GEO 提交者标注）。",
        "- 估计量：轴评分的配对 Post−Pre 变化在两组间的差异。",
        f"- Bootstrap {boot_n} 次（seed={seed}）；蒙特卡洛置换 {perm_n} 次（seed={seed+1}，加一校正）。",
        "- C(40,23) ≈ 8.9×10¹⁰ 种标签分配无法精确枚举，置换 p 为抽样估计，附 Monte Carlo SE。",
        "- BH-FDR 在 5 个指标内校正。",
        "- **IRI+ / IRI− 是提交者自述的临床分组，不是独立验证的严重度金标准。**",
        "",
        "## 结果（IRI+ − IRI− 的 Post−Pre 差值之差）",
        "",
        "| 指标 | IRI+ 均值变化 | IRI− 均值变化 | 组间差 (95% CI) | Welch p | MC 置换 p (SE) | BH-FDR q |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for row in results:
        report.append(
            f"| {row['metric']} | {row['mean_delta_IRI_pos']:.3f} | {row['mean_delta_IRI_neg']:.3f} | "
            f"{row['between_group_diff']:.3f} ({row['ci95_low']:.3f}, {row['ci95_high']:.3f}) | "
            f"{row['p_welch_t']:.4f} | {row['p_mc_permutation']:.4f} ({row['mc_se']:.4f}) | {row['p_bh_fdr']:.4f} |"
        )
    report += [
        "",
        "## 结论边界",
        "",
        "- 轴评分是转录代理，不是氧死亡活性，也不能单独作为损伤严重度标志物。",
        "- 若组间差不显著，报告为‘未检出严重度关联’，不解读为‘与严重度无关’。",
        "- IRI 分组来自 GEO 提交者，未按独立临床终点重新判定。",
        "",
        f"- 审计追踪：`{audit_path}`（{len(AUDIT)} 条）",
        "",
    ]
    report_path = ROOT / "results" / "iri_severity_report.md"
    report_path.write_text("\n".join(report), encoding="utf-8")

    summary = {
        "report": str(report_path), "n_pos": n_pos, "n_neg": n_neg,
        "n_audit": len(AUDIT),
        "axis_between_group_diff": [r["between_group_diff"] for r in results if r["metric"] == "axis_score"][0],
        "axis_p_perm": [r["p_mc_permutation"] for r in results if r["metric"] == "axis_score"][0],
        "axis_q_fdr": [r["p_bh_fdr"] for r in results if r["metric"] == "axis_score"][0],
    }
    (path("logs") / "iri_strat_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
