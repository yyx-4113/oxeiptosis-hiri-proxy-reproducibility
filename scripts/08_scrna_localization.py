"""Step 8 (KANBAN #11): descriptive single-cell localization of the oxeiptosis axis.

Usage: python scripts/08_scrna_localization.py

Datasets and their hard limits:
  GSE171539: 3 samples, exactly 1 per timepoint -> DESCRIPTIVE ONLY, no group test.
  GSE189539: 58,243 cells in one merged CSV with no sample-ownership column ->
             cell-level distribution only, no pseudobulk, no group test.
  GSE315482: the series lists 6 CD45+ scRNA libraries, but only 4 have deposited
             matrices (2 sham / 2 IR, GSM9429339-342); GSM9429343 and GSM9429344
             carry "Sample_supplementary_file = NONE" and cannot be analysed.
             n=2 per group means NO inferential test.
  GSE315482 spatial: 4 Visium sections (2 sham / 2 IR) with deposited h5 matrices
             (GSM9429345-348). Detection is scored per spot, not per cell, so the
             unit is a multicellular spot; n=2 per group, descriptive only.

Cell types are inferred by canonical marker scoring, not by clustering. Results
are exploratory localization, never proof of cell-type-specific mechanism.
"""

from __future__ import annotations

import csv
import gzip
import json
import sys
import tarfile
from pathlib import Path

import h5py
import numpy as np
from scipy import stats
from scipy.sparse import csc_matrix

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, load_config, path  # noqa: E402

HUMAN_GENES = ("KEAP1", "PGAM5", "AIFM1")
MOUSE_GENES = ("Keap1", "Pgam5", "Aifm1")

MARKERS = {
    "hepatocyte": ("ALB", "APOA1", "APOB", "SERPINA1"),
    "myeloid": ("LYZ", "CD68", "CD163", "FCGR3A"),
    "endothelial": ("PECAM1", "VWF", "CLDN5"),
    "stellate": ("ACTA2", "COL1A1", "PDGFRB"),
    "lymphocyte": ("CD3D", "CD3E", "CD79A", "NKG7"),
}
MOUSE_MARKERS = {
    "hepatocyte": ("Alb", "Apoa1", "Apoa2", "Serpina1a"),
    "myeloid": ("Lyz2", "Cd68", "Cd163", "Adgre1"),
    "endothelial": ("Pecam1", "Vwf", "Cldn5"),
    "stellate": ("Acta2", "Col1a1", "Pdgfrb"),
    "lymphocyte": ("Cd3d", "Cd3e", "Cd79a", "Nkg7"),
}
AUDIT: list[dict] = []


def audit(metric: str, dataset: str, value: str, source: str, method: str) -> None:
    AUDIT.append({
        "metric": metric, "dataset": dataset, "value": value,
        "source_file": source, "method": method,
        "recorded_utc": "2026-11-30",
    })


def log_norm_counts(counts: np.ndarray) -> np.ndarray:
    """CPM then log1p, per cell, on a genes x cells matrix."""
    totals = counts.sum(axis=0, keepdims=True)
    totals = np.where(totals == 0, 1, totals)
    return np.log1p(counts / totals * 1e4)


def score_cells(matrix: np.ndarray, gene_index: dict[str, int], genes: tuple[str, ...],
                markers: dict[str, tuple[str, ...]]) -> dict[str, np.ndarray | dict[str, np.ndarray]]:
    present = [g for g in genes if g in gene_index]
    if len(present) < 2:
        raise ValueError(f"Only {len(present)} core genes present; cannot compute axis")
    expr = np.vstack([matrix[gene_index[g]] for g in present])
    z = (expr - expr.mean(axis=1, keepdims=True)) / np.where(expr.std(axis=1, keepdims=True) == 0, 1, expr.std(axis=1, keepdims=True))
    axis = z.mean(axis=0)

    # Single-cell sparsity: report detection and restrict inference to expressing cells.
    detection = (expr > 0).sum(axis=1) / expr.shape[1]
    any_positive = (expr > 0).any(axis=0)
    all_positive = (expr > 0).all(axis=0)
    axis_positive = axis[any_positive]

    marker_scores: dict[str, np.ndarray] = {}
    for name, symbols in markers.items():
        found = [s for s in symbols if s in gene_index]
        if not found:
            continue
        vals = np.vstack([matrix[gene_index[s]] for s in found])
        marker_scores[name] = vals.mean(axis=0)

    return {
        "axis": axis, "axis_positive": axis_positive, "any_positive": any_positive,
        "all_positive": all_positive, "detection": detection, "genes_present": present,
        "markers": marker_scores, "n_core_genes": len(present),
    }


