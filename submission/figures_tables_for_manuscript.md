<!-- Paste each block after its first in-text citation. Figures stay as separate uploaded files. -->
## Table 1. Cohorts included after GEO metadata verification
| GSE | Species | Platform | n | Groups | Use |
|---|---|---|---|---|---|
| GSE151648 | Homo sapiens | GPL21290 | 80 | 40 pre / 40 post (23 IRI+ / 17 IRI- patients) | Primary; paired + IRI severity |
| GSE12720 | Homo sapiens | GPL570 | 63 | 21 donor / 21 pre / 21 post | External direction check |
| GSE14951 | Homo sapiens | GPL570 | 15 | 5 donor / 5 normal / 5 reperfused-2h | Sensitivity / prereg H2 |
| GSE171539 | Homo sapiens | GPL20795 | 3 | 3 samples (1 per time point) | scRNA localization |
| GSE189539 | Homo sapiens | GPL24676 | 8 | 4 before LT / 4 after LT | scRNA descriptive |
| GSE315482 | Mus musculus | GPL24247 | 10 listed (8 analysed) | 4 of 6 scRNA with matrices (2 sham / 2 IR); 2 scRNA without data; 4 spatial | scRNA (cell) + spatial (spot) descriptive |
| GSE171982 | Mus musculus | GPL24247 | 6 | 3 WT / 3 IRF8-cKO | Genetic context (IRF8-cKO) |
| GSE279693 | Mus musculus | GPL28330 | 12 | 3 each: ND/HFD x Sham/IRI | Prereg H1 (diet x IRI) |
| GSE10652 | Mus musculus | GPL5759 | 24 | 3 each: young/old x sham/30/60/90 min ischemia | Ischemia duration trend |
| GSE10654 | Mus musculus | GPL5759 | 12 | 3 each: young/old x sham/90 min ischemia + 1 h reperfusion | Age x reperfusion interaction |
| GSE302628 | Mus musculus | GPL24247 (RNA-seq) | 18 | 6 sham / 6 IR / 6 IR+oridonin | Prereg H3 (out-of-sample) |

## Table 2. Primary versus external cohort for all five metrics
| Metric | Primary n | Primary effect | Primary 95% CI | Primary p | Primary dir. | External n | External effect | External 95% CI | External p | External dir. | Consistent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| axis_score | 40 | -0.571 | (-0.782, -0.368) | 4.372e-06 | down | 21 | -0.253 | (-0.509, +0.001) | 0.07791 | down | True |
| KEAP1 (z) | 40 | -1.080 | (-1.334, -0.843) | 8.596e-11 | down | 21 | -0.626 | (-1.002, -0.190) | 0.008417 | down | True |
| PGAM5 (z) | 40 | +0.054 | (-0.203, +0.306) | 0.6723 | up | 21 | +0.360 | (-0.092, +0.829) | 0.1516 | up | True |
| AIFM1 (z) | 40 | -0.687 | (-1.048, -0.373) | 0.0002756 | down | 21 | -0.493 | (-0.874, -0.110) | 0.01978 | down | True |
| directional_proxy (sensitivity) | 40 | +0.113 | (-0.007, +0.220) | 0.07321 | up | 21 | -0.075 | (-0.286, +0.147) | 0.5228 | down | False |

## Table 3. Preregistered out-of-sample hypotheses
| H | Contrast | Prediction | Effect | 95% CI | p | q | Decision |
|---|---|---|---|---|---|---|---|
| H1 | GSE279693 high-fat x IRI interaction | Lower axis score with high-fat diet after IRI | -0.717 | (-1.565, +0.184) | 0.2150 | 0.7150 | Direction hint only |
| H2 | GSE14951 reperfused-2h vs donor/normal | Lower axis score after reperfusion | -0.185 | (-0.717, +0.386) | 0.6081 | 0.6081 | Direction hint only |
| H3 | GSE302628 IR vs sham (out-of-sample) | Lower axis score after IR | +0.039 | (-0.861, +0.926) | 0.9416 | 0.9416 | Not supported; opposite direction |
| H3b | GSE302628 IR+oridonin vs IR (exploratory) | Oridonin reverses the predicted decrease | -0.434 | (-1.205, +0.304) | 0.3203 | 0.5772 | Not supported |

## Table 4. Reporting recommendations supported by this study
| # | Recommendation |
|---|---|
| 1 | Distinguish transcript abundance from pathway activity; do not claim activity for post-translationally regulated pathways |
| 2 | Preregister hypotheses, endpoints and decision rules before inspecting validation data |
| 3 | Report effect sizes with intervals appropriate to sample size; use exact permutation for small n |
| 4 | Check classical injury or pathway readouts so a negative result is not attributable to failed modeling |
| 5 | Deposit frozen gene sets, checksums and scripts for independent reproduction |

## Figure captions (place in manuscript after first in-text citation)
Fig 1. Study flow. Eleven GEO cohorts were identified from official SOFT records; ten were verified in the first-round metadata audit and the eleventh from its frozen preregistration file and GEO record. All were scored with a frozen three-gene GMT and analysed in three streams (directional consistency; severity, age, genetic context and single-cell or spatial localization; preregistered out-of-sample tests), with independent recalculation of key statistics. RNA-level scores are descriptive predictions requiring protein-level validation.
Fig 2. Forest plot of axis-score effects with 95% confidence intervals across the primary cohort, the external cohort and the three preregistered contrasts. Effects are in within-cohort z-score units; intervals crossing zero indicate that the data do not distinguish the effect from no change.
Fig 3. Detection of the three-gene transcriptional proxy at single-cell and spatial resolution. (A) Percentage of single cells with at least one detected core gene. (B) Percentage of single cells with all three core genes detected; co-detection is below 0.4% in every dataset and group. (C) Percentage of Visium spots with all three genes detected in four sections of GSE315482 (3.3-7.2%). A spot is multicellular, so panel C is not comparable with panels A and B.
Fig 4. GSE302628 model-response control. Left: classical inflammatory injury markers increased in IR versus sham (log2 FPKM+1 differences). Right: the transcriptional proxy showed essentially no change (IR minus sham +0.039, exact permutation p=0.942, BH q=0.942). The negative proxy result is not explained by a failed IR model.
