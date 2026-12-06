"""Step 7 (KANBAN #10): in-silico perturbation of the oxeiptosis axis by hepatocyte-specific IRF8 deletion.

Usage: python scripts/07_irf8_perturbation.py

GSE171982: 6 samples, 3 WT vs 3 IRF8-cKO, all 1h ischemia / 12h reperfusion.
Exact permutation: C(6,3)=20 label assignments. With n=3 per group the minimum
attainable two-sided p is 0.1, so no result can reach conventional significance.
This is a directional consistency check only, never a causal claim.
"""

from __future__ import annotations

import csv
import gzip
import itertools
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, load_config, path  # noqa: E402

MOUSE_GENES = ("Keap1", "Pgam5", "Aifm1")
AUDIT: list[dict] = []


def audit(metric: str, value: str, source: str, method: str) -> None:
    AUDIT.append({
        "metric": metric, "dataset": "GSE171982", "value": value,
        "source_file": source, "method": method,
        "recorded_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    })


def zscore(values: np.ndarray) -> np.ndarray:
    sd = values.std(ddof=1)
    if sd == 0:
        raise ValueError("zero variance")
    return (values - values.mean()) / sd


def main() -> int:
    cfg = load_config()
    seed = int(cfg["seed"])
    source = ROOT / "data" / "raw" / "GSE171982_gene_count.txt.gz"

    with gzip.open(source, "rt", encoding="utf-8", errors="replace") as handle:
        header = handle.readline().rstrip("\r\n").split("\t")
        sample_cols = [c for c in header if c.startswith("WT_") or c.startswith("IRF8")]
        gene_name_idx = header.index("gene_name")
        values: dict[str, np.ndarray] = {}
        for line in handle:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) <= gene_name_idx:
                continue
            gene = parts[gene_name_idx].strip()
            if gene in MOUSE_GENES:
                values[gene] = np.array([float(parts[header.index(c)]) for c in sample_cols], dtype=float)

    missing = [g for g in MOUSE_GENES if g not in values]
    if missing:
        raise RuntimeError(f"Missing genes: {missing}")

    is_ko = np.array([c.startswith("IRF8") for c in sample_cols])
    if is_ko.sum() != 3 or (~is_ko).sum() != 3:
        raise RuntimeError("Expected 3 WT and 3 IRF8-cKO samples")

    # Recompute library sizes from the same file (needed for CPM normalisation).
    with gzip.open(source, "rt", encoding="utf-8", errors="replace") as handle:
        handle.readline()
        totals = np.zeros(len(sample_cols), dtype=float)
        for line in handle:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) < len(sample_cols) + 1:
                continue
            try:
                totals += np.array([float(parts[header.index(c)]) for c in sample_cols])
            except ValueError:
                continue

    log_cpm = {g: np.log2(values[g] / totals * 1e6 + 1.0) for g in MOUSE_GENES}
    z = {g: zscore(log_cpm[g]) for g in MOUSE_GENES}
    axis = np.mean([z[g] for g in MOUSE_GENES], axis=0)

    score_path = path("tables") / "axis_scores_gse171982.tsv"
    with score_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(["sample", "group", "z_Keap1", "z_Pgam5", "z_Aifm1", "axis_score"])
        for i, col in enumerate(sample_cols):
            writer.writerow([
                col, "IRF8-cKO" if is_ko[i] else "WT",
                f"{z['Keap1'][i]:.6f}", f"{z['Pgam5'][i]:.6f}",
                f"{z['Aifm1'][i]:.6f}", f"{axis[i]:.6f}",
            ])

    results = []
    metrics = {**{f"z_{g}": z[g] for g in MOUSE_GENES}, "axis_score": axis}
    combos = list(itertools.combinations(range(6), 3))
    for name, values_arr in metrics.items():
        observed = float(values_arr[is_ko].mean() - values_arr[~is_ko].mean())
        null = []
        for combo in combos:
            mask = np.zeros(6, dtype=bool)
            mask[list(combo)] = True
            null.append(float(values_arr[mask].mean() - values_arr[~mask].mean()))
        null = np.array(null)
        p = float(np.mean(np.abs(null) >= abs(observed) - 1e-12))
        results.append({
            "metric": name,
            "mean_kO_minus_wt": observed,
            "p_exact_two_sided": p,
            "n_permutations": len(null),
            "min_attainable_p": 2.0 / len(null),
            "null_ci95": f"({np.percentile(null, 2.5):.3f}, {np.percentile(null, 97.5):.3f})",
        })
        audit(f"{name}.mean_ko_minus_wt", f"{observed:.6f}", source.name,
              f"exact permutation, n={len(null)}")
        audit(f"{name}.p_exact_two_sided", f"{p:.6f}", source.name,
              "two-sided exact permutation")

    result_path = path("tables") / "irf8_perturbation.tsv"
    with result_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(results)

    audit_path = path("audit") / "audit_trail_irf8.tsv"
    with audit_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(AUDIT[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(AUDIT)

    report = [
        "# 方案 C：IRF8-cKO 对氧死亡轴转录代理的影响（in silico）",
        "",
        f"生成时间：{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "",
        "## 设计与功效边界",
        "",
        "- GSE171982：3 WT vs 3 肝细胞特异性 IRF8-cKO，均为 1 h 缺血 / 12 h 再灌注。",
        "- counts → CPM → log2(x+1) → 队列内 z-score；三基因等权平均为 axis_score。",
        "- 精确置换枚举 C(6,3)=20 种标签分配；**双侧最小可达 p = 0.10**，",
        "  因此任何结果都不可能达到 p<0.05。",
        "- 本分析是方向一致性检查，不构成 IRF8 调控氧死亡轴的因果证据。",
        "",
        "## 结果（KO − WT）",
        "",
        "| 指标 | 均值差 (KO−WT) | 精确 p（双侧） | 最小可达 p | 零分布 95% 区间 |",
        "|---|---:|---:|---:|---|",
    ]
    for row in results:
        report.append(
            f"| {row['metric']} | {row['mean_kO_minus_wt']:.3f} | "
            f"{row['p_exact_two_sided']:.3f} | {row['min_attainable_p']:.3f} | "
            f"{row['null_ci95']} |"
        )
    report += [
        "",
        "## 结论边界",
        "",
        "- 若方向与其他队列一致，仅可作为‘与既有观察不矛盾’的描述；",
        "- 若方向相反，也不否定主结果，因为本数据集为不同物种、不同缺血时长、不同遗传背景。",
        "- IRF8 与 KEAP1/PGAM5/AIFM1 无已知直接调控关系，任何关联都需独立功能实验。",
        "",
        f"- 审计追踪：`{audit_path}`（{len(AUDIT)} 条）",
        "",
    ]
    report_path = ROOT / "results" / "irf8_perturbation_report.md"
    report_path.write_text("\n".join(report), encoding="utf-8")

    summary = {
        "report": str(report_path),
        "n_audit": len(AUDIT),
        "axis_effect": [r["mean_kO_minus_wt"] for r in results if r["metric"] == "axis_score"][0],
        "axis_p": [r["p_exact_two_sided"] for r in results if r["metric"] == "axis_score"][0],
        "min_attainable_p": 0.1,
    }
    (path("logs") / "irf8_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