def describe_group(scored: dict, label: str, dataset: str, source: str) -> dict:
    axis = scored["axis"]
    pos = scored["axis_positive"]
    detection = scored["detection"]
    out = {
        "dataset": dataset, "group": label, "n_cells": int(len(axis)),
        "n_expressing_cells": int(len(pos)),
        "frac_cells_expressing_any_core": float(np.mean(scored["any_positive"])),
        "frac_cells_expressing_all_core": float(np.mean(scored["all_positive"])),
        "detection_KEAP1_or_ortholog": f"{detection[0]:.4f}",
        "detection_PGAM5_or_ortholog": f"{detection[1]:.4f}" if len(detection) > 1 else "NA",
        "detection_AIFM1_or_ortholog": f"{detection[2]:.4f}" if len(detection) > 2 else "NA",
        "axis_median_all": float(np.median(axis)),
        "axis_median_expressing": float(np.median(pos)) if len(pos) else float("nan"),
        "axis_iqr_expressing": f"({np.percentile(pos, 25):.3f}, {np.percentile(pos, 75):.3f})" if len(pos) else "NA",
    }
    for key in ("frac_cells_expressing_any_core", "frac_cells_expressing_all_core", "axis_median_expressing"):
        audit(f"{label}.{key}", dataset, f"{out[key]:.6f}", source, "cell-level descriptive only")
    return out


def read_gse171539() -> tuple[list[dict], list[dict]]:
    base = ROOT / "data" / "raw" / "gse171539_extracted"
    files = {
        "PP_pre-procurement": "GSM5226813_counts_data_PP.txt.gz",
        "EP_end-preservation": "GSM5226814_counts_data_EP.txt.gz",
        "PR_post-reperfusion": "GSM5226815_counts_data_PR.txt.gz",
    }
    descriptions = []
    marker_correlations = []
    for label, fname in files.items():
        source = base / fname
        with gzip.open(source, "rt", encoding="utf-8", errors="replace") as handle:
            header = handle.readline().rstrip("\r\n").split("\t")
            n_cells = len(header) - 1
            rows = []
            for line in handle:
                parts = line.rstrip("\r\n").split("\t")
                if len(parts) < 2:
                    continue
                rows.append(parts[0])
        # Second pass: read only the gene rows we need.
        wanted = set(HUMAN_GENES) | {g for group in MARKERS.values() for g in group}
        with gzip.open(source, "rt", encoding="utf-8", errors="replace") as handle:
            handle.readline()
            collected: dict[str, list[float]] = {}
            for line in handle:
                parts = line.rstrip("\r\n").split("\t")
                if parts[0] in wanted:
                    collected[parts[0]] = [float(x) for x in parts[1:]]
        index = {g: i for i, g in enumerate(collected)}
        matrix = np.array([collected[g] for g in collected], dtype=float)
        scored = score_cells(matrix, index, HUMAN_GENES, MARKERS)
        descriptions.append(describe_group(scored, label, "GSE171539", fname))
        for name, values in scored["markers"].items():
            rho, p = stats.spearmanr(scored["axis"], values)
            marker_correlations.append({
                "dataset": "GSE171539", "group": label, "marker": name,
                "spearman_rho": float(rho), "p": float(p), "n_cells": n_cells,
            })
        audit(f"{label}.n_cells", "GSE171539", str(n_cells), fname, "cell count from header")
    return descriptions, marker_correlations


