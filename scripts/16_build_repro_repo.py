"""Build the public reproducibility repository from frozen project artifacts.

No analysis is recomputed here. The script only copies the white-listed
artifacts, writes the standard repository files and computes a SHA256 manifest.
"""
from __future__ import annotations

import csv
import hashlib
import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parent
DEST = PROJECT / "repro_repo"
REPO_URL = "https://github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility"
MANUSCRIPT_NAME = "oxeiptosis-proxy-reproducibility_submission_v0.5.md"
# Single source of truth: the manuscript DAS tag follows central_config.json.
# Keep this derived rather than hard-coded; hard-coded release tags broke
# earlier reproducibility gates.
CFG = json.loads((ROOT / "config/central_config.json").read_text(encoding="utf-8"))
RELEASE_TAG = "v" + str(CFG["version"])

COPY_FILES = [
    "config/central_config.json",
    "data/manifest/data_manifest.tsv",
    "data/manifest/gsm_characteristics.tsv",
    "data/manifest/gene_mapping.tsv",
    "data/manifest/geo_audit_report.md",
    "data/manifest/raw_sha256_study2.tsv",
    "data/manifest/raw_sha256_study3.tsv",
    "data/manifest/gse315482_sample_accounting.tsv",
    "data/manifest/gpl13667_core_probes.tsv",
    "data/manifest/reference_verification.tsv",
    "submission/oxeiptosis-proxy-reproducibility_submission_v0.5.docx",
    "genesets/oxeiptosis_axis_human.gmt",
    "genesets/oxeiptosis_axis_mouse.gmt",
    "genesets/SHA256SUMS",
    "genesets/gene_set_provenance.md",
    "preregistration/prereg_study2.md",
    "preregistration/SHA256SUMS_STUDY2",
    "preregistration/clarification_zscore.md",
    "preregistration/prereg_study3.md",
    "preregistration/SHA256SUMS_STUDY3",
    "preregistration/decision_bootstrap_vs_permutation.md",
    "preregistration/preregistration_study4.md",
    "submission/plos_one_requirements_verified.md",
    "submission/manuscript_outline.md",
    "submission/figures_tables_for_manuscript.md",
    "submission/human_participants_checklist.md",
    "submission/peer_review_round1.md",
    "submission/peer_review_round5.md",
    "submission/peer_review_round6.md",
    "submission/peer_review_round7.md",
    "submission/peer_review_round8.md",
    "submission/peer_review_round9.md",
    "submission/peer_review_round10.md",
]
COPY_GLOBS = [
    ("scripts", "*.py"),
    ("submission/figures", "*.png"),
    ("submission/tables", "*.tsv"),
    ("submission", "*_letter.md"),
    ("submission", "*_checklist.md"),
    ("submission", "wet_lab_*.md"),
    ("results/tables", "*.tsv"),
    ("results/audit", "*.tsv"),
    ("results/audit", "*.json"),
    ("results", "*.md"),
    ("logs", "*.json"),
    ("submission/supporting_information", "*"),
]

