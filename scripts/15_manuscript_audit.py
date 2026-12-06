"""Audit the draft manuscript against source artifacts.

No number may appear in the manuscript unless the same number is present in a
source artifact. Also checks PLOS ONE format constraints and forbidden wording.
"""
from __future__ import annotations

import csv
import hashlib
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parent
_MANUSCRIPT_NAME = "oxeiptosis-proxy-reproducibility_submission_v0.5.md"
# Works both in the source project (manuscript at project parent) and in a clean
# clone of repro_repo (manuscript copied into ROOT/manuscript/).
MANUSCRIPT = (PROJECT / _MANUSCRIPT_NAME
              if (PROJECT / _MANUSCRIPT_NAME).exists()
              else ROOT / "manuscript" / _MANUSCRIPT_NAME)
AUDIT_OUT = ROOT / "results/audit/manuscript_audit.tsv"


def norm(s: str) -> str:
    """Normalise minus signs and whitespace for cross-file comparison."""
    return (s.replace("\u2212", "-").replace("\u2013", "-")
             .replace("\u2014", "-").replace("−", "-").replace("–", "-"))


checks: list[dict] = []


def rec(item: str, expected: str, observed: str, ok: bool, source: str) -> None:
    checks.append({"item": item, "expected": expected, "observed": observed,
                   "status": "PASS" if ok else "FAIL", "source": source})