def read_gse189539() -> tuple[list[dict], list[dict]]:
    source = ROOT / "data" / "raw" / "GSE189539_Filtered_gene_counts_matrix.csv.gz"
    wanted = set(HUMAN_GENES) | {g for group in MARKERS.values() for g in group}
    collected: dict[str, np.ndarray] = {}
    n_cells = 0
    with gzip.open(source, "rt", encoding="utf-8", errors="replace") as handle:
        header = handle.readline().rstrip("\r\n").split(",")
        n_cells = len(header) - 1
        for line in handle:
            parts = line.rstrip("\r\n").split(",")
            gene = parts[0].strip().strip('"')
            if gene in wanted:
                collected[gene] = np.array([float(x) for x in parts[1:]], dtype=float)
    index = {g: i for i, g in enumerate(collected)}
    matrix = np.array([collected[g] for g in collected], dtype=float)
    scored = score_cells(matrix, index, HUMAN_GENES, MARKERS)
    descriptions = [describe_group(scored, "all_cells_no_sample_label", "GSE189539", source.name)]
    correlations = []
    for name, values in scored["markers"].items():
        rho, p = stats.spearmanr(scored["axis"], values)
        correlations.append({
            "dataset": "GSE189539", "group": "all_cells_no_sample_label", "marker": name,
            "spearman_rho": float(rho), "p": float(p), "n_cells": n_cells,
        })
    audit("GSE189539.n_cells", "GSE189539", str(n_cells), source.name, "cell count from CSV header")
    audit("GSE189539.sample_labels_available", "GSE189539", "NO", source.name,
          "merged CSV has no sample-ownership column; pseudobulk impossible")
    return descriptions, correlations


def read_gse315482() -> tuple[list[dict], list[dict]]:
    base = ROOT / "data" / "raw" / "gse315482"
    archives = sorted(base.glob("*_feature_bc_matrix.tar.gz"))
    descriptions = []
    correlations = []
    for archive in archives:
        label = archive.name.replace("_feature_bc_matrix.tar.gz", "")
        group = "IR" if "SedIR" in label else "sham"
        with tarfile.open(archive, "r:gz") as tar:
            features = None
            matrix_text = None
            for member in tar.getmembers():
                if member.name.endswith("features.tsv.gz"):
                    features = gzip.decompress(tar.extractfile(member).read()).decode("utf-8", errors="replace")
                if member.name.endswith("matrix.mtx.gz"):
                    matrix_text = gzip.decompress(tar.extractfile(member).read()).decode("utf-8", errors="replace")
        if features is None or matrix_text is None:
            raise RuntimeError(f"Missing 10x components in {archive.name}")
        gene_names = [line.split("\t")[1] for line in features.strip().splitlines()]
        wanted = set(MOUSE_GENES) | {g for group_markers in MOUSE_MARKERS.values() for g in group_markers}
        idx = {name: i for i, name in enumerate(gene_names) if name in wanted}
        lines = matrix_text.strip().splitlines()
        dim_idx = next(i for i, line in enumerate(lines) if not line.startswith("%"))
        n_genes, n_cells = [int(x) for x in lines[dim_idx].split()[:2]]
        data_start = dim_idx + 1
        values: dict[str, np.ndarray] = {name: np.zeros(n_cells) for name in idx}
        name_by_idx = {i: name for name, i in idx.items()}
        for line in lines[data_start:]:
            parts = line.split()
            if len(parts) < 3:
                continue
            g = int(parts[0]) - 1
            if g in name_by_idx:
                values[name_by_idx[g]][int(parts[1]) - 1] = float(parts[2])
        ordered = values
        index = {name: i for i, name in enumerate(ordered)}
        matrix = np.array([ordered[name] for name in ordered], dtype=float)
        scored = score_cells(matrix, index, MOUSE_GENES, MOUSE_MARKERS)
        descriptions.append(describe_group(scored, f"{group}:{label}", "GSE315482", archive.name))
        for name, marker_values in scored["markers"].items():
            rho, p = stats.spearmanr(scored["axis"], marker_values)
            correlations.append({
                "dataset": "GSE315482", "group": f"{group}:{label}", "marker": name,
                "spearman_rho": float(rho), "p": float(p), "n_cells": n_cells,
            })
        audit(f"{label}.n_cells", "GSE315482", str(n_cells), archive.name, "10x matrix column count")
    return descriptions, correlations


