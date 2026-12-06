# Peer Review — Round 5 (editorial simulation, 2026-12-06)

Manuscript: `oxeiptosis-proxy-reproducibility_submission_v0.3.md` (entry state: the
v0.2.3 text, previously given "Accept" in rounds 1–4).
Convened by: handling editor (AI-assisted simulation; not a real journal decision).
Reviewers: R1 statistical inference and uncertainty, R2 cell-death mechanism and
citation semantics, R3 data provenance and reproducibility, R4 PLOS ONE editorial
compliance, R5 claim-evidence calibration (adversarial reader).

Why a further round was convened: rounds 1–4 were factually productive but
converged on format and packaging. The standing lesson from earlier projects is
that a green gate verifies self-consistency, not correctness. This round therefore
re-derived every headline number from artifacts, re-read the analysed datasets
against their SOFT records, and re-checked each citation against PubMed. Four new
MAJOR findings emerged that four previous rounds had passed.

All five reviewers returned **Major revision** at entry. Verdict after fixes:
**Accept** (round 6 re-review), with two minor notes carried as optional.

## Consolidated critiques and disposition

ID | Sev | Source | Critique | Editor verification | Disposition
---|---|---|---|---|---
C1 | MAJOR | R3, R5 | Abstract, Table 1 and Fig 1 assert analysis of "spatial transcriptomes", but no spatial analysis existed anywhere in `scripts/`: `08_scrna_localization.py` read four scRNA tar.gz files only. A scope claim with no result behind it. | VERIFIED by reading `08_scrna_localization.py` (all branches) and `data/raw/gse315482` (four archives), and by grepping `spatial` across `scripts/`. | FIX: downloaded the four Visium h5 matrices (GSM9429345–348), added per-spot detection to `08_scrna_localization.py`, new artifact `results/tables/scrna_spatial_detection.tsv`. Result: all three genes co-detected in 3.3–7.2% of spots. Abstract, Results, Fig 3 (new panel C) and S1 Table now report it; audit check `spatial_artifact_backs_claim` binds claim to artifact.
C2 | MAJOR | R3 | GSE315482 reported as "6 CD45+ scRNA / 4 spatial" and the text implied six scRNA libraries were analysed. In fact only four have deposited matrices; GSM9429343 and GSM9429344 carry `Sample_supplementary_file_1 = NONE`. | VERIFIED against `data/raw/geo_soft/GSE315482_gsm.soft.txt`: 10 `^SAMPLE` blocks, two `NONE` supplementary files. | FIX: Methods and Table 1 now state "10 listed (8 analysable)", name the two samples without data, and separate cell-level from spot-level analysis. New gate `gse315482_accounting` parses the SOFT file rather than trusting prose.
C3 | MAJOR | R1, R5 | The null in GSE302628 was read as near-absence ("showed no response"; Discussion "The principal finding is that it does not [behave reproducibly]"). But the 95% CI (−0.861 to +0.926) still contains the primary-cohort effect (−0.571), so the test cannot exclude the very effect it was meant to replicate. The paper applied to others a standard it did not apply to itself. | VERIFIED arithmetically from `direction_consistency.tsv` and `gse302628_h3_results.tsv`. | FIX: abstract, Results, Table 3 decision, Discussion, limitations, conclusion and cover letter rewritten to state what the interval excludes (decreases larger than 0.86 z units) and what it does not (a moderate decrease). New gate `h3_ci_contains_primary_effect` recomputes the containment and `h3_caveat_stated` requires the caveat to be present.
C4 | MAJOR | R2 | The motivating claim "HIRI studies increasingly interpret mRNA abundance of the three core genes as an oxeiptosis axis" had no supporting citation. Reference [3], the only HIRI bioinformatic citation, does not use these three genes; its key genes are ATF3, TNFAIP3, IL1B and KDM6B. | VERIFIED from the PubMed abstract of PMID 41550926 (efetch). | FIX: the premise is reframed as an untested assumption of the gene-set-intersection template ("to our knowledge it has not been examined"), which requires no practice claim. The verified fact that [3] used GSE12720, GSE14951 and GSE171539 is now used in the Discussion as evidence of dataset circulation, where it is accurate.
C5 | MAJOR | R4 | 6 of 12 references had incomplete or incorrect bibliographic data: [2], [8], [9], [11] lacked volume and pages, [10] lacked volume and carried the e-pub year (2018) rather than the issue year (2019), [3] lacked volume and pages. | VERIFIED against PubMed esummary for each PMID. Note: [3]'s year 2026 is correct (issue date 2026-01-02), so only volume/pages were missing. | FIX: all six completed. New gate `references_complete` requires `year;volume(issue):pages` for all 12 entries, so this class of defect cannot recur silently.
C6 | SHOULD | R1 | 1,000 bootstrap resamples give percentile bounds with non-negligible Monte Carlo error; no precision statement was given. | VERIFIED by recomputation (`scripts/20_bootstrap_stability.py`): largest change in any bound 0.024 z units (GSE12720 AIFM1); primary axis bounds moved by ≤0.005; no interval changed its relation to zero. | FIX: Methods states the 10,000-resample check and points to new S4 Table; frozen 1,000-resample values retained so the audited analysis is not rewritten after the fact.
C7 | SHOULD | R1 | Composite and components were presented as separate corroborating results, although `axis_score` is the mean of the three z-scores. | VERIFIED: KEAP1 contributes −1.080 of the summed −1.713 z units (63%). | FIX: Results states the 63% share and that composite and component are not independent evidence; Discussion adds this as statistical lesson five; Table 4 gains recommendation 7. Gate `composite_contribution` recomputes the share.
C8 | SHOULD | R5 | GSE302628 was found by searching GEO after the first two preregistered tests were null, and that sequence was not disclosed. Pre-registration does not remove selection effects on the body of evidence. | VERIFIED from the project log and `central_config.json` role labels. | FIX: Methods discloses the search and its direction of bias; Discussion lesson six repeats it; Table 4 gains recommendation 6.
C9 | SHOULD | R2 | The IRF8 contrast was described as "genetic context" without stating that all six samples were collected after 1 h ischemia and 12 h reperfusion, i.e. that the contrast is genotype-within-injury, not a response to injury. | VERIFIED from `central_config.json` and the `07_irf8_perturbation.py` docstring. | FIX: Methods and Results state the injury protocol; the abstract's "genetic perturbation" was replaced by "genotype".
C10 | SHOULD | R1 | GSE14951 H2 is a between-group contrast (5 vs 10), not a paired one; the manuscript did not say so, inviting the reader to over-interpret it as an intra-individual reperfusion effect. | VERIFIED in `11_prereg_study2.py` (unpaired 3,003-assignment permutation) and the study-2 report ("非配对设计"). | FIX: Methods, Table 1 and the H2 paragraph now state the contrast is between groups.
C11 | SHOULD | R4 | Fig 1 caption said all eleven cohorts "were verified against official SOFT records", contradicting Methods (ten verified in round one; the eleventh from its preregistration file and GEO record). | VERIFIED by reading the caption and Methods side by side. | FIX: caption rewritten; same wording propagated to `figures_tables_for_manuscript.md`.
C12 | SHOULD | R3, R4 | Delivered manuscript file was named `..._v0.1.md` while its Data Availability pointed to tag v0.2.3 — a version mismatch in the submission package itself. | VERIFIED by listing the submission directory against the DAS text. | FIX: renamed to `oxeiptosis-proxy-reproducibility_submission_v0.3.md` (51 characters), audit and asset scripts, DOCX and checklist updated together.
C13 | SHOULD | R3 | The submission DOCX had no build script: the submitted file could not be regenerated from the repository. For a paper about reproducibility this is a self-inflicted gap. | VERIFIED: no `docx` writer existed in `scripts/`; only the OOXML line-number patcher. | FIX: `scripts/21_build_docx.py` converts the markdown source to DOCX (double spacing, page numbers, four tables, figures left separate); `19_add_line_numbers.py` still adds continuous numbering idempotently. Asset audit now checks DOCX presence, line numbers and table count.
C14 | MINOR | R5 | "Training cohort" implies a fitted model; no parameters are estimated. | VERIFIED by inspection: the score is a fixed mean of three z-scores. | FIX: renamed "primary cohort" throughout (text, tables, figures, cover letter); Table 2 footnote states why it is not a training set. Internal artifacts keep `train` in filenames for audit continuity.
C15 | MINOR | R2 | Table 3 decision for H3 read "opposite direction", which over-reads a +0.039 z-unit point estimate. | VERIFIED: magnitude ≈0.02 SD, CI spans zero. | FIX: decision now "Not supported (null; CI still includes primary effect)"; Results adds that the reversal should not be read biologically.

