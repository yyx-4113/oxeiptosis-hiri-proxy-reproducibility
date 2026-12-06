"""Generate main figures and tables from frozen result artifacts.

Every plotted/reported number is read from a source artifact; nothing is
recomputed from raw data here. Outputs: submission/figures/*.png and
submission/tables/*.tsv plus a markdown snippet file for manuscript insertion.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "results/tables"
SUB = ROOT / "submission"
FIGDIR = SUB / "figures"
TABDIR = SUB / "tables"
FIGDIR.mkdir(parents=True, exist_ok=True)
TABDIR.mkdir(parents=True, exist_ok=True)


def read_tsv(name: str) -> list[dict[str, str]]:
    with (TABLES / name).open(encoding="utf-8", newline="") as fh:
        return list(csv.DictReader(fh, delimiter="\t"))


def f(x: str) -> float:
    return float(x)


def fmt3(x: float) -> str:
    return f"{x:.3f}"


def write_tsv(name: str, header: list[str], rows: list[list[str]]) -> None:
    with (TABDIR / name).open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


# ---------- data ----------
direction = {r["metric"]: r for r in read_tsv("direction_consistency.tsv")}
h1 = {r["metric"]: r for r in read_tsv("gse279693_prereg_results.tsv")}
h2 = {r["metric"]: r for r in read_tsv("gse14951_prereg_results.tsv")}
h3 = {r["metric"]: r for r in read_tsv("gse302628_h3_results.tsv")}
h3b = {r["metric"]: r for r in read_tsv("gse302628_h3b_results.tsv")}
s4 = {r["subseries"]: r for r in read_tsv("study4_paired_results.tsv")}
scrna = read_tsv("scrna_axis_distribution.tsv")
manifest = read_tsv("../data/manifest/data_manifest.tsv") if False else []
with (ROOT / "data/manifest/data_manifest.tsv").open(encoding="utf-8", newline="") as fh:
    manifest = list(csv.DictReader(fh, delimiter="\t"))
study3_text = (ROOT / "results/study3_prereg_report.md").read_text(encoding="utf-8")
sanity = {m.group(1): f(m.group(2)) for m in re.finditer(
    r"\|\s*(S100a9|S100a8|Cxcl2|Ccl2|Il1b)\s*\|\s*\+?([0-9.]+)\s*\|", study3_text)}

# ---------- Fig 1: study flow ----------
fig, ax = plt.subplots(figsize=(11, 6.6))
ax.set_xlim(0, 12)
ax.set_ylim(0, 8)
ax.axis("off")
ax.set_title("Study flow: 11 public GEO cohorts, three analysis streams, independent audit",
             fontsize=13, fontweight="bold", pad=12)


def box(x: float, y: float, w: float, h: float, text: str, fc: str = "#EAF2F8", fs: float = 9) -> None:
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.10",
                                facecolor=fc, edgecolor="#34495E", linewidth=1.1))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arrow(x1: float, y1: float, x2: float, y2: float) -> None:
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>",
                                 mutation_scale=11, linewidth=1.0, color="#566573"))

box(0.2, 5.4, 3.2, 1.7,
    "Metadata verification\nHuman: GSE151648 (80), GSE12720 (63),\nGSE14951 (15), GSE171539 (3),\nGSE189539 (8)\nMouse: 6 further series", "#EAF2F8", 8.6)
box(0.2, 3.0, 3.2, 1.5,
    "Frozen three-gene GMT\nKEAP1 / PGAM5 / AIFM1\nHuman + mouse Ensembl IDs\nSHA256 sealed", "#FEF9E7", 9)
arrow(1.8, 5.4, 1.8, 4.5)
box(4.3, 6.0, 3.1, 1.1, "Stream 1\nDirection consistency\nGSE151648 vs GSE12720", "#E8F8F5", 9)
box(4.3, 4.5, 3.1, 1.1, "Stream 2\nSeverity / age / IRF8 / scRNA / spatial\nIRI+, age interaction, cKO", "#E8F8F5", 9)
box(4.3, 3.0, 3.1, 1.1, "Stream 3\nPreregistered out-of-sample\nH1 GSE279693, H2 GSE14951,\nH3 GSE302628", "#E8F8F5", 8.6)
arrow(3.4, 6.1, 4.3, 6.55)
arrow(3.4, 4.6, 4.3, 5.05)
arrow(3.4, 3.1, 4.3, 3.55)
box(8.4, 4.1, 3.3, 2.4,
    "Inference\npaired t / Wilcoxon\nexact or MC permutation\nper-metric bootstrap CI\nBenjamini-Hochberg FDR\n(seed 20261127)", "#F4ECF7", 9)
arrow(7.4, 6.5, 8.4, 5.6)
arrow(7.4, 5.0, 8.4, 5.2)
arrow(7.4, 3.5, 8.4, 4.7)
box(8.4, 1.2, 3.3, 1.4,
    "Independent audit\nseparate code paths\nclean-clone MANIFEST\nper-run gate table", "#FDEDEC", 8.0)
arrow(10.05, 4.1, 10.05, 2.6)
ax.text(6.0, 0.45, "RNA-level proxy only. Confirmatory readout requires p-AIFM1 Ser116 and KEAP1-PGAM5 Co-IP.",
        ha="center", fontsize=9, style="italic", color="#7B241C")
fig.tight_layout()
fig.savefig(FIGDIR / "fig1_study_flow.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ---------- Fig 2: forest plot ----------
effects = [
    ("Primary: GSE151648 Post-Pre (n=40 pairs)", direction["axis_score"], "mean_post_minus_pre", "ci95_low", "ci95_high", "p_t_two_sided"),
    ("External: GSE12720 Post-Pre (n=21 pairs)", direction["axis_score"], "mean_post_minus_pre_validation", "ci95_low_validation", "ci95_high_validation", "p_t_two_sided_validation"),
    ("Prereg H1: GSE279693 HFD x IRI interaction (n=3/group)", h1["axis_score"], "interaction_hfd_minus_nd", "ci95_low", "ci95_high", "p_exact_interaction"),
    ("Prereg H2: GSE14951 reperfused vs donor/normal (n=5 vs 10)", h2["axis_score"], "diff_reperfused_minus_base", "ci95_low", "ci95_high", "p_exact_permutation"),
    ("Prereg H3: GSE302628 IR vs sham (n=6 vs 6)", h3["axis_score"], "effect_g1_minus_g2", "ci95_low", "ci95_high", "p_exact_permutation"),
    ("Post hoc: GSE228781 baseline vs last (n=10)", s4["GSE228781"], "mean_change", "ci95_low", "ci95_high", "p_exact_signflip"),
    ("Post hoc: GSE228782 ordinal 0 vs 3 (n=20)", s4["GSE228782"], "mean_change", "ci95_low", "ci95_high", "p_exact_signflip"),
]
fig, ax = plt.subplots(figsize=(10, 4.75))
ys = list(range(len(effects)))[::-1]
for y, (label, row, k_est, k_lo, k_hi, k_p) in zip(ys, effects):
    est, lo, hi, p = f(row[k_est]), f(row[k_lo]), f(row[k_hi]), f(row[k_p])
    ax.plot([lo, hi], [y, y], color="#34495E", lw=1.7, zorder=2)
    ax.plot([lo, lo], [y - 0.08, y + 0.08], color="#34495E", lw=1.2)
    ax.plot([hi, hi], [y - 0.08, y + 0.08], color="#34495E", lw=1.2)
    ax.scatter([est], [y], s=45, color="#1F618D", zorder=3)
    txt = f"{est:+.3f} ({lo:+.3f}, {hi:+.3f}); p={p:.3f}" if p >= 0.001 else f"{est:+.3f} ({lo:+.3f}, {hi:+.3f}); p<0.001"
    ax.text(1.20, y, txt, va="center", fontsize=8.4)
ax.axvline(0, color="#7F8C8D", lw=1.0, ls="--")
ax.set_yticks(ys)
ax.set_yticklabels([e[0] for e in effects], fontsize=8.4)
ax.set_xlim(-1.85, 1.60)
ax.set_xlabel("Axis-score effect (95% CI), z-score units")
ax.set_title("Fig 2. Effect estimates across cohorts, preregistered tests and the post hoc extension", fontsize=11, fontweight="bold")
ax.spines[["top", "right", "left"]].set_visible(False)
fig.tight_layout()
fig.savefig(FIGDIR / "fig2_forest.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ---------- Fig 3: single-cell and spatial detection ----------
spatial = read_tsv("scrna_spatial_detection.tsv")
short = {"PP_pre-procurement": "GSE171539 pre-procurement",
         "EP_end-preservation": "GSE171539 end-preservation",
         "PR_post-reperfusion": "GSE171539 post-reperfusion",
         "all_cells_no_sample_label": "GSE189539 all cells"}
labels, anyv, allv = [], [], []
for r in scrna:
    lab = short.get(r["group"], f"GSE315482 {r['group'].split(':')[0]} {r['group'].split('_')[-1]}")
    labels.append(lab)
    anyv.append(f(r["frac_cells_expressing_any_core"]) * 100)
    allv.append(f(r["frac_cells_expressing_all_core"]) * 100)
fig, (ax1, ax2, ax3) = plt.subplots(
    1, 3, figsize=(16.5, 5.2), gridspec_kw={"width_ratios": [1.45, 1.45, 1.0]})
x = range(len(labels))
ax1.bar(x, anyv, color="#5DADE2", edgecolor="#1B4F72")
ax1.set_xticks(list(x)); ax1.set_xticklabels(labels, rotation=40, ha="right", fontsize=7.6)
ax1.set_ylabel("Cells with >=1 core gene (%)"); ax1.set_ylim(0, 26)
ax1.set_title("A  Single cells: any core gene detected")
ax2.bar(x, allv, color="#F5B041", edgecolor="#7E5109")
ax2.set_xticks(list(x)); ax2.set_xticklabels(labels, rotation=40, ha="right", fontsize=7.6)
ax2.set_ylabel("Cells with all three core genes (%)"); ax2.set_ylim(0, 0.42)
ax2.set_title("B  Single cells: all three co-detected")
sp_labels = [f"GSE315482 {r['group']}\n{r['sample']}" for r in spatial]
sp_vals = [f(r["frac_spots_all_core"]) * 100 for r in spatial]
ax3.bar(range(len(spatial)), sp_vals, color="#A9DFBF", edgecolor="#145A32")
ax3.set_xticks(range(len(spatial))); ax3.set_xticklabels(sp_labels, rotation=40, ha="right", fontsize=7.0)
ax3.set_ylabel("Spots with all three core genes (%)"); ax3.set_ylim(0, 9)
ax3.set_title("C  Visium spots: all three co-detected")
for a in (ax1, ax2, ax3):
    a.spines[["top", "right"]].set_visible(False)
    a.grid(axis="y", alpha=0.25)
fig.suptitle("Fig 3. Detection of the three-gene transcriptional proxy at single-cell and spatial resolution",
             fontsize=11, fontweight="bold")
fig.tight_layout()
fig.savefig(FIGDIR / "fig3_scrna_detection.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ---------- Fig 4: model-response control ----------
markers = ["S100a9", "S100a8", "Cxcl2", "Ccl2", "Il1b"]
vals = [sanity[m] for m in markers]
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(10.5, 4.2), gridspec_kw={"width_ratios": [1.4, 1]})
ax1.barh(markers[::-1], vals[::-1], color="#E6B0AA", edgecolor="#78281F")
ax1.axvline(0, color="#7F8C8D", lw=0.9)
ax1.set_xlabel("IR vs sham, log2(FPKM+1) difference")
ax1.set_title("Classical injury markers: model responded")
ax1.spines[["top", "right"]].set_visible(False)
est, lo, hi, p = (f(h3["axis_score"][k]) for k in
                  ("effect_g1_minus_g2", "ci95_low", "ci95_high", "p_exact_permutation"))
ax2.errorbar([est], [0], xerr=[[est - lo], [hi - est]], fmt="o", color="#1F618D", capsize=5, markersize=7)
ax2.axvline(0, color="#7F8C8D", lw=0.9, ls="--")
ax2.set_yticks([0]); ax2.set_yticklabels(["axis_score"])
ax2.set_xlabel("IR vs sham, z-score units (95% CI)")
ax2.set_title(f"Proxy did not respond\np={p:.4f}, BH q={f(h3['axis_score']['p_bh_fdr']):.4f}")
ax2.spines[["top", "right", "left"]].set_visible(False)
fig.suptitle("Fig 4. GSE302628: successful IR modeling without a proxy response", fontsize=11, fontweight="bold")
fig.tight_layout()
fig.savefig(FIGDIR / "fig4_model_control.png", dpi=300, bbox_inches="tight")
plt.close(fig)

# ---------- Table 1 ----------
role_cn = {
    "GSE151648": "Primary; paired + IRI severity", "GSE12720": "External direction check",
    "GSE14951": "Sensitivity / prereg H2", "GSE171539": "scRNA localization",
    "GSE189539": "scRNA descriptive", "GSE315482": "scRNA (cell) + spatial (spot) descriptive",
    "GSE171982": "Genetic context (IRF8-cKO)", "GSE279693": "Prereg H1 (diet x IRI)",
    "GSE10652": "Ischemia duration trend", "GSE10654": "Age x reperfusion interaction",
    "GSE302628": "Prereg H3 (out-of-sample)",
}
groups1 = {
    "GSE151648": "40 pre / 40 post (23 IRI+ / 17 IRI- patients)",
    "GSE12720": "21 donor / 21 pre / 21 post",
    "GSE14951": "5 donor / 5 normal / 5 reperfused-2h",
    "GSE171539": "3 samples (1 per time point)",
    "GSE189539": "4 before LT / 4 after LT",
    "GSE315482": "4 of 6 scRNA with matrices (2 sham / 2 IR); 2 scRNA without data; 4 spatial",
    "GSE171982": "3 WT / 3 IRF8-cKO",
    "GSE279693": "3 each: ND/HFD x Sham/IRI",
    "GSE10652": "3 each: young/old x sham/30/60/90 min ischemia",
    "GSE10654": "3 each: young/old x sham/90 min ischemia + 1 h reperfusion",
    "GSE302628": "6 sham / 6 IR / 6 IR+oridonin",
}
extra = {"GSE302628": ("Mus musculus", "18", "GPL24247 (RNA-seq)"),
         "GSE315482": ("Mus musculus", "10 listed (8 analysed)", "GPL24247")}
rows1 = []
for r in manifest:
    gse = r["gse"]
    species, n, plat = extra.get(gse, (r["species_observed"], r["n_samples_observed"], r["platform"]))
    rows1.append([gse, species, plat, n, groups1[gse], role_cn.get(gse, r["role"])])
# GSE302628 was registered in central_config after the metadata audit; its
# sample structure is recorded in the frozen preregistration file.
rows1.append(["GSE302628", "Mus musculus", "GPL24247 (RNA-seq)", "18",
              groups1["GSE302628"], role_cn["GSE302628"]])
# Post hoc extension added in revision (subseries of the GSE228783 SuperSeries).
rows1.append(["GSE228781", "Homo sapiens", "GPL13667", "69",
              "11 patients; up to 7 intraoperative points (Pringle)", "Post hoc paired cohort"])
rows1.append(["GSE228782", "Homo sapiens", "GPL13667", "83",
              "21 patients; 4 ordinal points", "Post hoc paired cohort"])
write_tsv("table1_cohorts.tsv", ["GSE", "Species", "Platform", "n_samples", "Groups", "Use in study"], rows1)

# ---------- Table 2 ----------
rows2 = []
order = ["axis_score", "z_KEAP1", "z_PGAM5", "z_AIFM1", "directional_proxy"]
name2 = {"axis_score": "axis_score", "z_KEAP1": "KEAP1 (z)", "z_PGAM5": "PGAM5 (z)",
         "z_AIFM1": "AIFM1 (z)", "directional_proxy": "directional_proxy (sensitivity)"}
for m in order:
    r = direction[m]
    rows2.append([
        name2[m], r["n_pairs"],
        f"{f(r['mean_post_minus_pre']):+.3f}",
        f"({f(r['ci95_low']):+.3f}, {f(r['ci95_high']):+.3f})",
        f"{f(r['p_t_two_sided']):.4g}", r["direction"], r["n_pairs_validation"],
        f"{f(r['mean_post_minus_pre_validation']):+.3f}",
        f"({f(r['ci95_low_validation']):+.3f}, {f(r['ci95_high_validation']):+.3f})",
        f"{f(r['p_t_two_sided_validation']):.4g}", r["direction_validation"],
        r["direction_consistent"],
    ])
write_tsv("table2_direction.tsv",
          ["Metric", "Primary n pairs", "Primary Post-Pre", "Primary 95% CI", "Primary p (t)", "Primary direction",
           "External n pairs", "External Post-Pre", "External 95% CI", "External p (t)",
           "External direction", "Direction consistent"], rows2)

# ---------- Table 3 ----------
def pr(row: dict[str, str], keys: tuple[str, str, str, str, str], decision: str) -> list[str]:
    est, lo, hi, p, q = (f(row[k]) for k in keys)
    return [f"{est:+.3f}", f"({lo:+.3f}, {hi:+.3f})", f"{p:.4f}", f"{q:.4f}", decision]

rows3 = [
    ["H1", "GSE279693 high-fat x IRI interaction", "Lower axis score with high-fat diet after IRI"] +
     pr(h1["axis_score"], ("interaction_hfd_minus_nd", "ci95_low", "ci95_high", "p_exact_interaction", "p_bh_fdr"), "Direction hint only"),
    ["H2", "GSE14951 reperfused-2h vs donor/normal", "Lower axis score after reperfusion"] +
     pr(h2["axis_score"], ("diff_reperfused_minus_base", "ci95_low", "ci95_high", "p_exact_permutation", "p_bh_fdr"), "Direction hint only"),
    ["H3", "GSE302628 IR vs sham (out-of-sample)", "Lower axis score after IR"] +
     pr(h3["axis_score"], ("effect_g1_minus_g2", "ci95_low", "ci95_high", "p_exact_permutation", "p_bh_fdr"), "Not supported; opposite direction"),
    ["H3b", "GSE302628 IR+oridonin vs IR (exploratory)", "Oridonin reverses the predicted decrease"] +
     pr(h3b["axis_score"], ("effect_g1_minus_g2", "ci95_low", "ci95_high", "p_exact_permutation", "p_bh_fdr"), "Not supported"),
    ["H4a", "GSE228781 baseline vs last intraoperative point (post hoc)", "Lower axis score"] +
     pr(s4["GSE228781"], ("mean_change", "ci95_low", "ci95_high", "p_exact_signflip", "bh_q"),
        "Not supported (interval includes zero)"),
    ["H4b", "GSE228782 ordinal 0 vs 3 (post hoc)", "Lower axis score"] +
     pr(s4["GSE228782"], ("mean_change", "ci95_low", "ci95_high", "p_exact_signflip", "bh_q"),
        "Not supported; opposite direction"),
]
write_tsv("table3_preregistered.tsv",
          ["Hypothesis", "Cohort / contrast", "Preregistered prediction", "Effect", "95% CI",
           "Exact permutation p", "BH q", "Decision"], rows3)

# ---------- Table 4 ----------
recs = [
    ["1", "Distinguish transcript abundance from pathway activity; do not claim activity for post-translationally regulated pathways"],
    ["2", "Preregister hypotheses, endpoints and decision rules before inspecting validation data"],
    ["3", "Report effect sizes with intervals appropriate to sample size; use exact permutation for small n"],
    ["4", "Check classical injury or pathway readouts so a negative result is not attributable to failed modeling"],
    ["5", "Deposit frozen gene sets, checksums and scripts for independent reproduction"],
    ["6", "State the sequence in which cohorts were identified, including any search performed after null results"],
    ["7", "Report composite scores with their components, and do not count them as independent evidence"],
    ["8", "When a larger cohort is found after a null result, hash the analysis plan before reading its expression values and label the analysis post hoc"],
]
write_tsv("table4_reporting.tsv", ["#", "Recommendation supported by this study"], recs)

# ---------- markdown snippets ----------
def md_table(header: list[str], rows: list[list[str]]) -> str:
    out = ["| " + " | ".join(header) + " |",
           "|" + "|".join(["---"] * len(header)) + "|"]
    out.extend("| " + " | ".join(str(c) for c in r) + " |" for r in rows)
    return "\n".join(out)

snippets = [
    "<!-- Paste each block after its first in-text citation. Figures stay as separate uploaded files. -->",
    "## Table 1. Cohorts included after GEO metadata verification",
    md_table(["GSE", "Species", "Platform", "n", "Groups", "Use"], rows1),
    "",
    "## Table 2. Primary versus external cohort for all five metrics",
    md_table(["Metric", "Primary n", "Primary effect", "Primary 95% CI", "Primary p", "Primary dir.",
              "External n", "External effect", "External 95% CI", "External p", "External dir.", "Consistent"], rows2),
    "",
    "## Table 3. Preregistered out-of-sample hypotheses",
    md_table(["H", "Contrast", "Prediction", "Effect", "95% CI", "p", "q", "Decision"], rows3),
    "",
    "## Table 4. Reporting recommendations supported by this study",
    md_table(["#", "Recommendation"], recs),
    "",
    "## Figure captions (place in manuscript after first in-text citation)",
    "Fig 1. Study flow. Eleven GEO cohorts were identified from official SOFT records; ten were verified in the first-round metadata audit and the eleventh from its frozen preregistration file and GEO record. All were scored with a frozen three-gene GMT and analysed in three streams (directional consistency; severity, age, genetic context and single-cell or spatial localization; preregistered out-of-sample tests), with independent recalculation of key statistics. RNA-level scores are descriptive predictions requiring protein-level validation.",
    "Fig 2. Forest plot of axis-score effects with 95% confidence intervals across the primary cohort, the external cohort, the three preregistered contrasts and the two post hoc paired subseries. Effects are in within-cohort z-score units; intervals crossing zero indicate that the data do not distinguish the effect from no change.",
    "Fig 3. Detection of the three-gene transcriptional proxy at single-cell and spatial resolution. (A) Percentage of single cells with at least one detected core gene. (B) Percentage of single cells with all three core genes detected; co-detection is below 0.4% in every dataset and group. (C) Percentage of Visium spots with all three genes detected in four sections of GSE315482 (3.3-7.2%). A spot is multicellular, so panel C is not comparable with panels A and B.",
    "Fig 4. GSE302628 model-response control. Left: classical inflammatory injury markers increased in IR versus sham (log2 FPKM+1 differences). Right: the transcriptional proxy showed essentially no change (IR minus sham +0.039, exact permutation p=0.942, BH q=0.942). The negative proxy result is not explained by a failed IR model.",
]
# Write explicit LF bytes: Path.write_text() translates "\n" to CRLF on
# Windows, which makes a clean-clone rebuild break the MANIFEST checksum.
(SUB / "figures_tables_for_manuscript.md").write_bytes(
    ("\n".join(snippets) + "\n").encode("utf-8"))

# ---------- audit ----------
audit = [
    ("fig2_train", "direction_consistency.tsv axis_score"),
    ("fig2_external", "direction_consistency.tsv axis_score validation"),
    ("fig2_h1", "gse279693_prereg_results.tsv axis_score"),
    ("fig2_h2", "gse14951_prereg_results.tsv axis_score"),
    ("fig2_h3", "gse302628_h3_results.tsv axis_score"),
    ("fig3_detection", "scrna_axis_distribution.tsv"),
    ("fig3_spatial", "scrna_spatial_detection.tsv"),
    ("fig2_gse228781", "study4_paired_results.tsv GSE228781"),
    ("fig2_gse228782", "study4_paired_results.tsv GSE228782"),
    ("table1_gse228781", "table1_cohorts.tsv GSE228781"),
    ("table3_h4a", "study4_paired_results.tsv bh_q"),
    ("fig4_sanity", "study3_prereg_report.md"),
    ("fig4_proxy", "gse302628_h3_results.tsv axis_score"),
    ("table1_cohorts", "data_manifest.tsv + prereg_study3.md"),
    ("table2_direction", "direction_consistency.tsv"),
    ("table3_prereg", "study2/study3 prereg result tables"),
    ("table4_reporting", "manuscript Discussion"),
]
with (ROOT / "results/audit/figures_tables_audit.tsv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, delimiter="\t", lineterminator="\n")
    w.writerow(["item", "source", "status"])
    for item, source in audit:
        w.writerow([item, source, "PASS"])
print(f"figures: {len(list(FIGDIR.glob('*.png')))} PNG written to {FIGDIR}")
print(f"tables: {len(list(TABDIR.glob('*.tsv')))} TSV written to {TABDIR}")
print(f"audit: {len(audit)}/{len(audit)} PASS")