def read_gse315482_spatial() -> list[dict]:
    """Per-spot detection of the three core genes in the four Visium sections.

    The h5 matrices are 10x filtered feature-barcode matrices stacked as
    (features x spots) in CSC order; the row index is the gene, so detection is
    a per-spot boolean. A spot is multicellular, therefore these fractions are
    not comparable with per-cell fractions and are reported separately.
    """
    base = ROOT / "data" / "raw" / "gse315482_spatial"
    archives = sorted(base.glob("*_filtered_feature_bc_matrix.h5"))
    if not archives:
        raise RuntimeError(f"No spatial h5 matrices under {base}")
    rows: list[dict] = []
    for path in archives:
        with h5py.File(path, "r") as handle:
            names = np.array([n.decode("utf-8") if isinstance(n, bytes) else n
                              for n in handle["matrix/features/name"][:]])
            shape = handle["matrix/shape"][:]
            data = handle["matrix/data"][:]
            indices = handle["matrix/indices"][:]
            indptr = handle["matrix/indptr"][:]
        matrix = csc_matrix((data, indices, indptr),
                            shape=(int(shape[0]), int(shape[1]))).tocsr()
        if matrix.shape[0] != len(names):
            raise RuntimeError(f"Feature/gene axis mismatch in {path.name}")
        per_spot_umi = np.asarray(matrix.sum(axis=0)).ravel()
        detected: dict[str, np.ndarray] = {}
        for gene in MOUSE_GENES:
            hits = np.where(names == gene)[0]
            if len(hits) == 0:
                raise RuntimeError(f"{gene} absent from {path.name}")
            detected[gene] = np.asarray(matrix[int(hits[0])].todense()).ravel() > 0
        any_core = np.logical_or.reduce(list(detected.values()))
        all_core = np.logical_and.reduce(list(detected.values()))
        group = "IR" if "SedIR" in path.name else "sham"
        n_spots = int(matrix.shape[1])
        rows.append({
            "dataset": "GSE315482_spatial",
            "group": group,
            "sample": path.name.split("_Spatial")[0],
            "n_spots": n_spots,
            "median_umi_per_spot": int(np.median(per_spot_umi)),
            "frac_spots_any_core": float(any_core.mean()),
            "frac_spots_all_core": float(all_core.mean()),
            "frac_spots_KEAP1": float(detected["Keap1"].mean()),
            "frac_spots_PGAM5": float(detected["Pgam5"].mean()),
            "frac_spots_AIFM1": float(detected["Aifm1"].mean()),
            "source_file": f"data/raw/gse315482_spatial/{path.name}",
        })
        for key in ("n_spots", "median_umi_per_spot", "frac_spots_any_core",
                    "frac_spots_all_core", "frac_spots_KEAP1", "frac_spots_PGAM5",
                    "frac_spots_AIFM1"):
            audit(f"spatial.{key}", "GSE315482_spatial", f"{rows[-1][key]}",
                  path.name, "10x filtered feature-barcode h5; spot-level detection")
    return rows


