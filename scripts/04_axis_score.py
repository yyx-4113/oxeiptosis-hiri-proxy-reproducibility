"""Step 4: compute the oxeiptosis-axis transcriptional proxy in training and
external validation cohorts, then test direction consistency.

Usage: python scripts/04_axis_score.py

Design rules:
  - Within-cohort z-scores only; cross-platform absolute values are never compared.
  - Paired Post-minus-Pre differences are the primary estimand.
  - axis_score = mean(z(KEAP1), z(PGAM5), z(AIFM1)) -- no direction assumed.
  - directional_proxy = (z(AIFM1) - z(KEAP1) - z(PGAM5))/3 -- a priori assumption,
    reported only as sensitivity analysis.
  - Bootstrap resamples of paired differences; count read from
    central_config.json (1,000 in round 5, 10,000 in round 6 onward); seed from
    the same config, with a distinct derived seed per metric and dataset.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Callable

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, load_config, path, sha256_file  # noqa: E402

GENES = ("KEAP1", "PGAM5", "AIFM1")
BOOT_N = None
SEED = None
AUDIT: list[dict] = []


def audit(metric: str, dataset: str, value: str, source: str, method: str) -> None:
    AUDIT.append(
        {
            "metric": metric,
            "dataset": dataset,
            "value": value,
            "source_file": source,
            "method": method,
            "recorded_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        }
    )


def zscore(values: np.ndarray) -> np.ndarray:
    sd = values.std(ddof=1)
    if sd == 0:
        raise ValueError("Zero variance in z-score input")
    return (values - values.mean()) / sd


def paired_stats(diff: np.ndarray, label: str, dataset: str, source: str) -> dict:
    # Derive a distinct deterministic seed per (metric, dataset) so that each
    # bootstrap stream is independent (review round 1, item A6). The derivation
    # is stable across runs and platforms.
    key = f"{SEED}|{dataset}|{label}".encode("utf-8")
    metric_seed = int.from_bytes(hashlib.sha256(key).digest()[:8], "big")
    rng = np.random.default_rng(metric_seed)
    n = len(diff)
    boot_means = np.array([diff[rng.integers(0, n, n)].mean() for _ in range(BOOT_N)])
    ci = np.percentile(boot_means, [2.5, 97.5])
    t_stat, p_t = stats.ttest_1samp(diff, 0.0)
    try:
        _, p_w = stats.wilcoxon(diff)
    except ValueError:
        p_w = float("nan")
    mean = float(diff.mean())
    sd = float(diff.std(ddof=1))
    result = {
        "metric": label,
        "dataset": dataset,
        "n_pairs": n,
        "mean_post_minus_pre": mean,
        "sd": sd,
        "cohens_dz": mean / sd,
        "ci95_low": float(ci[0]),
        "ci95_high": float(ci[1]),
        "p_t_two_sided": float(p_t),
        "p_wilcoxon_two_sided": float(p_w),
        "direction": "up" if mean > 0 else ("down" if mean < 0 else "flat"),
    }
    for key in ("mean_post_minus_pre", "cohens_dz", "ci95_low", "ci95_high",
                "p_t_two_sided", "p_wilcoxon_two_sided"):
        audit(f"{label}.{key}", dataset, f"{result[key]:.6f}", source,
              f"paired diff; bootstrap n={BOOT_N}; seed={SEED}")
    return result


def read_training() -> tuple[dict[str, np.ndarray], dict[str, str], dict[str, str], str]:
    cfg = load_config()
    gene_map = {}
    with (path("manifest") / "gene_mapping.tsv").open("r", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            gene_map[row["ensembl_gene"]] = row["gene_symbol"]

    counts_path = ROOT / "data" / "raw" / "GSE151648_liver-iri-counts.txt.gz"
    samples: list[str] = []
    libsize: np.ndarray | None = None
    target_rows: dict[str, np.ndarray] = {}
    with gzip.open(counts_path, "rt", encoding="utf-8") as handle:
        header = handle.readline().rstrip("\n").split("\t")
        samples = header[1:]
        libsize = np.zeros(len(samples), dtype=float)
        for line in handle:
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 2:
                continue
            values = np.array([float(x) for x in parts[1:]], dtype=float)
            libsize += values
            if parts[0] in gene_map:
                target_rows[gene_map[parts[0]]] = values

    missing = [g for g in GENES if g not in target_rows]
    if missing:
        raise RuntimeError(f"Missing genes in training counts: {missing}")

    cpm = {g: np.log2(target_rows[g] / libsize * 1e6 + 1.0) for g in GENES}

    timepoint: dict[str, str] = {}
    iri_status: dict[str, str] = {}
    chars_path = path("manifest") / "gsm_characteristics.tsv"
    with chars_path.open("r", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["gse"] != "GSE151648":
                continue
            if row["key"] == "timepoint":
                timepoint[row["title"]] = row["value"]
            if row["key"] == "iri":
                iri_status[row["title"]] = row["value"]

    audit("training.n_samples", "GSE151648", str(len(samples)),
          counts_path.name, "count matrix header")
    audit("training.n_samples_with_timepoint", "GSE151648", str(len(timepoint)),
          chars_path.name, "GEO SOFT characteristics")
    return cpm, timepoint, iri_status, counts_path.name


def read_validation() -> tuple[dict[str, np.ndarray], dict[str, str], dict[str, str], str, list[dict]]:
    matrix_path = ROOT / "data" / "raw" / "GSE12720_series_matrix.txt.gz"
    annot_path = ROOT / "data" / "raw" / "GPL570.annot.gz"

    with gzip.open(matrix_path, "rt", encoding="utf-8", errors="replace") as handle:
        lines = handle.read().splitlines()

    titles: list[str] = []
    gsms: list[str] = []
    table_start = None
    for idx, line in enumerate(lines):
        if line.startswith("!Sample_title\t"):
            titles = [v.strip().strip('"') for v in line.split("\t")[1:]]
        elif line.startswith("!Sample_geo_accession\t"):
            gsms = [v.strip().strip('"') for v in line.split("\t")[1:]]
        elif line.startswith("!series_matrix_table_begin"):
            table_start = idx + 1
            break
    if not titles or table_start is None:
        raise RuntimeError("Could not parse GSE12720 series matrix header")

    header = [v.strip().strip('"') for v in lines[table_start].split("\t")[1:]]
    if header != gsms:
        raise RuntimeError("GSE12720 sample order mismatch between title and matrix")
    probes: dict[str, np.ndarray] = {}
    for line in lines[table_start + 1:]:
        if line.startswith("!series_matrix_table_end"):
            break
        parts = line.split("\t")
        if len(parts) < 2:
            continue
        probe = parts[0].strip().strip('"')
        try:
            values = np.array([float(v) for v in parts[1:]], dtype=float)
        except ValueError:
            continue
        if np.all(np.isfinite(values)):
            probes[probe] = values

    probe_to_gene: dict[str, str] = {}
    with gzip.open(annot_path, "rt", encoding="utf-8", errors="replace") as handle:
        annot_lines = handle.read().splitlines()
    annot_start = next(
        i + 1 for i, line in enumerate(annot_lines) if line.startswith("!platform_table_begin")
    )
    annot_header = annot_lines[annot_start].rstrip("\r").split("\t")
    id_col = annot_header.index("ID")
    sym_col = annot_header.index("Gene symbol")
    for line in annot_lines[annot_start + 1:]:
        if line.startswith("!platform_table_end"):
            break
        parts = line.rstrip("\r").split("\t")
        if len(parts) <= max(id_col, sym_col):
            continue
        symbols = [s.strip() for s in parts[sym_col].split("///")]
        for gene in GENES:
            if gene in symbols:
                probe_to_gene[parts[id_col].strip()] = gene

    selected: dict[str, np.ndarray] = {}
    probe_rows: list[dict] = []
    for gene in GENES:
        candidates = [p for p, g in probe_to_gene.items() if g == gene and p in probes]
        if not candidates:
            raise RuntimeError(f"No GPL570 probe found for {gene}")
        scored = sorted(candidates, key=lambda p: float(probes[p].mean()), reverse=True)
        chosen = scored[0]
        selected[gene] = np.log2(probes[chosen] + 1.0)
        probe_rows.append(
            {
                "gene": gene,
                "selected_probe": chosen,
                "n_candidate_probes": len(candidates),
                "selection_rule": "highest mean log2 expression across all 63 samples",
                "mean_log2_expression": f"{selected[gene].mean():.4f}",
            }
        )
    for row in probe_rows:
        audit(f"validation.probe.{row['gene']}", "GSE12720", row["selected_probe"],
              annot_path.name + " + " + matrix_path.name, row["selection_rule"])

    by_gsm = {gsm: idx for idx, gsm in enumerate(gsms)}
    reordered = {gene: np.array([values[by_gsm[g]] for g in gsms]) for gene, values in selected.items()}
    title_by_gsm = dict(zip(gsms, titles))

    audit("validation.n_samples", "GSE12720", str(len(gsms)),
          matrix_path.name, "series matrix header")
    return reordered, title_by_gsm, {}, matrix_path.name, probe_rows


def phase_of(title: str) -> str:
    lowered = title.lower()
    if "post" in lowered:
        return "Post"
    if "pre" in lowered:
        return "Pre"
    if "don" in lowered:
        return "Don"
    return ""


def pair_key(title: str) -> str:
    cleaned = re.sub(r"\(RC\)", "", title, flags=re.IGNORECASE)
    cleaned = re.sub(r"(?i)(post|pre|don)", "", cleaned)
    return re.sub(r"\s+", "", cleaned).strip()


def build_pairs(title_by_sample: dict[str, str]) -> list[tuple[str, str]]:
    by_key: dict[str, dict[str, str]] = {}
    for sample, title in title_by_sample.items():
        phase = phase_of(title)
        if phase in ("Pre", "Post"):
            by_key.setdefault(pair_key(title), {})[phase] = sample
    return [(v["Pre"], v["Post"]) for v in by_key.values() if "Pre" in v and "Post" in v]


def compute_scores(cpm: dict[str, np.ndarray]) -> dict[str, np.ndarray]:
    z = {gene: zscore(cpm[gene]) for gene in GENES}
    n = len(next(iter(z.values())))
    return {
        **{f"z_{gene}": z[gene] for gene in GENES},
        "axis_score": np.mean([z[g] for g in GENES], axis=0),
        "directional_proxy": (z["AIFM1"] - z["KEAP1"] - z["PGAM5"]) / 3.0,
        "_n": n,
    }


def write_scores(scores: dict[str, np.ndarray], sample_ids: list[str],
                 title_by_sample: dict[str, str], dataset: str, out_name: str,
                 phase_by_sample: dict[str, str] | None = None) -> Path:
    out_path = path("tables") / out_name
    with out_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, delimiter="\t")
        writer.writerow(["dataset", "sample_id", "title", "phase",
                         "z_KEAP1", "z_PGAM5", "z_AIFM1", "axis_score", "directional_proxy"])
        for idx, sample in enumerate(sample_ids):
            writer.writerow(
                [dataset, sample, title_by_sample.get(sample, ""),
                 (phase_by_sample or {}).get(sample, phase_of(title_by_sample.get(sample, ""))),
                 f"{scores['z_KEAP1'][idx]:.6f}", f"{scores['z_PGAM5'][idx]:.6f}",
                 f"{scores['z_AIFM1'][idx]:.6f}", f"{scores['axis_score'][idx]:.6f}",
                 f"{scores['directional_proxy'][idx]:.6f}"]
            )
    return out_path


def main() -> int:
    global BOOT_N, SEED
    cfg = load_config()
    BOOT_N = int(cfg["analysis"]["bootstrap_n"])
    SEED = int(cfg["seed"])

    train_expr, train_timepoint, train_iri, train_source = read_training()
    val_expr, val_title_by_gsm, _, val_source, probe_rows = read_validation()

    train_samples = sorted(train_timepoint)
    sample_idx = {s: i for i, s in enumerate(train_samples)}
    train_pair_keys: dict[str, dict[str, int]] = {}
    for sample, tp in train_timepoint.items():
        key = sample.split("-")[0]
        phase = "Pre" if "Pre" in tp else ("Post" if "Post" in tp else "")
        if phase:
            train_pair_keys.setdefault(key, {})[phase] = sample_idx[sample]
    train_pairs = [(v["Pre"], v["Post"]) for v in train_pair_keys.values()
                   if "Pre" in v and "Post" in v]

    val_pairs_gsm = build_pairs(val_title_by_gsm)
    val_idx = {g: i for i, g in enumerate(val_title_by_gsm)}
    val_pairs = [(val_idx[pre], val_idx[post]) for pre, post in val_pairs_gsm]

    train_scores = compute_scores(train_expr)
    val_scores = compute_scores(val_expr)

    # The 'title' column must hold the GEO sample title (e.g. 100-Bx1), not the
    # timepoint value (e.g. Pre-transplant). Bug fixed 2026-11-30.
    train_title_by_sample: dict[str, str] = {}
    with (path("manifest") / "gsm_characteristics.tsv").open("r", encoding="utf-8") as handle:
        for row in csv.DictReader(handle, delimiter="\t"):
            if row["gse"] == "GSE151648" and row["key"] == "timepoint":
                train_title_by_sample[row["title"]] = row["title"]
    write_scores(train_scores, train_samples, train_title_by_sample, "GSE151648", "axis_scores_train.tsv",
                 phase_by_sample=train_timepoint)
    write_scores(val_scores, list(val_title_by_gsm), val_title_by_gsm, "GSE12720", "axis_scores_validation.tsv")

    audit("training.n_pairs", "GSE151648", str(len(train_pairs)),
          train_source, "patient id = title prefix before '-'; Pre/Post from GEO characteristics")
    audit("validation.n_pairs", "GSE12720", str(len(val_pairs)),
          val_source, "pair key from sample title; Pre/Post from title")

    metrics = [f"z_{g}" for g in GENES] + ["axis_score", "directional_proxy"]
    rows = []
    for metric in metrics:
        train_diff = np.array([train_scores[metric][post] - train_scores[metric][pre]
                               for pre, post in train_pairs])
        val_diff = np.array([val_scores[metric][post] - val_scores[metric][pre]
                             for pre, post in val_pairs])
        tr = paired_stats(train_diff, metric, "GSE151648", train_source)
        va = paired_stats(val_diff, metric, "GSE12720", val_source)
        rows.append({**tr, **{k + "_validation": v for k, v in va.items() if k not in ("metric", "dataset")},
                     "direction_consistent": tr["direction"] == va["direction"]})

    consistency_path = path("tables") / "direction_consistency.tsv"
    with consistency_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(rows)

    audit_path = path("audit") / "audit_trail.tsv"
    with audit_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(AUDIT[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(AUDIT)

    report = [
        "# 氧死亡轴转录代理：训练队列与外部验证方向一致性",
        "",
        f"生成时间：{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "",
        "## 方法要点",
        "",
        f"- 训练队列 GSE151648：{len(train_samples)} 样本，{len(train_pairs)} 对配对（Post − Pre）。",
        f"- 外部验证 GSE12720：{len(val_title_by_gsm)} 样本，{len(val_pairs)} 对配对（Post − Pre）。",
        "- 训练为 RNA-seq counts → CPM → log2(x+1)；验证为 Affymetrix 探针矩阵 → log2(x+1)。",
        "- 两个队列各自在队列内做 z-score；跨平台不比较绝对值，只比较方向。",
        f"- Bootstrap {BOOT_N} 次配对重采样，seed={SEED}；双侧 t 检验与 Wilcoxon 符号秩检验。",
        "- 主评分 axis_score 无方向假设；directional_proxy 为先验假设，仅作敏感性分析。",
        "",
        "## GPL570 探针选择",
        "",
        "| 基因 | 探针 | 候选探针数 | 选择规则 |",
        "|---|---|---:|---|",
    ]
    for row in probe_rows:
        report.append(
            f"| {row['gene']} | {row['selected_probe']} | {row['n_candidate_probes']} | "
            f"{row['selection_rule']} |"
        )
    report += [
        "",
        "## 结果（Post − Pre；95% CI 来自 bootstrap）",
        "",
        "| 指标 | 训练均值 (95% CI) | 训练 dz | 训练 p(t) | 验证均值 (95% CI) | 验证 dz | 验证 p(t) | 方向一致 |",
        "|---|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        report.append(
            f"| {row['metric']} | {row['mean_post_minus_pre']:.3f} "
            f"({row['ci95_low']:.3f}, {row['ci95_high']:.3f}) | {row['cohens_dz']:.3f} | "
            f"{row['p_t_two_sided']:.4f} | {row['mean_post_minus_pre_validation']:.3f} "
            f"({row['ci95_low_validation']:.3f}, {row['ci95_high_validation']:.3f}) | "
            f"{row['cohens_dz_validation']:.3f} | {row['p_t_two_sided_validation']:.4f} | "
            f"{'是' if row['direction_consistent'] else '否'} |"
        )
    report += [
        "",
        "## 结论边界",
        "",
        "- 所有数值为转录代理的预测性描述，不是氧死亡活性的直接测量。",
        "- GSE12720 原始研究问题是活体 vs 死者供肝的早期表达差异，并非专门 IRI 队列；",
        "  其 Pre/Post 配对只能作为有限外部验证。",
        "- 若 axis_score 与 directional_proxy 结论冲突，以无方向假设的 axis_score 为准。",
        "- AIFM1 磷酸化与核转位、KEAP1–PGAM5 解离均未在转录组层面观测，须湿实验确认。",
        "",
        "## 可追溯性",
        "",
        f"- 审计追踪表：`{audit_path}`（{len(AUDIT)} 条记录）",
        f"- 方向一致性表：`{consistency_path}`",
        f"- 样本级评分：`axis_scores_train.tsv`、`axis_scores_validation.tsv`",
        f"- 输入文件 SHA256：见 `data/manifest/data_manifest.tsv` 与 `logs/gene_mapping_summary.json`",
        "",
    ]
    report_path = ROOT / "results" / "axis_consistency_report.md"
    report_path.write_text("\n".join(report), encoding="utf-8")

    summary = {
        "report": str(report_path),
        "consistency_table": str(consistency_path),
        "audit_rows": len(AUDIT),
        "n_train_pairs": len(train_pairs),
        "n_validation_pairs": len(val_pairs),
        "consistent_metrics": [r["metric"] for r in rows if r["direction_consistent"]],
        "discordant_metrics": [r["metric"] for r in rows if not r["direction_consistent"]],
    }
    (path("logs") / "axis_score_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
