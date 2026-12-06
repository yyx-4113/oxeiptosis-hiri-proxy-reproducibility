<!-- Paste each block after its first in-text citation. Figures stay as separate uploaded files. -->
## Table 1. Cohorts included after GEO metadata verification
| GSE | Species | Platform | n | Groups | Use |
|---|---|---|---|---|---|
| GSE151648 | Homo sapiens | GPL21290 | 80 | 40 pre / 40 post (23 IRI+ / 17 IRI- patients) | Training; paired + IRI severity |
| GSE12720 | Homo sapiens | GPL570 | 63 | 21 donor / 21 pre / 21 post | External direction check |
| GSE14951 | Homo sapiens | GPL570 | 15 | 5 donor / 5 normal / 5 reperfused-2h | Sensitivity / prereg H2 |
| GSE171539 | Homo sapiens | GPL20795 | 3 | 3 samples (1 per time point) | scRNA localization |
| GSE189539 | Homo sapiens | GPL24676 | 8 | 4 before LT / 4 after LT | scRNA descriptive |
| GSE315482 | Mus musculus | GPL24247 | 10 | 6 CD45+ scRNA / 4 spatial | scRNA + spatial descriptive |
| GSE171982 | Mus musculus | GPL24247 | 6 | 3 WT / 3 IRF8-cKO | Genetic context (IRF8-cKO) |
| GSE279693 | Mus musculus | GPL28330 | 12 | 3 each: ND/HFD x Sham/IRI | Prereg H1 (diet x IRI) |
| GSE10652 | Mus musculus | GPL5759 | 24 | 3 each: young/old x sham/30/60/90 min ischemia | Ischemia duration trend |
| GSE10654 | Mus musculus | GPL5759 | 12 | 3 each: young/old x sham/90 min ischemia + 1 h reperfusion | Age x reperfusion interaction |
| GSE302628 | Mus musculus | GPL24247 (RNA-seq) | 18 | 6 sham / 6 IR / 6 IR+oridonin | Prereg H3 (out-of-sample) |

## Table 2. Training versus external validation for all five metrics
| Metric | Train n | Train effect | Train 95% CI | Train p | Train dir. | Val n | Val effect | Val 95% CI | Val p | Val dir. | Consistent |
|---|---|---|---|---|---|---|---|---|---|---|---|
| axis_score | 40 | -0.571 | (-0.778, -0.363) | 4.372e-06 | down | 21 | -0.253 | (-0.521, +0.013) | 0.07791 | down | True |
| KEAP1 (z) | 40 | -1.080 | (-1.325, -0.838) | 8.596e-11 | down | 21 | -0.626 | (-1.027, -0.204) | 0.008417 | down | True |
| PGAM5 (z) | 40 | +0.054 | (-0.180, +0.321) | 0.6723 | up | 21 | +0.360 | (-0.119, +0.834) | 0.1516 | up | True |
| AIFM1 (z) | 40 | -0.687 | (-1.026, -0.345) | 0.0002756 | down | 21 | -0.493 | (-0.932, -0.133) | 0.01978 | down | True |
| directional_proxy (sensitivity) | 40 | +0.113 | (-0.007, +0.234) | 0.07321 | up | 21 | -0.075 | (-0.294, +0.136) | 0.5228 | down | False |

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
Fig 1. Study flow. Eleven GEO cohorts were verified against official SOFT records, scored with a frozen three-gene GMT, analysed in three streams (directional consistency; severity/age/genetic context and single-cell localization; preregistered out-of-sample tests), and checked by independent recalculation. RNA-level scores are descriptive predictions requiring protein-level validation.
Fig 2. Forest plot of axis-score effects with 95% confidence intervals across the training cohort, the external cohort and the three preregistered contrasts. Effects are in within-cohort z-score units; intervals crossing zero indicate that the data do not distinguish the effect from no change.
Fig 3. Single-cell detection of the three core genes. Left: percentage of cells with at least one detected core gene. Right: percentage of cells with all three core genes detected. Co-detection is below 0.4% in every dataset/group, so whole-population z-scores are dominated by undetected values.
Fig 4. GSE302628 model-response control. Left: classical inflammatory injury markers increased in IR versus sham (log2 FPKM+1 differences). Right: the transcriptional proxy showed essentially no change (IR minus sham +0.039, exact permutation p=0.942, BH q=0.942). The negative proxy result is not explained by a failed IR model.