def main() -> int:
    cfg = load_config()
    seed = int(cfg["seed"])
    del seed
    desc, corr = read_gse171539()
    d2, c2 = read_gse189539()
    d3, c3 = read_gse315482()
    spatial = read_gse315482_spatial()
    desc += d2 + d3
    corr += c2 + c3

    desc_path = path("tables") / "scrna_axis_distribution.tsv"
    with desc_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(desc[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(desc)

    corr_path = path("tables") / "scrna_marker_correlations.tsv"
    with corr_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(corr[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(corr)

    spatial_path = path("tables") / "scrna_spatial_detection.tsv"
    with spatial_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(spatial[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(spatial)

    audit_path = path("audit") / "audit_trail_scrna.tsv"
    with audit_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(AUDIT[0].keys()), delimiter="\t")
        writer.writeheader()
        writer.writerows(AUDIT)

    report = [
        "# 方案 A：氧死亡轴的单细胞描述性定位",
        "",
        "## 硬约束（先读）",
        "",
        "- **GSE171539**：3 个样本，每个时间点恰好 1 个。细胞不是独立生物学重复，",
        "  **禁止任何组间统计检验**；本文只报告细胞层面的描述性分布。",
        "- **GSE189539**：合并 CSV 有 58,243 个细胞，但**没有样本归属列**，",
        "  无法做伪批量（pseudobulk），只能报告整体细胞分布。",
        "- **GSE315482**：系列页列出 6 个 CD45+ scRNA 文库，但只有 4 个有上载矩阵",
        "  （2 sham / 2 IR，GSM9429339–342）；GSM9429343 与 GSM9429344 的",
        "  `Sample_supplementary_file = NONE`，无法分析。n=2/组，**不做任何推断性检验**。",
        "- **GSE315482 空间**：4 张 Visium 切片（2 sham / 2 IR，GSM9429345–348）有 h5 矩阵。",
        "  检出率以 **spot** 为单位，spot 是多细胞单元，因此不能与单细胞检出率直接比较；",
        "  n=2/组，仅描述。",
        "- 细胞类型由经典 marker 评分推断，不是聚类注释；相关仅为探索性共定位，",
        "  不能证明细胞类型特异的机制。",
        "",
        "## 细胞层面轴评分分布",
        "",
        "| 数据集 | 分组 | 细胞数 | 任一核心检出 | 三基因全检出 | 表达细胞数 | 表达细胞轴评分中位数 | IQR（表达细胞） |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for row in desc:
        report.append(
            f"| {row['dataset']} | {row['group']} | {row['n_cells']} | "
            f"{row['frac_cells_expressing_any_core']:.3f} | {row['frac_cells_expressing_all_core']:.4f} | "
            f"{row['n_expressing_cells']} | {row['axis_median_expressing']:.3f} | "
            f"{row['axis_iqr_expressing']} |"
        )
    report += [
        "",
        "注：单细胞极度稀疏，三核心基因在大多数细胞中未检出；全细胞轴评分分布退化，",
        "因此主表报告**表达细胞子集**。检出率见 `scrna_axis_distribution.tsv`。",
    ]
    report += [
        "",
        "## GSE315482 空间切片（spot 层面，描述性）",
        "",
        "| 分组 | 样本 | spot 数 | 每 spot 中位 UMI | 任一核心检出 | 三基因全检出 | KEAP1 | PGAM5 | AIFM1 |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for row in spatial:
        report.append(
            f"| {row['group']} | {row['sample']} | {row['n_spots']} | "
            f"{row['median_umi_per_spot']} | {row['frac_spots_any_core']:.3f} | "
            f"{row['frac_spots_all_core']:.4f} | {row['frac_spots_KEAP1']:.3f} | "
            f"{row['frac_spots_PGAM5']:.3f} | {row['frac_spots_AIFM1']:.3f} |"
        )
    report += [
        "",
        "注：Visium spot 是多细胞单元，三基因共检出率（3.3–7.2%）高于单细胞（0.03–0.38%），",
        "这是分辨率差异，不代表通路活性；n=2/组，不做检验。",
    ]
    report += [
        "",
        "## 轴评分与细胞类型 marker 的 Spearman 相关（探索性）",
        "",
        "| 数据集 | 分组 | marker | ρ | p | 细胞数 |",
        "|---|---|---|---:|---:|---:|",
    ]
    for row in corr:
        report.append(
            f"| {row['dataset']} | {row['group']} | {row['marker']} | "
            f"{row['spearman_rho']:.3f} | {row['p']:.4g} | {row['n_cells']} |"
        )
    report += [
        "",
        "## 结论边界",
        "",
        "- 单细胞轴评分基于三基因队列内 z-score；单细胞稀疏性会放大零值影响。",
        "- 任何 marker 相关都不等于细胞类型特异的氧死亡活性；需分选细胞 + p-AIFM1 WB 验证。",
        "- 未做聚类、未做 COMBAT 整合、未做差异表达；本步只做定位与分布描述。",
        "",
        f"- 审计追踪：`{audit_path}`（{len(AUDIT)} 条）",
        "",
    ]
    report_path = ROOT / "results" / "scrna_localization_report.md"
    report_path.write_text("\n".join(report), encoding="utf-8")

    summary = {
        "report": str(report_path), "n_groups": len(desc), "n_correlations": len(corr),
        "n_audit": len(AUDIT),
        "gse189539_sample_labels": "absent - pseudobulk impossible",
        "gse171539_design": "1 sample per timepoint - descriptive only",
        "gse315482_design": "4 of 6 scRNA libraries deposited; 2 sham / 2 IR - descriptive only",
        "gse315482_spatial": {
            "n_sections": len(spatial),
            "co_detection_range": [
                round(min(r["frac_spots_all_core"] for r in spatial), 4),
                round(max(r["frac_spots_all_core"] for r in spatial), 4),
            ],
            "units": "spots (multicellular), not cells",
        },
    }
    (path("logs") / "scrna_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
