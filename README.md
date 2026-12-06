# Reproducibility of a three-gene oxeiptosis transcriptional proxy in hepatic ischemia-reperfusion injury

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
