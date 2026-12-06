# Study 4 — paired human cohorts (GSE228781 / GSE228782)

Plan frozen in `preregistration/preregistration_study4.md` before expression values were read.
The two subseries are scored and tested separately. H4 predicted a **decrease** from baseline to the last post-baseline time point.

| Subseries | Patients | Mean change | 95% CI | Cohen's dz | exact sign-flip p | BH q | Supported |
|---|---|---|---|---|---|---|---|
| GSE228781 | 10 | -0.594 | (-1.753, +0.178) | -0.345 | 0.3477 | 0.3477 | no |
| GSE228782 | 20 | +0.176 | (-0.163, +0.498) | +0.225 | 0.3208 | 0.3477 | no |

## Per gene and CRC-Met sensitivity

| Subseries | Metric | n | Mean change | 95% CI | Wilcoxon p |
|---|---|---|---|---|---|
| GSE228781 | KEAP1 | 10 | -0.942 | (-2.069, -0.114) | 0.1602 |
| GSE228781 | PGAM5 | 10 | +0.148 | (-0.872, +1.150) | 0.9219 |
| GSE228781 | AIFM1 | 10 | -0.989 | (-2.565, -0.097) | 0.0273 |
| GSE228781 | SENS_CRC_Met | 10 | -0.594 | (-1.736, +0.169) | 0.4922 |
| GSE228782 | KEAP1 | 20 | +0.247 | (-0.144, +0.621) | 0.1327 |
| GSE228782 | PGAM5 | 20 | +0.352 | (-0.121, +0.798) | 0.1140 |
| GSE228782 | AIFM1 | 20 | -0.073 | (-0.545, +0.397) | 0.6477 |
| GSE228782 | SENS_CRC_Met | 12 | +0.211 | (-0.221, +0.622) | 0.3394 |

## Caveats recorded with the result
- Time-point semantics are deposited as minutes (GSE228781) or ordinals (GSE228782); for GSE228782 the ordinal labels are not self-describing without the source publication.
- GSE228781 labels carrying a `w` suffix were excluded from endpoint selection under frozen rule 4.
- Two of the 32 listed patients contribute no usable pair: GSE228781 patient 5 has a baseline sample only, and GSE228782 'pat 3' has no baseline sample. Both are named in results/tables/study4_exclusions.tsv; the analysed counts are 10 and 20.
- These are warm-ischaemia resection samples, not cold-ischaemia transplant samples; they test the proxy's behaviour under ischaemia, not transplant biology.
- The cohort was identified after the primary results were known and is reported as a post hoc extension, not as part of the frozen H1-H3 set.
