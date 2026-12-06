#!/usr/bin/env python3
"""Build the eight PLOS ONE Supporting Information files from frozen artifacts.

Every output is derived only from files already shipped in the versioned
repository; no statistic is recomputed here. Output bytes are deterministic:
TSVs are written with LF endings and the S2 File zip uses fixed member
timestamps and a sorted member list.

Usage: python scripts/23_build_supporting_information.py
"""
from __future__ import annotations

import hashlib
import json
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "submission" / "supporting_information"

AUDIT_FILES = (
    "audit_trail.tsv",
    "audit_trail_age_timecourse.tsv",
    "audit_trail_irf8.tsv",
    "audit_trail_iri_strat.tsv",
    "audit_trail_round2.tsv",
    "audit_trail_scrna.tsv",
    "audit_trail_study2.tsv",
    "audit_trail_study2_audit.tsv",
    "audit_trail_study3.tsv",
    "audit_trail_study3_audit.tsv",
    "independent_check.tsv",
    "figures_tables_audit.tsv",
    # Quality-gate report tables (manuscript_audit.tsv and
    # submission_assets_audit.tsv) are deliberately excluded: they record the
    # gate outcome for this upload package itself, so including them would
    # make the derived S1 Table change when the package is re-verified.
)
AUDIT_JSON = ("prereg_study4_freeze.json", "study4_audit.json")
PREREG_FILES = (
    "prereg_study2.md",
    "SHA256SUMS_STUDY2",
    "prereg_study3.md",
    "SHA256SUMS_STUDY3",
    "clarification_zscore.md",
    "decision_bootstrap_vs_permutation.md",
    "preregistration_study4.md",
)


TEXT_SUFFIXES = {".py", ".md", ".tsv", ".json", ".gmt", ".cff", ".yml", ".yaml", ".txt"}
TEXT_NAMES = {"LICENSE", ".gitattributes", ".gitignore", "SHA256SUMS"}


def normal_bytes(path: Path) -> bytes:
    """Return distributed bytes LF-normalised exactly as the repro repo does.

    The public repository normalises text to LF before hashing; the working
    project tree uses CRLF on Windows. Without this step, S1 File checksums and
    S2 File zip members would differ between the two trees and the uploaded
    package would not be byte-reproducible from a clean clone.
    """
    raw = path.read_bytes()
    if path.suffix in TEXT_SUFFIXES or path.name in TEXT_NAMES:
        return raw.replace(b"\r\n", b"\n")
    return raw


def sha256(path: Path) -> str:
    return hashlib.sha256(normal_bytes(path)).hexdigest()


def write_tsv(path: Path, header: list[str], rows: list[list[object]]) -> None:
    lines = ["\t".join(header)]
    lines += ["\t".join("" if v is None else str(v) for v in row) for row in rows]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def copy_bytes(src: Path, dst: Path) -> None:
    dst.write_bytes(normal_bytes(src))


def build_s1_table() -> None:
    rows: list[list[object]] = []
    for name in AUDIT_FILES:
        src = ROOT / "results" / "audit" / name
        for i, line in enumerate(src.read_text(encoding="utf-8").splitlines(), 1):
            rows.append([f"results/audit/{name}", i, line])
    for name in AUDIT_JSON:
        src = ROOT / "results" / "audit" / name
        for i, line in enumerate(src.read_text(encoding="utf-8").splitlines(), 1):
            rows.append([f"results/audit/{name}", i, line])
    src = ROOT / "results" / "tables" / "scrna_spatial_detection.tsv"
    for i, line in enumerate(src.read_text(encoding="utf-8").splitlines(), 1):
        rows.append(["results/tables/scrna_spatial_detection.tsv", i, line])
    write_tsv(OUT / "S1_Table_audit_trails.tsv",
              ["source_file", "line_number", "content"], rows)


def build_s2_table() -> None:
    rows: list[list[object]] = []
    src = ROOT / "results" / "audit" / "audit_trail.tsv"
    for line in src.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) >= 6 and parts[0].startswith("validation.probe."):
            gene = parts[0].removeprefix("validation.probe.")
            rows.append(["GPL570", parts[1], gene, parts[2], parts[4], parts[3], parts[5]])
    src = ROOT / "results" / "audit" / "audit_trail_age_timecourse.tsv"
    for line in src.read_text(encoding="utf-8").splitlines():
        parts = line.split("\t")
        if len(parts) >= 6 and parts[0].startswith("probe."):
            gene = parts[0].removeprefix("probe.")
            cohort = parts[1].split("+")[-1]
            rows.append(["GPL5759", cohort, gene, parts[2], parts[4], parts[3], parts[5]])
    rows.sort(key=lambda r: (r[0], r[1], r[2]))
    write_tsv(OUT / "S2_Table_probe_selection.tsv",
              ["platform", "cohort", "gene", "selected_probe", "selection_rule",
               "evidence_source", "audit_timestamp"], rows)