README = """# Reproducibility of a three-gene oxeiptosis transcriptional proxy in hepatic ischemia-reperfusion injury

This repository contains the versioned analysis artifacts for the PLOS ONE
Research Article "Reproducibility of a three-gene transcriptional proxy for
oxeiptosis across hepatic ischemia-reperfusion cohorts". It is a methods
and reproducibility assessment, not a claim that oxeiptosis is active in HIRI.
All computational results are predictions/descriptions and require protein-level
validation (p-AIFM1 Ser116 normalised to total AIFM1; KEAP1-PGAM5 dissociation).

## File map

- `config/central_config.json` - frozen dataset roles, seed, gene set definition.
- `scripts/01-22_*.py` - staged analysis, audits, study-4 paired analysis and DOCX build.
- `scripts/verify_manifest.py` - integrity check used by the release workflow.
- `data/manifest/` - GEO metadata verification, gene-ID mapping, SHA256 of raw downloads.
- `genesets/` - frozen three-gene GMT files, SHA256SUMS and provenance note.
- `preregistration/` - frozen hypotheses for studies 2 and 3, checksums, clarification.
- `results/tables/` - sample-level scores and all inferential result tables.
- `results/audit/` - full audit trails for every reported number.
- `results/*.md` - human-readable reports for each analysis stage.
- `logs/*.json` - machine-readable run summaries.
- `submission/figures/` - main figures 1-4 (PNG, 300 dpi), uploaded separately at journal submission.
- `submission/tables/` - main tables 1-4; identical content is embedded in the manuscript text.
- `submission/` - verified journal requirements and manuscript figure/table plan.
- `manuscript/` - the submitted manuscript source.
- `MANIFEST.tsv` - path, byte size and SHA256 for every distributed file.

## Reproduction

Raw GEO files are NOT redistributed here (286 MB); download them from the NCBI
GEO URLs recorded in `data/manifest/data_manifest.tsv` into `data/raw/`, then
verify against `data/manifest/raw_sha256_study2.tsv` and
`raw_sha256_study3.tsv`. Run the stages from the repository root:

```bash
python scripts/01_geo_metadata_audit.py
python scripts/02_freeze_geneset.py
python scripts/03_gene_mapping.py
python scripts/04_axis_score.py
python scripts/05_independent_check.py
python scripts/06_age_timecourse.py
python scripts/07_irf8_perturbation.py
python scripts/08_scrna_localization.py
python scripts/09_iri_stratification.py
python scripts/10_round2_audit.py
python scripts/11_prereg_study2.py
python scripts/12_study2_audit.py
python scripts/13_prereg_study3.py
python scripts/14_study3_audit.py
python scripts/15_manuscript_audit.py
python scripts/17_figures_tables.py
python scripts/18_submission_assets_audit.py
python scripts/20_bootstrap_stability.py
python scripts/21_build_docx.py
python scripts/19_add_line_numbers.py
# Study 4 needs the two GSE228781/GSE228782 series matrices (not redistributed):
# download *_series_matrix.txt.gz into data/raw/gse228781/ first.
python scripts/22_prereg_study4.py
python scripts/verify_manifest.py
```

`15_manuscript_audit.py` and `18_submission_assets_audit.py` resolve the
manuscript from `manuscript/` inside this repository when the original
project-level copy is absent, so the audit commands above run in a clean clone.
Stages 01/03 query MyGene and GEO over the network and overwrite frozen mapping
outputs; if you only want to verify the deposited artifacts, run
`python scripts/verify_manifest.py` (no network) instead of re-running stages.

## Software

Python 3.13.14; pandas 3.1.2, numpy 2.5.4, scipy 1.18.1, h5py 3.16.0 (Visium h5
matrices). Seed 20261127.
No R packages are required for these stages.

## Caveats

1. The gene set is study-defined (three mechanistic genes), not an MSigDB set.
2. RNA abundance cannot report AIFM1 Ser116 dephosphorylation or KEAP1-PGAM5
   dissociation; AIFM1 nuclear translocation/DNA fragmentation is parthanatos,
   not oxeiptosis.
3. GSE12720 is a donor-type study and provides only limited external validation.
4. GSE171539 has one sample per time point and GSE189539 has no sample-identity
   column; no between-group tests were performed on these single-cell data.
5. With n=3 per group the minimum attainable two-sided exact permutation p is
   0.10; non-significance in those cohorts is uninformative, not proof of no effect.
6. Monte Carlo permutation for IRI severity used 20,000 draws (fixed seed) with
   reported MC standard error; exact enumeration was infeasible.
7. GSE315482 lists six CD45+ single-cell libraries but only four have deposited
   matrices; the four Visium sections are scored per spot, and a spot is
   multicellular, so those fractions are not comparable with per-cell fractions.
8. Bootstrap intervals use 10,000 resamples; the earlier 1,000-resample run is
   retained as the convergence comparison (results/tables/bootstrap_stability.tsv,
   largest change in any bound 0.024 z units, no interval changed its relation
   to zero).
9. Study 4 (GSE228781/GSE228782) was identified after the preregistered results
   were known. Its analysis plan was hashed first
   (preregistration/preregistration_study4.md) and it is reported as a post hoc
   extension; the two subseries are never pooled.
"""

