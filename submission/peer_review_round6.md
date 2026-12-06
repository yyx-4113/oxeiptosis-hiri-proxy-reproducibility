# Revision round 6 — reviewer follow-up: bootstrap precision and cohort size

**Trigger.** Two questions raised after round 5: (i) why leave 10,000-resample intervals as a
sensitivity check rather than making them the primary analysis, and (ii) is there really no larger
cohort in the public domain? Both had concrete answers, and both changed the manuscript.

**Date.** 2026-12-06. **Scope.** Statistical precision (R6-1), an additional independent cohort (R6-2),
the version bump to v0.4.0 that follows from them.

---

## R6-1 — 10,000 resamples promoted to the primary analysis

The round-5 response had kept 1,000 resamples as primary and reported 10,000 as a stability check. That
ordering is backwards: 1,000 resamples leave visible Monte Carlo error in the 2.5th and 97.5th
percentiles, so the reported bound is partly an artefact of the resampling count. There was no
computational reason to keep the cheaper setting (the full 40-pair analysis at 10,000 resamples runs in
under 7 s).

**Change.** `config/central_config.json` `bootstrap_n` 1,000 -> 10,000; scripts 04, 06, 07, 09, 11 and 13
rerun; every interval in the manuscript, Table 2, the severity paragraph, the figures and the cover
letter now derives from the 10,000-resample run.

| Anchor | 1,000 (round 5) | 10,000 (v0.4.0) |
|---|---|---|
| Primary axis score | −0.571 (−0.782, −0.368) | −0.571 (−0.779, −0.366) |
| External axis score | −0.253 (−0.509, +0.001) | −0.253 (−0.514, +0.005) |
| KEAP1 primary | −1.080 (−1.334, −0.843) | −1.080 (−1.324, −0.846) |
| AIFM1 primary | −0.687 (−1.048, −0.373) | −0.687 (−1.025, −0.358) |
| Severity between-group | −0.094 (−0.501, 0.307) | −0.094 (−0.518, 0.312) |

No point estimate moved (the data are unchanged) and **no interval changed its relation to zero** — the
external cohort still crosses zero, which is the decision-relevant fact. The 1,000-resample run is
retained in the repository as the convergence comparison (S4 Table), and Methods now states that the
count was raised before submission without changing seed, endpoint or decision rule.

**Gate consequence.** Two checks (`iri_ci_low`, `iri_ci_high`) had the old bounds hard-coded and failed
when the recompute moved them. That is the same defect class recorded in the round-5 lessons: a
hard-coded expectation protects a stale number. Both now read `iri_severity_stratification.tsv` and
`central_config.json`, so the expectation follows the artifact.

## R6-2 — a larger independent cohort exists, and it does not rescue the proxy

The round-5 claim that cohorts were small was based on the eleven frozen datasets, not on a fresh
search. A systematic GEO query (`gds`, 230 series matching hepatic/liver ischemia-reperfusion +
transplantation, sorted by sample count) returned GSE228783: "Inter-patient heterogeneity in the hepatic
ischemia-reperfusion injury transcriptome", a SuperSeries of two paired human cohorts on GPL13667
(HG-U219):

| SubSeries | Site | Samples | Patients | Design |
|---|---|---|---|---|
| GSE228781 | Erasmus MC | 69 | 11 | intraoperative samples during Pringle manoeuvre, minutes 0–360 |
| GSE228782 | Medical University Graz | 83 | 21 | four ordinal time points |

152 samples and 32 listed patients is more paired human material than the entire frozen set. So the
study now includes it — **as a post hoc extension, not as replication**.

**Protection against the obvious objection.** The cohort was found after the primary and preregistered
results were known. To keep that from becoming a licence to fish, `preregistration/preregistration_study4.md`
was written and hashed before any expression value was read (only metadata was inspected, to confirm the
design could be paired). It fixes the probe rule (highest mean expression, six candidate probes), the
baseline, the endpoint (last post-baseline point per patient), replicate averaging, the two-sided exact
sign-flip permutation over all 2^n patterns, 10,000-resample intervals, BH across the two subseries, and
the decision rule. Labels in GSE228781 carrying a `w` suffix were excluded from endpoint selection
because their unit is undefined in the deposited metadata.

**Result.**

| Subseries | Pairs | Change | 95% CI | exact sign-flip p | BH q |
|---|---|---|---|---|---|
| GSE228781 | 10 | −0.594 | (−1.753, +0.178) | 0.348 | 0.348 |
| GSE228782 | 20 | +0.176 | (−0.163, +0.498) | 0.321 | 0.348 |

The two cohorts disagree in sign, neither interval excludes zero, and a larger sample did not narrow the
disagreement into a signal. Two patients contribute no pair (GSE228781 patient 5 has a baseline sample
only; GSE228782 "pat 3" has no baseline) and both are named in `study4_exclusions.tsv` rather than
silently dropped.

**Honest limits now stated in the paper.** These are warm-ischaemia resection samples, not cold-ischaemia
transplants; the Graz time points are unlabelled ordinals, so the endpoint is "last available sample"
rather than a defined biological stage; and the cohort's evidential weight rests on the hashed plan, not
on the original preregistration. The GSE228781 interval still admits a decrease of up to 1.75 z units, so
a moderate effect is not excluded — what is not supported is a reproducible direction.

## Consequences for the manuscript

- Abstract 299 words (limit 300); the post hoc cohorts are declared in the abstract rather than only in
  Results, because a reader who stops at the abstract should still know the ordering.
- Table 1 gains two rows and states that they are post hoc; Table 3 gains H4a/H4b with their own BH
  family of two; Fig 2 gains two rows; Table 4 gains recommendation 8 (hash the plan when a larger cohort
  is found after a null); S5 Table carries the probe mapping, exclusions, per-gene estimates and the
  CRC-metastasis sensitivity analysis.
- Data Availability lists GSE228781/GSE228782 and points to tag v0.4.0.

## Verification

| Gate | Result |
|---|---|
| `15_manuscript_audit.py` | 75/75 PASS (4 new Study 4 checks: numbers vs artifact, post hoc labelling, accession listing, patient accounting, prereg hash) |
| `18_submission_assets_audit.py` | 36/36 PASS (Table 1 now 13 rows; Table 3 rows traced to Study 4 table; Table 4 has 8 items) |
| `17_figures_tables.py` | 17/17 PASS; Fig 2 redrawn with 7 rows, visually checked |
| `22_prereg_study4.py` | all internal checks PASS; 2 subseries, 10 and 20 pairs |
| DOCX | rebuilt from md by `21_build_docx.py`, line numbers by `19`, two consecutive builds byte-identical |
| Clean clone of v0.4.0 | MANIFEST verified after running the audits and rebuilding the DOCX |

## What this round did not do

- It did not change any preregistered decision, and it did not re-open H1–H3.
- It did not pool the two subseries, which would have inflated n by treating sites as exchangeable.
- It did not adopt a TOST equivalence framework; with the GSE228781 interval spanning 1.9 z units, an
  equivalence margin wide enough to be rejectable would be too wide to be informative. That remains the
  right analysis once a cohort with more paired patients exists.
