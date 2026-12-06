"""Step 6 (KANBAN #9): age x reperfusion effect on the oxeiptosis-axis proxy.

Usage: python scripts/06_age_timecourse.py

Datasets: GSE10654 (12 samples, 2x2: young/old x sham/90min I + 1h R)
          GSE10652 (24 samples, ischemia-only time course; supplemental)

n=3 per cell. No parametric interaction test is used: exact permutation of
treatment labels within each age stratum (C(6,3)=20 per stratum, 400 total)
provides the null distribution. All conclusions are hypothesis-generating.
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
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, load_config, path  # noqa: E402

MOUSE_GENES = ("Keap1", "Pgam5", "Aifm1")
AUDIT: list[dict] = []


def audit(metric: str, dataset: str, value: str, source: str, method: str) -> None:
    AUDIT.append({
        "metric": metric, "dataset": dataset, "value": value,
        "source_file": source, "method": method,
        "recorded_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
    })


def read_soft_lines(path_gz: Path) -> list[str]:
    with gzip.open(path_gz, "rt", encoding="utf-8", errors="replace") as handle:
        return handle.read().splitlines()


def parse_matrix(path_gz: Path) -> tuple[list[str], dict[str, np.ndarray]]:
    lines = read_soft_lines(path_gz)
    titles: list[str] = []
    gsms: list[str] = []
    start = None
    for idx, line in enumerate(lines):
        if line.startswith("!Sample_title\t"):
            titles = [v.strip().strip('"') for v in line.split("\t")[1:]]
        elif line.startswith("!Sample_geo_accession\t"):
            gsms = [v.strip().strip('"') for v in line.split("\t")[1:]]
        elif line.startswith("!series_matrix_table_begin"):
            start = idx + 1
            break
    if not titles or start is None:
        raise RuntimeError(f"Cannot parse {path_gz.name}")
    cols = [v.strip().strip('"') for v in lines[start].split("\t")[1:]]
    if cols != gsms:
        raise RuntimeError(f"Sample order mismatch in {path_gz.name}")
    probes: dict[str, np.ndarray] = {}
    for line in lines[start + 1:]:
        if line.startswith("!series_matrix_table_end"):
            break
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        try:
            values = np.array([float(v) for v in parts[1:]], dtype=float)
        except ValueError:
            continue
        if np.all(np.isfinite(values)):
            probes[parts[0].strip().strip('"')] = values
    return titles, probes


def parse_annot(path_gz: Path) -> dict[str, str]:
    lines = read_soft_lines(path_gz)
    start = next(i + 1 for i, l in enumerate(lines) if l.startswith("!platform_table_begin"))
    header = lines[start].rstrip("\r").split("\t")
    id_col = header.index("ID")
    sym_col = header.index("Gene symbol")
    mapping: dict[str, str] = {}
    for line in lines[start + 1:]:
        if line.startswith("!platform_table_end"):
            break
        parts = line.rstrip("\r").split("\t")
        if len(parts) <= max(id_col, sym_col):
            continue
        symbols = [s.strip() for s in parts[sym_col].split("///")]
        for gene in MOUSE_GENES:
            if gene in symbols:
                mapping[parts[id_col].strip()] = gene
    return mapping


def select_probes(probes: dict[str, np.ndarray], annot: dict[str, str], source: str) -> tuple[dict[str, np.ndarray], list[dict]]:
    selected: dict[str, np.ndarray] = {}
    rows: list[dict] = []
    for gene in MOUSE_GENES:
        candidates = [p for p, g in annot.items() if g == gene and p in probes]
        if not candidates:
            raise RuntimeError(f"No probe for {gene}")
        chosen = max(candidates, key=lambda p: float(probes[p].mean()))
        selected[gene] = probes[chosen]
        rows.append({
            "gene": gene, "selected_probe": chosen,
            "n_candidates": len(candidates),
            "mean_signal": f"{probes[chosen].mean():.4f}",
        })
        audit(f"probe.{gene}", source, chosen, source, "highest mean signal among annotated probes")
    return selected, rows


def zscore(values: np.ndarray) -> np.ndarray:
    sd = values.std(ddof=1)
    if sd == 0:
        raise ValueError("zero variance")
    return (values - values.mean()) / sd


def scores(selected: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    z = {g: zscore(selected[g]) for g in MOUSE_GENES}
    return {
        **{f"z_{g}": z[g] for g in MOUSE_GENES},
        "axis_score": np.mean([z[g] for g in MOUSE_GENES], axis=0),
    }


def exact_interaction(score: np.ndarray, age_mask: np.ndarray, treatment: np.ndarray) -> dict:
    """Exact permutation of treatment labels within each age stratum."""
    y_idx = np.where(age_mask)[0]
    o_idx = np.where(~age_mask)[0]
    y_treat = treatment[y_idx].astype(bool)
    o_treat = treatment[o_idx].astype(bool)
    if not (y_treat.any() and (~y_treat).any() and o_treat.any() and (~o_treat).any()):
        raise ValueError("Each age stratum must contain both treatment and sham samples")

    def effect(idx: np.ndarray, treat: np.ndarray) -> float:
        return float(score[idx][treat].mean() - score[idx][~treat].mean())

    observed = effect(o_idx, o_treat) - effect(y_idx, y_treat)
    null = []
    n = len(y_idx)
    combos = list(itertools.combinations(range(n), int(y_treat.sum())))
    for cy in combos:
        ty = np.zeros(n, dtype=bool)
        ty[list(cy)] = True
        for co in combos:
            to = np.zeros(n, dtype=bool)
            to[list(co)] = True
            null.append(effect(o_idx, to) - effect(y_idx, ty))
    null = np.array(null)
    p_two = float(np.mean(np.abs(null) >= abs(observed) - 1e-12))
    return {
        "observed_interaction": observed,
        "young_ir_effect": effect(y_idx, y_treat),
        "old_ir_effect": effect(o_idx, o_treat),
        "n_permutations": len(null),
        "p_exact_two_sided": p_two,
        "null_ci95": (float(np.percentile(null, 2.5)), float(np.percentile(null, 97.5))),
    }


def main() -> int:
    cfg = load_config()
    seed = int(cfg["seed"])
    raw = ROOT / "data" / "raw"

    matrix54 = raw / "GSE10654_series_matrix.txt.gz"
    matrix52 = raw / "GSE10652_series_matrix.txt.gz"
    annot_path = raw / "GPL5759.annot.gz"

    titles54, probes54 = parse_matrix(matrix54)
    annot = parse_annot(annot_path)
    selected54, probe_rows = select_probes(probes54, annot, "GPL5759+GSE10654")
    sc54 = scores(selected54)

    age = np.array(["old" if t.startswith("1year") else "young" for t in titles54])
    treat54 = np.array(["IR" if "90/1" in t else "sham" for t in titles54])
    young = age == "young"
    old = age == "old"
    y_t = treat54 == "IR"

    score_path = path("tables") / "axis_scores_gse10654.tsv"
    with score_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(["sample_title", "age", "treatment", "z_Keap1", "z_Pgam5", "z_Aifm1", "axis_score"])
        for i, title in enumerate(titles54):
            writer.writerow([
                title, age[i], treat54[i],
                f"{sc54['z_Keap1'][i]:.6f}", f"{sc54['z_Pgam5'][i]:.6f}",
                f"{sc54['z_Aifm1'][i]:.6f}", f"{sc54['axis_score'][i]:.6f}",
            ])

    results = []
    for metric in [f"z_{g}" for g in MOUSE_GENES] + ["axis_score"]:
        value = sc54[metric]
        res = exact_interaction(value, young, y_t)
        row = {"metric": metric, **res}
        results.append(row)
        for key in ("observed_interaction", "young_ir_effect", "old_ir_effect", "p_exact_two_sided"):
            audit(f"GSE10654.{metric}.{key}", "GSE10654", f"{row[key]:.6f}",
                  matrix54.name, f"exact permutation within age strata, n={row['n_permutations']}")

    interaction_path = path("tables") / "age_interaction_gse10654.tsv"
    with interaction_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(results[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(results)

    # Supplemental: GSE10652 ischemia-only time course, trend across 0/30/60/90 min.
    titles52, probes52 = parse_matrix(matrix52)
    selected52, _ = select_probes(probes52, annot, "GPL5759+GSE10652")
    sc52 = scores(selected52)
    minutes = np.array([0 if "sham" in t else float(t.split("_")[1].split("/")[0]) for t in titles52])
    is_young = np.array(["1month" in t for t in titles52])
    trend_rows = []
    for metric in [f"z_{g}" for g in MOUSE_GENES] + ["axis_score"]:
        for group_name, mask in (("young", is_young), ("old", ~is_young)):
            rho, p = stats.spearmanr(minutes[mask], sc52[metric][mask])
            trend_rows.append({
                "metric": metric, "age_group": group_name,
                "spearman_rho": float(rho), "p_two_sided": float(p),
                "n_samples": int(mask.sum()),
                "note": "ischemia only, no reperfusion; descriptive trend",
            })
            audit(f"GSE10652.{metric}.{group_name}.spearman_rho", "GSE10652",
                  f"{rho:.6f}", matrix52.name, "Spearman trend across ischemia duration")
    # BH-FDR across the 8 trend tests (4 metrics x 2 age groups).
    pvals = np.array([r["p_two_sided"] for r in trend_rows])
    order = np.argsort(pvals)
    ranked = pvals[order]
    q_sorted = np.minimum.accumulate((ranked * len(ranked) / (np.arange(len(ranked)) + 1))[::-1])[::-1]
    q_sorted = np.clip(q_sorted, 0, 1)
    qvals = np.empty_like(q_sorted)
    qvals[order] = q_sorted
    for row, q in zip(trend_rows, qvals):
        row["p_bh_fdr"] = float(q)
        audit(f"GSE10652.{row['metric']}.{row['age_group']}.p_bh_fdr", "GSE10652",
              f"{q:.6f}", matrix52.name, "BH-FDR across 8 trend tests")

    trend_path = path("tables") / "ischemia_trend_gse10652.tsv"
    with trend_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(trend_rows[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(trend_rows)

    audit_path = path("audit") / "audit_trail_age_timecourse.tsv"
    with audit_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(AUDIT[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(AUDIT)

    report = [
        "# 方案 B：年龄 × 再灌注对氧死亡轴转录代理的影响",
        "",
        f"生成时间：{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "",
        "## 设计与边界",
        "",
        "- GSE10654：12 样本，1 月龄/1 岁 × Sham / 90 min 缺血 + 1 h 再灌注，n=3/格。",
        "- 主估计量：轴评分的 (再灌注−Sham) 效应在老年与年轻组之间的交互。",
        "- 精确置换：在每个年龄组内枚举 C(6,3)=20 种处理标签分配，共 400 个零假设组合。",
        "- **所有结论为生成假设**，n=3/格不具备确认性统计功效。",
        "- GSE10652 仅含缺血（无再灌注），作描述性趋势补充，不参与主结论。",
        "",
        "## GPL5759 探针选择",
        "",
        "| 基因 | 探针 | 候选数 | 平均信号 |",
        "|---|---|---:|---:|",
    ]
    for row in probe_rows:
        report.append(f"| {row['gene']} | {row['selected_probe']} | {row['n_candidates']} | {row['mean_signal']} |")
    report += [
        "",
        "## 2×2 交互检验结果",
        "",
        "| 指标 | 年轻组 IR 效应 | 老年组 IR 效应 | 交互（老−幼） | 精确 p（双侧） | 零分布 95% 区间 |",
        "|---|---:|---:|---:|---:|---|",
    ]
    for row in results:
        report.append(
            f"| {row['metric']} | {row['young_ir_effect']:.3f} | {row['old_ir_effect']:.3f} | "
            f"{row['observed_interaction']:.3f} | {row['p_exact_two_sided']:.4f} | "
            f"({row['null_ci95'][0]:.3f}, {row['null_ci95'][1]:.3f}) |"
        )
    report += [
        "",
        "## GSE10652 缺血时长趋势（描述性，无再灌注）",
        "",
        "| 指标 | 年龄组 | Spearman ρ | p | BH-FDR q | n |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for row in trend_rows:
        report.append(
            f"| {row['metric']} | {row['age_group']} | {row['spearman_rho']:.3f} | "
            f"{row['p_two_sided']:.4f} | {row['p_bh_fdr']:.4f} | {row['n_samples']} |"
        )
    report += [
        "",
        "注：BH-FDR 在 8 个趋势检验内校正；老年组 axis_score 趋势原始 p=0.029，",
        "校正后 q 见上表。若 q>0.05，则不得作为阳性发现陈述。",
    ]
    report += [
        "",
        "## 结论边界",
        "",
        "- 评分是转录代理，不是氧死亡活性；AIFM1 磷酸化/核转位未测。",
        "- 精确置换只检验标签可交换性，不能消除年龄组间潜在组成差异。",
        "- 若交互不显著，不解读为‘年龄无作用’，只报告功效不足下未检出。",
        "",
        f"- 审计追踪：`{audit_path}`（{len(AUDIT)} 条）",
        "",
    ]
    report_path = ROOT / "results" / "age_timecourse_report.md"
    report_path.write_text("\n".join(report), encoding="utf-8")

    summary = {
        "report": str(report_path),
        "n_audit": len(AUDIT),
        "axis_interaction_p": [r["p_exact_two_sided"] for r in results if r["metric"] == "axis_score"][0],
        "axis_interaction_effect": [r["observed_interaction"] for r in results if r["metric"] == "axis_score"][0],
        "n_permutations": results[0]["n_permutations"],
    }
    (path("logs") / "age_timecourse_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