CITATION = f"""cff-version: 1.2.0
message: "If you use these analysis artifacts, please cite the associated manuscript and this software release."
title: "Reproducibility of a three-gene oxeiptosis transcriptional proxy in hepatic ischemia-reperfusion injury"
version: {CFG['version']}
date-released: 2026-12-06
license: MIT
authors:
  - family-names: Yang
    given-names: Yongxin
    affiliation: "The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China"
    orcid: "https://orcid.org/0009-0004-9698-6552"
repository-code: "https://github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility"
keywords:
  - oxeiptosis
  - hepatic ischemia-reperfusion injury
  - transcriptional proxy
  - reproducibility
  - permutation test
"""

LICENSE = """MIT License

Copyright (c) 2026 Yongxin Yang

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

AUTHOR_STATEMENT = """# Author verification statement

I, Yongxin Yang, confirm that:

1. I designed the study, performed all analyses and wrote the manuscript.
2. I have no graduate-degree title; my name must appear as "Yongxin Yang" with no MD, PhD or MS suffix.
3. Every numerical statement in the manuscript is traceable to the artifacts listed in `MANIFEST.tsv` and in `results/audit/`.
4. The computational findings are descriptive predictions and are not presented as evidence of oxeiptosis activity without protein-level validation.
5. The hypotheses in `preregistration/` were frozen before the corresponding datasets were analysed.

Signed: Yongxin Yang - ORCID 0009-0004-9698-6552 - 2026-12-06
"""

SOP = f"""# GitHub 归档操作手册（中文）

## 1. 仓库信息
- 仓库名：`yyx-4113/oxeiptosis-hiri-proxy-reproducibility`（kebab-case）
- 默认分支：`main`
- 当前稿件引用标签：`{RELEASE_TAG}`（本节下方的 `v0.1.0` 命令仅作首次发布示例；新版本须改标签号，不得覆盖既有 tag）
- 本地构建源：`project/scripts/16_build_repro_repo.py`（从冻结产物复制，不重算）

## 2. 首次创建与发布
1. 在项目根目录运行 `python project/scripts/16_build_repro_repo.py`，生成 `repro_repo/`。
2. 进入 `repro_repo/`，执行：
   - `git init -b main`
   - `git remote add origin https://github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility.git`
   - `git add -A && git commit -m "Release v0.1.0: reproducible three-gene oxeiptosis proxy assessment"`
   - `git tag -a v0.1.0 -m "Artifacts supporting manuscript v0.1"`
   - `git push -u origin main --tags`
3. 确认 GitHub Releases 页面存在基于该 tag 的 release；不需要重新上传文件。

## 3. 校验
- 本地或 CI 运行 `python scripts/verify_manifest.py`，输出 `n_fail = 0` 才算完整。
- 稿件 Data Availability 必须写实名 URL + tag，禁止 "available on request"。
- 原始 GEO 数据不入库，仅保留下载地址与 SHA256；README 已说明。

## 4. 更新纪律
- 任何产物改动须升版本并重新生成 MANIFEST；不得覆盖 v0.1.0 标签。
- 基因集、预注册文件的 SHA256 为冻结值，不得静默改动。
"""

VERIFY = """\"\"\"Verify every file listed in MANIFEST.tsv against its recorded SHA256.\"\"\"
from __future__ import annotations

import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    manifest = ROOT / "MANIFEST.tsv"
    with manifest.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\\t"))
    n_fail = 0
    for row in rows:
        p = ROOT / row["path"]
        if not p.is_file():
            print(f"FAIL missing: {row['path']}")
            n_fail += 1
            continue
        size_ok = p.stat().st_size == int(row["bytes"])
        hash_ok = sha256(p) == row["sha256"]
        if not (size_ok and hash_ok):
            print(f"FAIL mismatch: {row['path']} size_ok={size_ok} hash_ok={hash_ok}")
            n_fail += 1
    print(f"verify_manifest: {len(rows) - n_fail}/{len(rows)} PASS, {n_fail} FAIL")
    if n_fail:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
"""

WORKFLOW = """name: Release checks

on:
  push:
    tags:
      - "v*"

jobs:
  verify:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.13"
      - name: Verify manifest integrity
        run: python scripts/verify_manifest.py
