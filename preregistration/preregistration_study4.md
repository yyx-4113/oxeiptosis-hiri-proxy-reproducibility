# Pre-registration — Study 4 (added in revision; NOT part of the original H1–H3 freeze)

**Status:** analysis plan frozen before any expression value from GSE228781/GSE228782
was read. Metadata (sample counts, patient identifiers, time-point labels, platform)
was inspected before freezing, because a cohort is only eligible if its design can be
paired; expression values were not. This file is committed before
`scripts/22_prereg_study4.py` is first executed, and its SHA256 is recorded in
`results/audit/prereg_study4_freeze.json`.

**Why this cohort is not in the original pre-registration.** H1–H3 were frozen on
2026-11-27 over the eleven cohorts then identified. GSE228783 (SuperSeries of
GSE228781 and GSE228782) was found during the fifth-round review, after the primary
results were known. It is therefore reported as a *post hoc independent cohort with a
frozen analysis plan*, which is weaker evidence than H3 and is labelled as such
throughout. The availability of a larger cohort after a null result is exactly the
sequence that invites selective reporting, so the ordering is disclosed in Methods and
in the Results.

## Cohort

| SubSeries | Site | Samples | Patients | Time points | Platform |
|---|---|---|---|---|---|
| GSE228781 | Erasmus MC, Rotterdam | 69 | 11 | minutes during Pringle manoeuvre: 0, 30, 60, 120, 180, 360 (+ variants carrying a `w` suffix) | GPL13667 (HG-U219) |
| GSE228782 | Medical University Graz | 83 | 21 | ordinal 0–3 | GPL13667 (HG-U219) |

All samples are non-malignant liver tissue from patients undergoing liver resection;
the `disease` field records the indication (CRC metastasis, HCC, CCC, other) and is
not a property of the sampled tissue.

## Hypothesis H4

In paired human liver samples, the three-gene oxeiptosis axis score (mean of
within-subseries z-scores for KEAP1, PGAM5 and AIFM1) is **lower at the last
post-baseline time point than at baseline**.

Direction is prespecified from the primary cohort (decrease after transplantation).
A significant decrease supports directional reproducibility of the proxy; it does not
establish oxeiptosis activity, because the pathway's decisive events are
post-translational.

## Endpoints and rules (frozen)

1. **Probe mapping:** one probe per gene, chosen by highest mean expression across the
   subseries; ties broken by lowest probe identifier. Mapping is written to
   `results/tables/study4_probe_mapping.tsv` before scoring.
2. **Scoring:** z-score each gene across all samples of a subseries, then average the
   three z-scores. No batch correction; the two subseries are scored and tested
   separately and are never pooled.
3. **Baseline:** GSE228781 time point `0`; GSE228782 ordinal `0`.
4. **Endpoint:** the last post-baseline time point available for that patient. For
   GSE228781 only labels that parse as an integer number of minutes are eligible, so
   labels carrying a `w` suffix are excluded from endpoint selection (unit undefined in
   the deposited metadata) but not from the z-score reference set.
5. **Replicates:** if a patient has more than one sample at the same time point, the
   mean is used, so every patient contributes exactly one paired difference.
6. **Primary test:** two-sided exact sign-flip permutation on the patient-level paired
   differences (all 2^n sign patterns enumerated). Alpha 0.05. Benjamini–Hochberg
   across the two subseries.
7. **Interval:** 10,000-resample bootstrap CI of the mean paired difference, percentile
   method, seed from `config/central_config.json` offset by subseries.
8. **Secondary (reported, not decisive):** Wilcoxon signed-rank, Cohen's dz, and the
   per-gene paired differences.
9. **Sensitivity:** restriction to `disease: CRC Met`, the only indication present in
   both subseries.
10. **Stopping/decision rule:** H4 is called supported only if the exact two-sided
    p<0.05 and the 95% CI excludes zero in the same subseries; support in one subseries
    and not the other is reported as inconsistent and does not count as replication.
11. **No data-driven exclusions.** Samples are not removed for expression outliers,
    and the endpoint is not switched after inspecting the result.

## What would falsify the proxy's directional reproducibility

A null or opposite-direction result in both subseries. A null in one subseries and a
decrease in the other is ambiguous and will be reported as such without adjudication.