def main() -> None:
    ms = norm(MANUSCRIPT.read_text(encoding="utf-8"))
    ms_flat = re.sub(r"\s+", " ", ms)

    # 1. Abstract length (PLOS ONE: <=300 words)
    abstract = ms.split("## Abstract")[1].split("## Introduction")[0]
    n_words = len(re.findall(r"[A-Za-z0-9][A-Za-z0-9'.–—-]*", abstract))
    rec("abstract_words_le_300", "<=300", str(n_words), n_words <= 300,
        "https://journals.plos.org/plosone/s/submission-guidelines")

    # 2. File name discipline (<=60 chars)
    n_chars = len(MANUSCRIPT.name)
    rec("filename_le_60_chars", "<=60", str(n_chars), n_chars <= 60, "user convention")

    # 3. No MD/PhD title after author name
    bad_titles = re.findall(r"Yongxin Yang,?\s*(?:MD|PhD|MS|M\.D\.|Ph\.D\.)", ms)
    rec("no_graduate_title", "none", str(bad_titles), not bad_titles, "user convention")

    # 4. Forbidden wording: oxeiptosis equated with nuclear translocation
    forb = [
        (r"oxeiptosis[^\n]{0,120}nuclear translocation", "oxeiptosis+nuclear translocation"),
        (r"nuclear translocation[^\n]{0,80}oxeiptosis", "nuclear translocation+oxeiptosis"),
        (r"DO NOT consider novelty", "unsourced PLOS novelty claim"),
        (r"available on request", "available on request"),
        (r"proved|confirmed that oxeiptosis", "overclaim wording"),
    ]
    for pat, label in forb:
        hits = re.findall(pat, ms, flags=re.I)
        rec(f"forbidden:{label}", "none", str(hits[:3]), not hits, "concept correction + user convention")

    # 5. Every reported numeric anchor must exist in its source artifact.
    # CI anchors are derived from the authoritative table, never hard-coded:
    # a hard-coded expectation would "protect" a stale number after a recompute.
    with (ROOT / "results/tables/direction_consistency.tsv").open(encoding="utf-8") as fh:
        consistency = {r["metric"]: r for r in csv.DictReader(fh, delimiter="\t")}
    axis_row = consistency["axis_score"]

    def fmt_ci(key: str) -> str:
        return f"{float(axis_row[key]):.3f}"

    # Both the manuscript expectation and the source expectation come from the
    # authoritative table; if a recompute changes a CI, both sides follow.
    ci = {
        "train": (fmt_ci("ci95_low"), fmt_ci("ci95_high")),
        "val": (fmt_ci("ci95_low_validation"), fmt_ci("ci95_high_validation")),
    }
    # IRI-severity CI and the release tag are derived, not hard-coded: a
    # recompute must move the expectation with the artifact (round-5 lesson).
    sev_row = next(r for r in csv.DictReader(
        (ROOT / "results/tables/iri_severity_stratification.tsv").open(encoding="utf-8"),
        delimiter="\t") if r["metric"] == "axis_score")
    iri_lo, iri_hi = f"{float(sev_row['ci95_low']):.3f}", f"{float(sev_row['ci95_high']):.3f}"
    cfg = json.loads((ROOT / "config/central_config.json").read_text(encoding="utf-8"))
    release_tag = "v" + str(cfg["version"])

    anchors = [
        # (label, substring to find in manuscript, source file, substring in source)
        ("train_axis_mean", "-0.571", "results/axis_consistency_report.md", "-0.571"),
        ("train_axis_ci_low", ci["train"][0], "results/axis_consistency_report.md", ci["train"][0]),
        ("train_axis_ci_high", ci["train"][1], "results/axis_consistency_report.md", ci["train"][1]),
        ("val_axis_mean", "-0.253", "results/axis_consistency_report.md", "-0.253"),
        ("val_axis_ci_low", ci["val"][0], "results/axis_consistency_report.md", ci["val"][0]),
        ("val_axis_ci_high", ci["val"][1], "results/axis_consistency_report.md", ci["val"][1]),
        ("train_keap1", "-1.080", "results/axis_consistency_report.md", "-1.080"),
        ("val_keap1", "-0.626", "results/axis_consistency_report.md", "-0.626"),
        ("train_aifm1", "-0.687", "results/axis_consistency_report.md", "-0.687"),
        ("val_aifm1", "-0.493", "results/axis_consistency_report.md", "-0.493"),
        ("iri_between_diff", "-0.094", "results/iri_severity_report.md", "-0.094"),
        ("iri_ci_low", iri_lo, "results/iri_severity_report.md", iri_lo),
        ("iri_ci_high", iri_hi, "results/iri_severity_report.md", iri_hi),
        ("iri_mc_se", "0.0033", "results/iri_severity_report.md", "0.0033"),
        ("age_interaction", "-1.128", "results/age_timecourse_report.md", "-1.128"),
        ("age_p", "0.310", "results/age_timecourse_report.md", "0.310"),
        ("trend_rho", "-0.626", "results/age_timecourse_report.md", "-0.626"),
        ("trend_q", "0.078", "results/age_timecourse_report.md", "0.0784"),
        ("irf8_diff", "1.274", "results/irf8_perturbation_report.md", "1.274"),
        ("h1_inter", "-0.717", "results/study2_prereg_report.md", "-0.717"),
        ("h1_ci_low", "-1.565", "results/study2_prereg_report.md", "-1.565"),
        ("h1_ci_high", "0.184", "results/study2_prereg_report.md", "0.184"),
        ("h1_p", "0.215", "results/study2_prereg_report.md", "0.2150"),
        ("h1_q", "0.715", "results/study2_prereg_report.md", "0.7150"),
        ("h2_diff", "-0.185", "results/study2_prereg_report.md", "-0.185"),
        ("h2_ci_low", "-0.717", "results/study2_prereg_report.md", "-0.717"),
        ("h2_ci_high", "0.386", "results/study2_prereg_report.md", "0.386"),
        ("h2_p", "0.608", "results/study2_prereg_report.md", "0.6081"),
        ("h3_diff", "0.039", "results/study3_prereg_report.md", "0.039"),
        ("h3_ci_low", "-0.861", "results/study3_prereg_report.md", "-0.861"),
        ("h3_ci_high", "0.926", "results/study3_prereg_report.md", "0.926"),
        ("h3_p", "0.942", "results/study3_prereg_report.md", "0.9416"),
        ("h3b_diff", "-0.434", "results/study3_prereg_report.md", "-0.434"),
        ("h3b_ci_low", "-1.205", "results/study3_prereg_report.md", "-1.205"),
        ("h3b_ci_high", "0.304", "results/study3_prereg_report.md", "0.304"),
        ("h3b_p", "0.320", "results/study3_prereg_report.md", "0.3203"),
        ("sanity_s100a9", "3.462", "results/study3_prereg_report.md", "3.462"),
        ("sanity_s100a8", "3.057", "results/study3_prereg_report.md", "3.057"),
        ("sanity_cxcl2", "2.682", "results/study3_prereg_report.md", "2.682"),
        ("sanity_ccl2", "2.590", "results/study3_prereg_report.md", "2.590"),
        ("sanity_il1b", "1.903", "results/study3_prereg_report.md", "1.903"),
    ]
    src_cache: dict[str, str] = {}
    for label, ms_val, src_rel, src_val in anchors:
        if src_rel not in src_cache:
            src_cache[src_rel] = norm((ROOT / src_rel).read_text(encoding="utf-8"))
        src = src_cache[src_rel]
        in_ms = ms_val in ms_flat
        in_src = src_val in src
        rec(f"number:{label}", f"MS contains {ms_val} AND source contains {src_val}",
            f"MS={in_ms} SRC={in_src}", in_ms and in_src, src_rel)

    # 6. Key cohort facts
    facts = [
        ("n_train_pairs", "40 paired", "results/axis_consistency_report.md", "40 对配对"),
        ("n_val_pairs", "21 pairs", "results/axis_consistency_report.md", "21 对配对"),
        ("n_iri_pos", "23 IRI-positive", "results/iri_severity_report.md", "23 对 IRI+"),
        ("n_iri_neg", "17 IRI-negative", "results/iri_severity_report.md", "17 对 IRI-"),
        ("scrna_co_detect", "0.03–0.38%", "results/scrna_localization_report.md", "0.0003"),
        ("gse302628_n", "6 sham, 6 IR, 6 IR plus oridonin", "results/study3_prereg_report.md", "6 sham / 6 IR / 6 IR-Ori"),
        ("spatial_co_detect", "3.3–7.2%", "results/tables/scrna_spatial_detection.tsv", "0.033"),
    ]
    for label, ms_val, src_rel, src_val in facts:
        if src_rel not in src_cache:
            src_cache[src_rel] = norm((ROOT / src_rel).read_text(encoding="utf-8"))
        in_ms = norm(ms_val) in ms_flat
        in_src = norm(src_val) in src_cache[src_rel]
        rec(f"fact:{label}", "present in both", f"MS={in_ms} SRC={in_src}",
            in_ms and in_src, src_rel)

    # 7. Repository URL present and flagged as draft
    rec("data_availability_repo", "github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility",
        "present" if "github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility" in ms else "absent",
        "github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility" in ms,
        "user convention: real-name repository URL")
    rec("repo_creation_warning_removed", "draft note absent",
        "absent" if "repository must be created" not in ms else "present",
        "repository must be created" not in ms, "honesty guard: repository released")
    rec("data_availability_tag", release_tag,
        "present" if f"release tag {release_tag}" in ms else "absent",
        f"release tag {release_tag}" in ms, "central_config version")

    # 8. Reference completeness (PLOS ONE Vancouver: year;volume(issue):pages)
    refs_block = ms.split("## References")[1].split("## Supporting Information")[0]
    ref_lines = [line.strip() for line in refs_block.split("\n")
                 if re.match(r"^\d+\.\s", line.strip())]
    incomplete = [line.split(".")[0] for line in ref_lines
                  if not re.search(r"\d{4};\s*\d+(\(\d+\))?:\s*[0-9eE\u2013-]+", norm(line))]
    rec("references_complete", "12 entries, each year;volume(issue):pages",
        f"n={len(ref_lines)} incomplete={incomplete}",
        len(ref_lines) == 12 and not incomplete, "PLOS ONE Vancouver style")

    # 9. Claim calibration: the out-of-sample interval must be shown to contain
    # the primary-cohort effect, otherwise the null is over-read as absence.
    primary_effect = float(axis_row["mean_post_minus_pre"])
    with (ROOT / "results/tables/gse302628_h3_results.tsv").open(encoding="utf-8") as fh:
        h3_row = next(r for r in csv.DictReader(fh, delimiter="\t")
                      if r["metric"] == "axis_score")
    h3_low, h3_high = float(h3_row["ci95_low"]), float(h3_row["ci95_high"])
    contains = h3_low < primary_effect < h3_high
    rec("h3_ci_contains_primary_effect", "CI low < primary effect < CI high",
        f"{h3_low:.3f} < {primary_effect:.3f} < {h3_high:.3f} -> {contains}",
        contains, "results/tables/gse302628_h3_results.tsv")
    rec("h3_caveat_stated", "interval containment stated in manuscript",
        "present" if "still contains the primary-cohort effect" in ms_flat else "absent",
        "still contains the primary-cohort effect" in ms_flat, "claim calibration (round 5)")

    # 10. Composite is not independent evidence: KEAP1 share of the summed change
    gene_total = sum(float(consistency[m]["mean_post_minus_pre"])
                     for m in ("z_KEAP1", "z_PGAM5", "z_AIFM1"))
    keap1_share = float(consistency["z_KEAP1"]["mean_post_minus_pre"]) / gene_total
    rec("composite_contribution", "KEAP1 share ~0.63 stated as 63%",
        f"share={keap1_share:.3f}; manuscript_pct={'63%' in ms_flat}",
        abs(keap1_share - 0.63) < 0.01 and "63%" in ms_flat,
        "results/tables/direction_consistency.tsv")

    # 11. GSE315482 sample accounting must match the deposited provenance table.
    # The table (not the raw SOFT file) is what ships with the repository, so this
    # check also runs in a clean clone; where the SOFT record is present it is
    # cross-checked against the table.
    accounting_path = ROOT / "data/manifest/gse315482_sample_accounting.tsv"
    with accounting_path.open(encoding="utf-8", newline="") as fh:
        accounting = list(csv.DictReader(fh, delimiter="\t"))
    n_samples = len(accounting)
    n_no_data = sum(1 for r in accounting if r["deposited_matrix"] == "no")
    soft_path = ROOT / "data/raw/geo_soft/GSE315482_gsm.soft.txt"
    soft_ok = True
    if soft_path.exists():
        soft_text = soft_path.read_text(encoding="utf-8", errors="replace")
        soft_ok = (soft_text.count("^SAMPLE = ") == n_samples
                   and soft_text.count("!Sample_supplementary_file_1 = NONE") == n_no_data)
    rec("gse315482_accounting", "10 GEO samples; 2 without deposited data",
        f"n_samples={n_samples} n_without_data={n_no_data} soft_cross_check={soft_ok}",
        n_samples == 10 and n_no_data == 2 and soft_ok
        and "four CD45+ single-cell libraries have deposited matrices" in ms_flat,
        "data/manifest/gse315482_sample_accounting.tsv")

    # 12. Spatial claim must be backed by the spot-level artifact
    spatial_path = ROOT / "results/tables/scrna_spatial_detection.tsv"
    with spatial_path.open(encoding="utf-8") as fh:
        spatial_rows = list(csv.DictReader(fh, delimiter="\t"))
    spatial_min = min(float(r["frac_spots_all_core"]) for r in spatial_rows)
    spatial_max = max(float(r["frac_spots_all_core"]) for r in spatial_rows)
    rec("spatial_artifact_backs_claim", "4 sections, all-core range 3.3-7.2%",
        f"n={len(spatial_rows)} range={spatial_min:.4f}-{spatial_max:.4f}",
        len(spatial_rows) == 4 and spatial_min > 0.03 and spatial_max < 0.073
        and "3.3-7.2% of spatial spots" in ms_flat,
        "results/tables/scrna_spatial_detection.tsv")

    # 13. Post hoc extension: every stated effect must match its artifact, and
    # the post hoc status must be visible wherever the result is used.
    with (ROOT / "results/tables/study4_paired_results.tsv").open(encoding="utf-8") as fh:
        s4 = {r["subseries"]: r for r in csv.DictReader(fh, delimiter="\t")}
    for acc in ("GSE228781", "GSE228782"):
        row = s4[acc]
        for key in ("mean_change", "ci95_low", "ci95_high"):
            val = f"{float(row[key]):+.3f}"
            rec(f"study4_{acc}_{key}", val,
                "present" if val in ms_flat else "absent", val in ms_flat,
                "results/tables/study4_paired_results.tsv")
    rec("study4_post_hoc_labelled", "post hoc label in abstract, Table 1, Table 3",
        f"abstract={'post hoc' in ms_flat}",
        "post hoc" in ms_flat and "Post hoc paired cohort" in ms,
        "preregistration_study4.md")
    rec("study4_accessions_listed", "GSE228781 and GSE228782 in Data Availability",
        "present" if "GSE228781" in ms and "GSE228782" in ms else "absent",
        "GSE228781" in ms and "GSE228782" in ms, "data availability")
    rec("study4_patient_accounting", "10 and 20 pairs; exclusions named",
        ",".join(f"{a}={s4[a]['n_patients']}" for a in s4),
        s4["GSE228781"]["n_patients"] == "10" and s4["GSE228782"]["n_patients"] == "20"
        and "patient 5" in ms_flat and "pat 3" in ms_flat,
        "results/tables/study4_exclusions.tsv")
    freeze_path = ROOT / "results/audit/prereg_study4_freeze.json"
    freeze = json.loads(freeze_path.read_text(encoding="utf-8"))
    real = hashlib.sha256((ROOT / "preregistration/preregistration_study4.md").read_bytes()).hexdigest()
    rec("study4_prereg_hash", "recorded hash equals current file",
        f"{freeze['prereg_sha256'][:12]} vs {real[:12]}",
        freeze["prereg_sha256"] == real, "results/audit/prereg_study4_freeze.json")

    # 14. Round 7: the S4 bootstrap-precision table must be regenerable under
    # the shipped configuration. Expectations are derived from the primary
    # artifact and from config, never from a hard-coded bound.
    with (ROOT / "results/tables/bootstrap_stability.tsv").open(encoding="utf-8",
                                                                 newline="") as fh:
        boot_rows = list(csv.DictReader(fh, delimiter="\t"))
    with (ROOT / "results/tables/direction_consistency.tsv").open(encoding="utf-8",
                                                                   newline="") as fh:
        cons_rows = {(r["dataset"], r["metric"]): r
                     for r in csv.DictReader(fh, delimiter="\t")}
    boot_n_cfg = int(cfg["analysis"]["bootstrap_n"])
    boot_ok = True
    deltas: list[float] = []
    for br in boot_rows:
        validation = br["dataset"] == "GSE12720"
        cr = cons_rows.get(("GSE151648" if validation else br["dataset"], br["metric"]))
        if cr is None:
            boot_ok = False
            continue
        suffix = "_validation" if validation else ""
        lo_exp = f"{float(cr['ci95_low' + suffix]):.6f}"
        hi_exp = f"{float(cr['ci95_high' + suffix]):.6f}"
        lo_h, hi_h = float(br["ci_low_historical"]), float(br["ci_high_historical"])
        lo_p, hi_p = float(br["ci_low_primary"]), float(br["ci_high_primary"])
        boot_ok &= (
            int(br["boot_n_primary"]) == boot_n_cfg
            and abs(float(br["ci_low_primary"]) - float(lo_exp)) < 2e-6
            and abs(float(br["ci_high_primary"]) - float(hi_exp)) < 2e-6
            and abs(abs(lo_p - lo_h) - float(br["abs_delta_low"])) < 1e-5
            and abs(abs(hi_p - hi_h) - float(br["abs_delta_high"])) < 1e-5
        )
        deltas += [float(br["abs_delta_low"]), float(br["abs_delta_high"])]
    rec("bootstrap_stability_regenerable",
        f"primary column = config n={boot_n_cfg} and direction_consistency.tsv bounds",
        f"cells={len(boot_rows)} ok={boot_ok}", boot_ok and len(boot_rows) == 10,
        "results/tables/bootstrap_stability.tsv")
    largest = f"{max(deltas):.3f}"
    rec("bootstrap_largest_change_stated",
        f"manuscript states largest change {largest}",
        "present" if f"largest change {largest}" in ms_flat else "absent",
        f"largest change {largest}" in ms_flat,
        "results/tables/bootstrap_stability.tsv")

    # 15. Round 7: reference years must match the distributed PubMed verification.
    with (ROOT / "data/manifest/reference_verification.tsv").open(encoding="utf-8",
                                                                    newline="") as fh:
        ref_rows = list(csv.DictReader(fh, delimiter="\t"))
    bad_refs = []
    for rv in ref_rows:
        line = next((l for l in ref_lines if l.startswith(rv["ref_no"] + ". ")), "")
        vol = f"{rv['volume']}({rv['issue']})" if rv["issue"] else rv["volume"]
        expected = f"{rv['pubdate_year']};{vol}:{rv['pages']}"
        pmid_ok = "PMID:" not in line or f"PMID: {rv['pmid']}" in line
        if not line or norm(expected) not in norm(line) or not pmid_ok:
            bad_refs.append(rv["ref_no"])
    rec("reference_years_match_pubmed", "12 refs match distributed PubMed verification",
        f"n={len(ref_rows)} mismatches={bad_refs}",
        len(ref_rows) == 12 and not bad_refs,
        "data/manifest/reference_verification.tsv")

    AUDIT_OUT.parent.mkdir(parents=True, exist_ok=True)
    with AUDIT_OUT.open("w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["item", "expected", "observed", "status", "source"],
                           delimiter="\t", lineterminator="\n")
        w.writeheader()
        w.writerows(checks)

    n_pass = sum(1 for c in checks if c["status"] == "PASS")
    n_fail = len(checks) - n_pass
    for c in checks:
        if c["status"] == "FAIL":
            print(f"FAIL  {c['item']}: expected={c['expected']} observed={c['observed']} src={c['source']}")
    print(f"manuscript_audit: {n_pass}/{len(checks)} PASS, {n_fail} FAIL")
    print(f"audit table: {AUDIT_OUT}")
    if n_fail:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
