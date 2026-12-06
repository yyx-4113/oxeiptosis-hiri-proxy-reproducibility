# Peer Review — Round 1 (editorial simulation, 2026-12-06)

Manuscript: `oxeiptosis-proxy-reproducibility_submission_v0.1.md`
Convened by: handling editor (AI-assisted simulation; not a real journal decision).
Reviewers: R1 statistical methodology, R2 cell-death mechanism & literature,
R3 reproducibility/data audit, R4 PLOS ONE editorial compliance.

All four reviewers returned **Major revision**. Below: consolidated critiques,
independent verification by the editor, and disposition. "Verified" means the
editor reproduced the problem from source files, not merely relayed reviewer text.

## Consolidated critiques and disposition

ID | Sev | Source | Critique (short) | Editor verification | Disposition
---|---|---|---|---|---
A1 | MAJOR | R3 | MANIFEST SHA256 records local CRLF bytes; git blob is LF. Clean clone at v0.1.3: 56/109 PASS, 53 FAIL. Manuscript DAS points to v0.1.3 → not reproducible. | VERIFIED: clean `git clone` + checkout v0.1.3 → 53/109 FAIL; failing file 827 bytes LF vs local 832 bytes CRLF. Root cause: `16_build_repro_repo.py` uses `shutil.copy2` and hashes worktree bytes; `.gitattributes * -text` gives CRLF worktree / LF blob on Windows. | FIX: normalise all distributed text files to LF before hashing; rebuild; new tag v0.2.0; update DAS + cover letter + checklist to v0.2.0; verify MANIFEST in clean clone. Keep v0.1.x tags untouched (do not overwrite). |
A2 | MAJOR | R3 | `README.md` reproduction commands run from repository root fail in clean clone: `15_manuscript_audit.py` and `18_submission_assets_audit.py` read manuscript from parent of repo root (`PROJECT / "oxeiptosis-...md"`), which does not exist after clone. | VERIFIED: clean clone `python scripts/15_manuscript_audit.py` → FileNotFoundError for sibling path. | FIX: make audit scripts resolve manuscript from repo-local `manuscript/` when parent copy absent; copy any other externally-referenced inputs into repo or document them as prerequisites. Add a `verify_reproduction.sh`/CI smoke test. |
A3 | MAJOR | R3 | "Independent audit recalculated from raw source files using different implementation paths" overstated: `10_round2_audit.py` uses intermediate tables; `12_study2_audit.py` probe selection uses analysis output. | VERIFIED by reading code. | FIX: either (a) implement truly independent raw-data recomputation for at least one headline statistic per stream, or (b) soften wording to "cross-checks using alternative code paths on frozen intermediate artifacts". Prefer (a) for at least H3 (the decisive negative result). |
A4 | MAJOR | R3 | Manuscript says 11 GEO series verified against SOFT; `data_manifest.tsv` has 10 (GSE302628 absent). | VERIFIED: manifest lacks GSE302628. | FIX: add GSE302628 row to manifest with URL/checksum, or state in manuscript that GSE302628 provenance is from frozen preregistration rather than the same manifest. |
A5 | MAJOR | R1 | H1 bootstrap-CI vs exact-permutation conflict handling described "as preregistered", but prereg files do not contain that rule. | VERIFIED: prereg_study2 §4/§5 no bootstrap/permutation precedence rule. | FIX: remove "as preregistered" claim; label the precedence rule as a documented analysis decision made in the audit clarification (`clarification_zscore.md` is about z input, not precedence — add a short dated decision note and hash it). |
A6 | MAJOR | R1 | `04_axis_score.py` reuses identical bootstrap seed/index stream across all metrics; manuscript says "each metric received its own bootstrap resampling" (shared seed = shared indices). | VERIFIED: `paired_stats` calls `np.random.default_rng(SEED)` for every metric with same SEED. | FIX: derive per-metric seeds deterministically (e.g. SEED + metric hash) and recompute all CIs; update manuscript CI numbers if changed; re-run audit. |
A7 | MAJOR | R1 | Age interaction permutation in `06_age_timecourse.py` permutes treatment labels within age strata and tests a "no treatment effect" null, not the "age×treatment interaction" null. | VERIFIED: `exact_interaction` permutes treatment within strata; null distribution is of `effect(old)−effect(young)` under shuffled treatment, which does test interaction if treatment effects are null in both strata; but manuscript's phrasing "age-by-reperfusion interaction" with exact p=0.310 needs the null stated explicitly. Partial: the statistic is interaction, the null is exchangeability of treatment within stratum. | FIX: state the exact null in Methods and Results; add a sensitivity analysis using a residual-permutation or bootstrap interaction CI; do NOT change the headline if direction unchanged. |
A8 | MAJOR | R2 | Cohort provenance citation [10] is a PGAM5–mitophagy paper, not a source for the listed cohorts; several GEO series lack a corresponding original publication. | VERIFIED by reviewer literature lookup; plausible. | FIX: map each GSE to its actual original publication; where GEO has no citation, say so explicitly rather than implying [8–12] cover all. |
A9 | MAJOR | R2 | GSE315482 listed as human in Results text but mouse in Table 1 and SOFT. | VERIFIED: manuscript line 31 lists it under both human and mouse; SOFT says Mus musculus, n=10. | FIX: remove from human list; state mouse only. |
A10 | MAJOR | R2 | Wet-lab protocol: n contradiction (§1 n=12 or n=6 vs §3.1 n=3), and "if p-AIFM1 not decreased then proxy invalid" is conceptually wrong. | VERIFIED. | FIX: align n across sections (n=12 confirmatory / n=6 pilot throughout); reword inference: protein endpoint tests pathway activity, not validity of a transcript proxy; a negative protein result means no evidence of oxeiptosis activation at that time point/cell type. |
A11 | MAJOR | R4 | SI figure/table legends placed before References; PLOS ONE requires Supporting Information captions after References. | VERIFIED against reviewer's fetched guidelines. | FIX: move SI section after References. |
A12 | MAJOR | R4 | Figs 3/4 and Table 3 lack in-text citations. | VERIFIED. | FIX: add explicit "(Fig 3)", "(Fig 4)", "(Table 3)" in Results. |
A13 | MAJOR | R4 | Abstract says "Two hypotheses were preregistered" but H1–H3b (4 tests, 3 families) are reported. | VERIFIED. | FIX: state "Three preregistered hypotheses (H1–H3) plus one exploratory comparison (H3b), frozen before their respective out-of-sample analyses." |
A14 | MAJOR | R4 | GSE315482 misclassified as human (same as A9). | VERIFIED. | FIX: same as A9. |
A15 | SHOULD | R4 | PLOS ONE requires Human Participants Research Checklist for studies using human data; authors should state exemption rationale. | VERIFIED from guidelines. | FIX: add a short statement in Methods (public de-identified GEO data, no direct human participation, checklist completed with "not applicable" items) and add the checklist file to repo. |
A16 | SHOULD | R4 | Cover letter contains "I have no graduate-degree title..." — unnecessary self-disclosure. | VERIFIED. | FIX: delete that sentence; simply sign as Yongxin Yang. |
A17 | SHOULD | R4 | Abstract undefined abbreviations ROS/GEO; DAS lacks repository name/licence/DOI. | VERIFIED. | FIX: define on first use; enrich DAS with repo name, licence (MIT), Zenodo DOI if/when minted (not yet — omit rather than fabricate). |
A18 | SHOULD | R1 | "Direction consistent" in Table 2 = sign only, not statistical support; q-values across different BH families not comparable. | VERIFIED. | FIX: rename column to "same_sign" and add footnote; note q-family scope in Table 3 caption. |
A19 | SHOULD | R2 | [3] year mismatch (2025 vs 2026); [12] missing journal/volume/pages. | VERIFIED by reviewer. | FIX: verify via PubMed and correct. |
A20 | SHOULD | R2 | Single-cell co-detection low could reflect dropout/depth, not necessarily low pathway activity. | VERIFIED manuscript wording is cautious. | FIX: add one sentence explicitly attributing part of the low rate to dropout/sequencing depth. |
A21 | NICE | R2 | Reporting recommendations too generic; add PCD-specific items (PARP1/PAR, S116A/S116D rescue, NRF2/PGAM5 controls). | — | PARTIAL: add to wet-lab protocol optional controls, not to manuscript main recommendations (would broaden scope). |

## Round-1 gate after fixes

- manuscript audit 58/58 PASS; submission assets audit 31/31 PASS; key stats independently recomputed.
- Clean-clone MANIFEST 100% PASS at new tag.
- No reviewer MAJOR left unresolved without documented justification.