"""

GITIGNORE = """__pycache__/
*.pyc
data/raw/
*.gz
*.tar
.workbuddy/
frames/
"""

GITATTRIBUTES = "* -text\n"


def write(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


TEXT_SUFFIXES = {".py", ".md", ".tsv", ".json", ".gmt", ".cff", ".yml", ".yaml", ".txt"}
TEXT_NAMES = {"LICENSE", ".gitattributes", ".gitignore", "SHA256SUMS"}


def normalise_text_to_lf(dest: Path) -> int:
    """Byte-normalise distributed text files to LF.

    With `.gitattributes` `* -text`, git stores and checks out the exact bytes
    present in the worktree. On Windows, `shutil.copy2` preserves CRLF from the
    source tree, so MANIFEST recorded CRLF hashes while a clean clone received
    LF (or vice versa) and verification failed. Normalising every distributed
    text file to LF BEFORE hashing makes worktree == blob == MANIFEST on any OS.
    Binary members (DOCX/PNG) are skipped by suffix.
    """
    n = 0
    for p in sorted(dest.rglob("*")):
        if not p.is_file() or ".git" in p.relative_to(dest).parts:
            continue
        if p.suffix not in TEXT_SUFFIXES and p.name not in TEXT_NAMES:
            continue
        raw = p.read_bytes()
        fixed = raw.replace(b"\r\n", b"\n")
        if fixed != raw:
            p.write_bytes(fixed)
            n += 1
    return n


def main() -> None:
    DEST.mkdir(parents=True, exist_ok=True)
    for rel in COPY_FILES:
        src = ROOT / rel
        dst = DEST / rel
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
    for folder, pattern in COPY_GLOBS:
        for src in sorted((ROOT / folder).glob(pattern)):
            dst = DEST / folder / src.name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

    write(DEST / "README.md", README)
    write(DEST / "CITATION.cff", CITATION)
    write(DEST / "LICENSE", LICENSE)
    write(DEST / "GITHUB_DEPOSIT_SOP.md", SOP)
    write(DEST / "author_verification_statement.md", AUTHOR_STATEMENT)
    write(DEST / "scripts/verify_manifest.py", VERIFY)
    write(DEST / ".github/workflows/release.yml", WORKFLOW)
    write(DEST / ".gitignore", GITIGNORE)
    write(DEST / ".gitattributes", GITATTRIBUTES)
    (DEST / "manuscript").mkdir(parents=True, exist_ok=True)
    shutil.copy2(PROJECT / MANUSCRIPT_NAME, DEST / "manuscript" / MANUSCRIPT_NAME)

    # Clean build: drop files this release no longer produces (for example a
    # superseded manuscript DOCX), so a stale artifact cannot survive in MANIFEST.
    expected = set(COPY_FILES)
    for folder, pattern in COPY_GLOBS:
        for src in sorted((ROOT / folder).glob(pattern)):
            expected.add(f"{folder}/{src.name}")
    expected |= {
        "README.md", "CITATION.cff", "LICENSE", "GITHUB_DEPOSIT_SOP.md",
        "author_verification_statement.md", "scripts/verify_manifest.py",
        ".github/workflows/release.yml", ".gitignore", ".gitattributes",
        f"manuscript/{MANUSCRIPT_NAME}",
    }
    pruned = []
    for candidate in sorted(DEST.rglob("*")):
        if not candidate.is_file():
            continue
        rel = candidate.relative_to(DEST).as_posix()
        if ".git" in candidate.relative_to(DEST).parts or rel == "MANIFEST.tsv":
            continue
        if rel not in expected:
            candidate.unlink()
            pruned.append(rel)
    if pruned:
        print("pruned stale files: " + ", ".join(pruned))

    normalised = normalise_text_to_lf(DEST)

    rows = []
    for p in sorted(x for x in DEST.rglob("*") if x.is_file()):
        rel = p.relative_to(DEST).as_posix()
        if rel == "MANIFEST.tsv" or ".git" in rel.split("/"):
            continue
        rows.append((rel, str(p.stat().st_size), hashlib.sha256(p.read_bytes()).hexdigest()))
    with (DEST / "MANIFEST.tsv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, delimiter="\t", lineterminator="\n")
        w.writerow(["path", "bytes", "sha256"])
        w.writerows(rows)
    print(f"built {DEST}: {len(rows)} files in MANIFEST.tsv")
    print(f"text files normalised to LF: {normalised}")
    print(f"repository URL: {REPO_URL}")


if __name__ == "__main__":
    main()