## Checked and found NOT to be defects (recorded to avoid re-litigating)

- Benjamini–Hochberg q values in the preregistered families are correct step-up values, not a bug. In GSE279693 all four q equal 0.715 because the largest p is 0.715 and the step-up minimum propagates to the smaller p values.
- Permutation p-values are attainable on their assignment grids: 924 for 6 vs 6 (p=0.942 = 870/924), 400 for the 2×2 design (0.215 = 86/400), 3,003 for GSE14951 (0.608 = 1,826/3,003), minimum 0.10 for 3 vs 3.
- The eight-test BH family for the GSE10652 trends is correctly applied: q=0.078 for the three smallest p values including the reported axis trend (p=0.029).
- Adding the spatial analysis left all single-cell numbers unchanged (0.03–0.38%), as expected from a code path that was not modified.
- Reference [3]'s year (2026) is correct; only its volume and pages were missing.

## Round 6 (re-review after fixes)

- R1: C3, C6, C7, C10 addressed; no remaining MAJOR. Minor: the 10,000-resample table could in future replace the 1,000-resample primary — noted, not required.
- R2: C4, C9, C15 addressed; mechanism statements still match Holze 2018 and the parthanatos literature. Accept.
- R3: C1, C2, C12, C13 addressed; clean-clone MANIFEST re-verified at the new tag; audits re-run inside the clone leave the manifest intact. Accept.
- R4: C5, C11 addressed; reference list now complete under Vancouver; SI captions after References; figures separate. Accept.
- R5: C3, C8 addressed; the abstract no longer claims more than the intervals support. Accept.
- Editorial verdict: **Accept**, no MUST-FIX. Carried as optional: (i) promote the 10,000-resample intervals to primary in any future revision; (ii) consider a two-sided equivalence framing with an explicit smallest effect of interest if a larger cohort becomes available.

## Final gate status (v0.3.0)

- `15_manuscript_audit.py` 65/65 PASS; `18_submission_assets_audit.py` 34/34 PASS; `17_figures_tables.py` 13/13 PASS.
- Regression: `05` PASS, `10` 0 failures, `12` 0 failures, `14` 0 failures.
- Clean-clone MANIFEST verified at v0.3.0; all earlier tags retained and not overwritten.
- This is an editorial simulation, not a real journal decision; acceptance rests with PLOS ONE editors and peer reviewers.