def build_s5_table() -> None:
    sections = (
        ("probe_mapping", ROOT / "results" / "tables" / "study4_probe_mapping.tsv"),
        ("exclusions", ROOT / "results" / "tables" / "study4_exclusions.tsv"),
        ("paired_results", ROOT / "results" / "tables" / "study4_paired_results.tsv"),
        ("per_gene_and_sensitivity", ROOT / "results" / "tables" / "study4_per_gene.tsv"),
    )
    rows: list[list[object]] = []
    for section, src in sections:
        lines = src.read_text(encoding="utf-8").splitlines()
        header = lines[0].split("\t")
        for i, line in enumerate(lines[1:], 1):
            values = line.split("\t")
            for field, value in zip(header, values):
                rows.append([section, i, field, value])
    write_tsv(OUT / "S5_Table_study4.tsv",
              ["section", "record", "field", "value"], rows)


def build_s1_file() -> None:
    parts = [
        "# S1 File. Frozen preregistration and decision documents",
        "",
        "Each document below is reproduced verbatim from the versioned repository. "
        "SHA256 sums are copied from the deposited checksum files; the Study 4 plan "
        "hash is copied from the frozen audit record. No text was edited.",
        "",
    ]
    for name in PREREG_FILES:
        src = ROOT / "preregistration" / name
        parts += [f"## {name} (SHA256: {sha256(src)})", "",
                  "```text", normal_bytes(src).decode("utf-8").rstrip(), "```", ""]
    freeze = ROOT / "results" / "audit" / "prereg_study4_freeze.json"
    parts += [f"## results/audit/prereg_study4_freeze.json (SHA256: {sha256(freeze)})",
              "", "```json", normal_bytes(freeze).decode("utf-8").rstrip(), "```", ""]
    (OUT / "S1_File_preregistration_and_decisions.md").write_text(
        "\n".join(parts) + "\n", encoding="utf-8", newline="\n")


def build_s2_file() -> None:
    # verify_manifest.py is injected into the public repo by the build script,
    # not a frozen analysis script in the project tree; excluding it keeps the
    # archive byte-identical whether built from the project or a clean clone.
    paths = [p for p in sorted((ROOT / "scripts").glob("*.py"))
             if p.name != "verify_manifest.py"]
    paths += [
        ROOT / "config" / "central_config.json",
        ROOT / "genesets" / "SHA256SUMS",
        ROOT / "genesets" / "gene_set_provenance.md",
        ROOT / "genesets" / "oxeiptosis_axis_human.gmt",
        ROOT / "genesets" / "oxeiptosis_axis_mouse.gmt",
        ROOT / "data" / "manifest" / "data_manifest.tsv",
        ROOT / "data" / "manifest" / "gene_mapping.tsv",
        ROOT / "data" / "manifest" / "gpl13667_core_probes.tsv",
    ]
    with zipfile.ZipFile(OUT / "S2_File_analysis_scripts.zip", "w",
                         compression=zipfile.ZIP_DEFLATED) as zf:
        for p in sorted(paths, key=lambda x: str(x.relative_to(ROOT))):
            info = zipfile.ZipInfo(str(p.relative_to(ROOT)).replace("\\", "/"),
                                   date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            zf.writestr(info, normal_bytes(p))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    build_s1_table()
    build_s2_table()
    copy_bytes(ROOT / "results" / "tables" / "scrna_marker_correlations.tsv",
               OUT / "S3_Table_scrna_marker_correlations.tsv")
    copy_bytes(ROOT / "results" / "tables" / "bootstrap_stability.tsv",
               OUT / "S4_Table_bootstrap_precision.tsv")
    build_s5_table()
    build_s1_file()
    build_s2_file()
    copy_bytes(ROOT / "submission" / "human_participants_checklist.md",
               OUT / "S3_File_human_participants_checklist.md")

    labels = (
        ("S1_Table_audit_trails.tsv", "S1 Table",
         "Complete audit trails from all analysis rounds plus spot-level spatial detection"),
        ("S2_Table_probe_selection.tsv", "S2 Table",
         "Probe selection for GPL570 and GPL5759"),
        ("S3_Table_scrna_marker_correlations.tsv", "S3 Table",
         "Full single-cell marker correlation results"),
        ("S4_Table_bootstrap_precision.tsv", "S4 Table",
         "Historical 1,000 vs primary 10,000-resample bootstrap bounds"),
        ("S5_Table_study4.tsv", "S5 Table",
         "Study 4 probe mapping, exclusions, paired results, per-gene and CRC sensitivity"),
        ("S1_File_preregistration_and_decisions.md", "S1 File",
         "Frozen preregistration and decision documents with SHA256 checksums"),
        ("S2_File_analysis_scripts.zip", "S2 File",
         "Analysis scripts, central configuration and gene-set provenance"),
        ("S3_File_human_participants_checklist.md", "S3 File",
         "PLOS ONE Human Participants Research Checklist"),
    )
    rows = []
    for i, (name, label, desc) in enumerate(labels, 1):
        p = OUT / name
        rows.append([i, name, label, desc, p.stat().st_size, sha256(p)])
    write_tsv(OUT / "UPLOAD_MANIFEST.tsv",
              ["upload_order", "filename", "plos_label", "description", "bytes", "sha256"],
              rows)
    print(json.dumps({"supporting_information_files": len(labels),
                      "output_dir": str(OUT.relative_to(ROOT)),
                      "manifest_sha256": sha256(OUT / "UPLOAD_MANIFEST.tsv")},
                     ensure_ascii=False))


if __name__ == "__main__":
    main()
