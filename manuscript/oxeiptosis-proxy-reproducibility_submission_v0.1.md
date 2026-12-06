# Reproducibility of a three-gene transcriptional proxy for oxeiptosis across hepatic ischemia–reperfusion cohorts

**Short title:** Three-gene oxeiptosis proxy reproducibility

**Article type:** Research Article (methods and reproducibility assessment)

**Author:** Yongxin Yang

**Affiliation:** The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China

**Correspondence:** 960856791@qq.com

---

## Abstract

Oxeiptosis is a reactive-oxygen-species (ROS)-induced, caspase-independent cell death pathway whose decisive molecular events—PGAM5-mediated dephosphorylation of AIFM1 at Ser116 and dissociation of the KEAP1–PGAM5 complex—are post-translational and therefore not directly observable in transcriptomic data. Despite this, hepatic ischemia–reperfusion injury (HIRI) studies increasingly interpret messenger RNA abundance of the three core genes KEAP1, PGAM5 and AIFM1 as an "oxeiptosis axis". We asked whether this three-gene transcriptional proxy is reproducible and statistically robust across independent HIRI cohorts. We analysed eleven cohorts from the Gene Expression Omnibus (GEO) spanning human and mouse bulk, single-cell and spatial transcriptomes. Three hypotheses (H1–H3) and one exploratory comparison (H3b) were preregistered and frozen before their respective out-of-sample analyses. Scores were computed as within-cohort z-score averages; inference used exact or Monte Carlo permutation, per-metric bootstrap confidence intervals and Benjamini–Hochberg correction, with independent recalculation of key statistics. In the training cohort (GSE151648, 40 paired samples) the proxy decreased after transplantation (mean −0.571, 95% CI −0.782 to −0.368), and the direction was concordant in an external cohort (GSE12720, 21 pairs; −0.253, 95% CI −0.509 to +0.001) although its interval crossed zero. No association was detected with IRI severity, age, or genetic perturbation. In a preregistered, previously unanalysed cohort with verified successful ischemia–reperfusion modeling (GSE302628, n=6 per group), the proxy showed no response (IR minus sham +0.039, exact permutation p=0.942). In single-cell data, all three genes were simultaneously detected in only 0.03–0.38% of cells. These results do not support the reproducibility of a three-gene transcriptional proxy as an indicator of oxeiptosis activity in HIRI. We recommend that transcriptomic cell-death studies distinguish transcriptional proxies from pathway activity, preregister hypotheses, and report exact small-sample inference alongside effect sizes. All findings are observational predictions and require protein-level experimental validation.

---

## Introduction

Hepatic ischemia–reperfusion injury (HIRI) is a central determinant of graft outcomes after liver transplantation and resection, and oxidative stress is a well-established driver of its inflammatory and cell-death cascades [1,2]. In recent years, transcriptome-based studies of HIRI have increasingly adopted a recurring template: a programmed cell death (PCD) gene set intersected with differentially expressed genes, followed by machine-learning signature construction, immune infiltration analysis and molecular docking [3]. This template has been applied to multiple PCD modalities, including metabolic cell death [3]. Its breadth has outpaced scrutiny of whether the resulting gene signatures actually report the underlying cell-death pathway.

Oxeiptosis was defined by Holze and colleagues in 2018 as a ROS-induced, caspase-independent apoptosis-like cell death pathway [4]. Mechanistically, oxidative modification of KEAP1 releases PGAM5, which dephosphorylates AIFM1 at Ser116; AIFM1 remains mitochondrial, and cell death proceeds independently of caspases [4,5]. This distinction matters: AIFM1 nuclear translocation with DNA fragmentation is the hallmark of parthanatos, a different PCD modality [6,7], and the two mechanisms must not be conflated. Because the decisive events of oxeiptosis are a post-translational modification and a protein–protein dissociation, messenger RNA abundance of KEAP1, PGAM5 and AIFM1 cannot by itself demonstrate that the pathway is active. Any score built from these three transcripts is a transcriptional proxy, not a measurement of pathway activity.

Nevertheless, three-gene "oxeiptosis signatures" are being used in transcriptomic studies as though they indexed pathway activity. Whether such a proxy behaves consistently across cohorts, and whether it can survive appropriate small-sample statistical inference, has not been systematically evaluated. Here we address that question directly. Rather than asking whether oxeiptosis contributes to HIRI—a biological claim that transcriptomics cannot adjudicate—we ask whether the three-gene transcriptional proxy is reproducible and statistically robust across independent HIRI cohorts. We report all analyses, including those that failed to support our preregistered hypotheses, and provide an audit trail linking every reported number to a source artifact.

## Materials and Methods

### Study design and data sources

This study is a retrospective, multi-cohort methodological evaluation of publicly available transcriptomic datasets. No new patient samples or animal experiments were generated; ethical approval was therefore not required. Eleven GEO series were analysed (Fig 1, S1 Table). Ten were included after metadata verification against official NCBI GEO SOFT records, which confirmed sample numbers, platforms and group labels. The eleventh, GSE302628, was introduced later as an out-of-sample cohort and was characterised from its frozen preregistration file and its own GEO record rather than from the first-round metadata audit; its model validity was checked directly from expression data (see Results). Where an original publication could be verified we cite it: GSE151648 [8], GSE171539 [9]. Reference [10] is a mechanistic study of the PGAM5 axis and is not a cohort source; other verified cohort sources are GSE279693 [11] and the GSE10652/GSE10654 age series [12]. The remaining series (GSE12720, GSE14951, GSE189539, GSE315482, GSE171982 and GSE302628) are identified by their GEO SOFT records alone (titles and accessions in S1 Table). This distinction is stated explicitly to avoid implying provenance that we did not verify. Human cohorts comprised GSE151648 (bulk RNA-seq; 80 samples, 40 pre-/40 post-transplant pairs; 23 IRI-positive and 17 IRI-negative patients), GSE12720 (array, GPL570; 63 samples forming 21 donor/pre/post triplets), GSE14951 (array, GPL570; 5 donor, 5 normal and 5 reperfused-2h samples), and single-cell series GSE171539 (3 samples) and GSE189539 (8 samples). Mouse cohorts comprised GSE10652, GSE10654, GSE171982, GSE279693, GSE302628 and the mouse spatial/single-cell series GSE315482 (Table 1). Because all human data were de-identified public records and no participants were recruited or directly studied, ethical approval was not required; the PLOS ONE Human Participants Research Checklist was completed with the corresponding items marked not applicable (S3 File). Full details are in Table 1, S1 Table and in the metadata audit report (S2 File).

**Table 1. Cohorts included after GEO metadata verification.** Groups are taken from official SOFT characteristics; the GSE302628 row is from the frozen preregistration file. n denotes samples, not independent patients.

| GSE | Species | Platform | n | Groups | Use in study |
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

**Fig 1. Study flow.** Eleven GEO cohorts were verified against official SOFT records, scored with a frozen three-gene GMT, analysed in three streams (directional consistency; severity/age/genetic context and single-cell localization; preregistered out-of-sample tests), and checked by independent recalculation. RNA-level scores are descriptive predictions requiring protein-level validation.

A crucial caveat was established during metadata review: GSE12720 was designed to compare living- versus deceased-donor grafts, not as a dedicated IRI cohort. Its pre/post pairs therefore provide only limited external validation. Similarly, GSE189539's merged count matrix contains no sample-identity column, precluding pseudobulk grouping; GSE171539 contains one sample per time point, so cells are not independent biological replicates.

### Gene set definition and provenance

The gene set was defined a priori as the three core genes of the oxeiptosis axis: KEAP1, PGAM5 and AIFM1. Human and mouse Ensembl identifiers were obtained from MyGene (query URLs and results recorded in the mapping table; S2 File); they were not taken from memory. The frozen GMT files and their SHA256 checksums are provided in S2 File. This is a study-defined gene set, not an MSigDB collection; we found no official MSigDB oxeiptosis gene set at the time of analysis. Probe-level mapping for GPL570 and GPL5759 used the highest-mean-expression probe per gene across all samples of the respective cohort, with probe identities recorded in S2 Table.

### Transcriptional proxy scoring

For bulk cohorts, counts or FPKM values were converted to log2(x+1) after library-size normalisation where applicable, and each gene was transformed to a within-cohort z-score. The axis score was the arithmetic mean of the three z-scores. A second, directional proxy was pre-specified as a sensitivity check only, encoding the prior hypothesis that KEAP1 and PGAM5 decrease and total AIFM1 increases after reperfusion; because its direction was contradicted by the data, conclusions are based on the direction-agnostic axis score. For single-cell data, the same three-gene z-score average was computed within each dataset, but because of extreme sparsity we report both the all-cell and the expression-positive subsets. Cell-type localisation used classic marker score correlations and is exploratory only.

### Statistical analysis

Paired post-to-pre changes were assessed with two-sided t-tests and Wilcoxon signed-rank tests, with 1,000 paired bootstrap resamples (seed 20261127) for 95% percentile confidence intervals. Group comparisons used exact permutation tests where the number of label assignments was tractable (400 assignments for the 2×2 age design; C(15,5)=3,003 for GSE14951; C(6,3)=20 for the IRF8-cKO design; 924 for the n=6 versus n=6 GSE302628 comparison). For the 2×2 age design, treatment labels were permuted within each age stratum; the null was exchangeability of treatment within stratum (no treatment effect in either age group), not the narrower null of equal-but-nonzero effects across ages, and the resulting interaction estimate is reported as exploratory. For the IRI-severity comparison, C(40,23)≈8.9×10^10 assignments could not be enumerated exactly; we used 20,000 fixed-seed Monte Carlo permutations with a continuity correction and reported the Monte Carlo standard error. Bootstrap and permutation streams used independent seeds. Benjamini–Hochberg correction was applied within pre-specified families of tests. Where percentile bootstrap intervals conflicted with exact permutation p-values, the permutation result governed inference; this was an analysis decision documented during audit (decision note SHA256 3240fe26…; S1 File), not a preregistered rule, and it changed no significance decision. Each metric received its own bootstrap resampling; an initial implementation error that shared one bootstrap distribution across metrics was detected during audit and corrected before final analysis. Single-cell data were treated as descriptive only, with no between-group tests for cohorts lacking independent biological replicates.

### Preregistration and independent audit

Two sets of out-of-sample hypotheses were written and hashed before the corresponding datasets were analysed (SHA256 01a7deaf… for study 2 and 36fbfb12… for study 3; both verified unchanged at execution). Hypothesis H1 predicted that a high-fat diet would amplify the post-IRI decrease in axis score in GSE279693; H2 predicted lower axis scores 2 hours after reperfusion in GSE14951; H3 predicted lower axis scores after IR than sham in the previously unanalysed GSE302628, with an exploratory H3b for oridonin treatment. No endpoint, grouping or decision rule was changed after data inspection. Independent audit scripts cross-checked key statistics using separate implementation paths that did not import the analysis scripts. Some checks recomputed effects from raw source files; others verified frozen intermediate tables (e.g. probe identities and the GSE302628 contrast) against their source artifacts. All audit checks passed (23/23, 13/13, 14/14 for the three audit rounds). We therefore claim independent cross-verification of the deposited artifacts, not a full from-raw re-analysis of every statistic. As a data-quality control for the negative H3 result, we examined classical HIRI inflammatory markers in GSE302628; this check was exploratory and did not alter the preregistered decision.

## Results

### Directional consistency between training and external cohorts

In the training cohort GSE151648, the axis score decreased from pre- to post-transplantation (mean −0.571, 95% CI −0.782 to −0.368; paired t p<0.0001; Table 2, Fig 2). The external cohort GSE12720 showed a concordant direction (−0.253, 95% CI −0.509 to +0.001; p=0.0779), but its confidence interval crossed zero. Individual genes were concordant in direction: KEAP1 decreased by −1.080 (95% CI −1.334 to −0.843) in training and −0.626 (−1.002 to −0.190) in validation; AIFM1 decreased by −0.687 (−1.048 to −0.373) and −0.493 (−0.874 to −0.110); PGAM5 did not change appreciably in either cohort. The prespecified directional proxy was not concordant and was discarded as a hypothesis contradicted by the data. Because GSE12720 is a donor-type study, this concordance is descriptive rather than confirmatory.

**Table 2. Training versus external validation for all five metrics.** Post−Pre effects are in within-cohort z-score units. The directional proxy was a prespecified sensitivity metric only. "Same sign" denotes agreement in the sign of the point estimate between cohorts; it does not imply statistical significance or formal replication.

| Metric | Train n pairs | Train Post−Pre | Train 95% CI | Train p (t) | Train direction | Val n pairs | Val Post−Pre | Val 95% CI | Val p (t) | Val direction | Same sign |
|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---|---|
| axis_score | 40 | −0.571 | (−0.782, −0.368) | <0.0001 | down | 21 | −0.253 | (−0.509, +0.001) | 0.078 | down | yes |
| KEAP1 (z) | 40 | −1.080 | (−1.334, −0.843) | <0.0001 | down | 21 | −0.626 | (−1.002, −0.190) | 0.008 | down | yes |
| PGAM5 (z) | 40 | +0.054 | (−0.203, +0.306) | 0.672 | up | 21 | +0.360 | (−0.092, +0.829) | 0.152 | up | yes |
| AIFM1 (z) | 40 | −0.687 | (−1.048, −0.373) | 0.0003 | down | 21 | −0.493 | (−0.874, −0.110) | 0.020 | down | yes |
| directional_proxy (sensitivity) | 40 | +0.113 | (−0.007, +0.220) | 0.073 | up | 21 | −0.075 | (−0.286, +0.147) | 0.523 | down | no |

**Fig 2. Effect estimates across cohorts and preregistered tests.** Forest plot of axis-score effects with 95% confidence intervals. Effects are in within-cohort z-score units; intervals crossing zero indicate that the data do not distinguish the effect from no change.

### Severity, age and genetic-context analyses

Among 23 IRI-positive and 17 IRI-negative paired patients in GSE151648, the between-group difference in post-minus-pre axis change was −0.094 (95% CI −0.501 to 0.307; Welch p=0.666; Monte Carlo permutation p=0.674, SE 0.0033; BH q=0.674). No severity association was detected. In GSE10654 (young and old mice, sham versus 90-minute ischemia plus 1-hour reperfusion, n=3 per cell), the difference in reperfusion effect between old and young mice (old minus young) was −1.128 (exact permutation p=0.310). The permutation null here was exchangeability of treatment labels within each age stratum (i.e. no treatment effect in either stratum); it does not test the narrower null of equal-but-nonzero effects across ages, so this result is exploratory. A descriptive ischemia-duration trend in old mice in GSE10652 (Spearman ρ=−0.626, nominal p=0.029) did not survive Benjamini–Hochberg correction across eight trend tests (q=0.078). In the hepatocyte-specific IRF8 knockout cohort GSE171982, the KO-minus-WT axis difference was +1.274, but with three samples per group the minimum attainable two-sided permutation p-value is 0.10, which is exactly what was observed; this design cannot yield a statistically significant result and is reported only as a direction check.

### Single-cell sparsity limits the proxy

Across three single-cell datasets (Fig 3), the fraction of cells with any of the three core genes detected ranged from 0.126 to 0.221, but simultaneous detection of all three occurred in only 0.03–0.38% of cells (GSE171539: 0.38%, 0.12% and 0.03% at pre-procurement, end-preservation and post-reperfusion; GSE189539: 0.10%; GSE315482: 0.17–0.35%). Under such sparsity, whole-population z-score distributions are dominated by undetected values; we therefore reported the expression-positive subset. Low co-detection can reflect dropout and sequencing depth as well as genuinely low transcript abundance, so these percentages are not a measure of pathway activity. Correlations between axis score and cell-type marker scores were small (approximately |ρ|<0.25) and are exploratory; they do not establish cell-type-specific pathway activity. These data indicate that a three-gene z-score proxy is poorly supported at single-cell resolution.

**Fig 3. Single-cell detection of the three core genes.** Left: percentage of cells with at least one detected core gene (12.6–22.1%). Right: percentage with all three detected (0.03–0.38%). Under such sparsity, whole-population z-scores are dominated by undetected values.

### Preregistered out-of-sample hypotheses

Table 3 summarises the four preregistered contrasts and their decisions.

**Table 3. Preregistered out-of-sample hypotheses.** Effects are in z-score units. Each cohort had its own preregistered testing family of four tests (one primary endpoint plus three single-gene secondary endpoints); Benjamini–Hochberg q values are adjusted within that family only and are not comparable across cohorts or across other tables.

| Hypothesis | Cohort / contrast | Preregistered prediction | Effect | 95% CI | Exact permutation p | BH q | Decision |
|---|---|---|---:|---:|---:|---:|---|
| H1 | GSE279693 high-fat x IRI interaction | Lower axis score with high-fat diet after IRI | −0.717 | (−1.565, +0.184) | 0.2150 | 0.7150 | Direction hint only |
| H2 | GSE14951 reperfused-2h vs donor/normal | Lower axis score after reperfusion | −0.185 | (−0.717, +0.386) | 0.6081 | 0.6081 | Direction hint only |
| H3 | GSE302628 IR vs sham (out-of-sample) | Lower axis score after IR | +0.039 | (−0.861, +0.926) | 0.9416 | 0.9416 | Not supported; opposite direction |
| H3b | GSE302628 IR+oridonin vs IR (exploratory) | Oridonin reverses the predicted decrease | −0.434 | (−1.205, +0.304) | 0.3203 | 0.5772 | Not supported |

For H1 in GSE279693 (normal or high-fat diet × sham or IRI, n=3 per group), the high-fat minus normal difference in IRI effect on axis score was −0.717 (95% CI −1.565 to 0.184; exact permutation p=0.215; BH q=0.715), concordant in direction with the hypothesis but not significant. For H2 in GSE14951, the reperfused-2h minus donor/normal difference was −0.185 (95% CI −0.717 to 0.386; exact permutation p=0.608; q=0.608), again directionally concordant but not significant. A secondary metric in H1 showed a bootstrap interval excluding zero while the exact permutation p-value was 0.585; with n=3 per group, percentile bootstrap coverage is unreliable, and the permutation result governs inference under the documented analysis decision (S1 File). Neither hypothesis was treated as supported.

For H3 in the previously unanalysed GSE302628 cohort (6 sham, 6 IR, 6 IR plus oridonin), the axis score after IR was +0.039 relative to sham (95% CI −0.861 to 0.926; exact permutation p=0.942 among 924 assignments; BH q=0.942). The direction was opposite to the preregistered prediction. The exploratory H3b comparison was −0.434 (95% CI −1.205 to 0.304; p=0.320; q=0.577), also not supported. To exclude a failed model as an explanation, we checked classical injury markers in the same samples (Fig 4): S100a9 increased by 3.462, S100a8 by 3.057, Cxcl2 by 2.682, Ccl2 by 2.590 and Il1b by 1.903 log2 units in IR versus sham. The model was therefore biologically responsive while the oxeiptosis transcriptional proxy was not.

**Fig 4. GSE302628 model-response control.** Left: classical inflammatory injury markers increased in IR versus sham (log2 FPKM+1 differences: S100a9 +3.462, S100a8 +3.057, Cxcl2 +2.682, Ccl2 +2.590, Il1b +1.903). Right: the proxy showed essentially no change (IR minus sham +0.039, exact permutation p=0.942, BH q=0.942). The negative result is not explained by a failed IR model.

## Discussion

We evaluated whether a three-gene transcriptional proxy for oxeiptosis behaves reproducibly across HIRI cohorts. The principal finding is that it does not. A decrease observed in a human transplantation cohort was directionally echoed in a second cohort whose confidence interval crossed zero, but did not extend to severity stratification, age interaction, genetic perturbation or two preregistered out-of-sample tests; in a third, larger cohort with verified successful IR modeling, the point estimate was essentially zero and slightly positive. At single-cell resolution, all three genes were simultaneously detectable in fewer than 0.4% of cells. Taken together, these results do not support the use of KEAP1/PGAM5/AIFM1 transcript levels as a reproducible indicator of oxeiptosis activity in HIRI.

The biological interpretation follows from the pathway's mechanism. Oxeiptosis is triggered by ROS-induced KEAP1 oxidation, PGAM5 release and AIFM1 Ser116 dephosphorylation [4,5]. These events are post-translational; mRNA abundance may be unchanged while pathway flux changes substantially. Asking whether three transcript levels track oxeiptosis activity is therefore analogous to asking whether transcript levels of a phosphorylated kinase report its phosphorylation state. The appropriate readout is protein-level: p-AIFM1 Ser116 normalised to total AIFM1, and KEAP1–PGAM5 association by co-immunoprecipitation. Nuclear AIFM1 or DNA fragmentation would instead index parthanatos [6] and should not be used as an oxeiptosis endpoint. Our results do not exclude a role for oxeiptosis in HIRI; they show that transcriptomic proxies cannot establish it.

Several statistical lessons emerge. First, small cohorts permit only limited inference: with three samples per group the exact permutation p-value cannot fall below 0.10, so a non-significant result is uninformative rather than negative evidence. Second, percentile bootstrap intervals at n=3 can exclude zero while exact permutation tests do not; where label exchangeability is defensible, the permutation test should govern. Third, an audit detected that a shared bootstrap distribution had been reused across metrics, producing identical confidence intervals for different genes; independent resampling per metric is essential. Fourth, public datasets are frequently reused beyond their original design: GSE12720 is a donor-type study, and treating it as an IRI validation cohort inflates apparent support. These issues are amplified in gene-set-intersection workflows, where the same data may be used both to define and to evaluate a signature.

We therefore recommend the following reporting standards for transcriptomic PCD studies (Table 4): (i) state explicitly whether the signature measures transcript abundance or pathway activity, and avoid activity claims for post-translationally regulated pathways; (ii) preregister hypotheses, endpoints and decision rules before examining the validation data; (iii) report effect sizes with intervals derived from methods appropriate to the sample size, and prefer exact permutation for small n; (iv) verify that a negative result is not attributable to failed modeling by checking classical injury or pathway readouts; and (v) deposit frozen gene sets, checksums and analysis scripts so that claims can be independently reproduced.

**Table 4. Reporting recommendations supported by this study.**

| # | Recommendation |
|---:|---|
| 1 | Distinguish transcript abundance from pathway activity; do not claim activity for post-translationally regulated pathways |
| 2 | Preregister hypotheses, endpoints and decision rules before inspecting validation data |
| 3 | Report effect sizes with intervals appropriate to sample size; use exact permutation for small n |
| 4 | Check classical injury or pathway readouts so a negative result is not attributable to failed modeling |
| 5 | Deposit frozen gene sets, checksums and scripts for independent reproduction |

This study has limitations. All data are retrospective and drawn from public repositories with heterogeneous platforms and ischemia protocols; cross-cohort direction comparisons do not control for these differences. Several cohorts are small, so several analyses are hypothesis-generating rather than confirmatory. We did not perform wet-lab validation, and our conclusions concern the reliability of a transcriptional proxy, not the presence or absence of oxeiptosis in HIRI. Conversely, the study's strengths are its preregistered out-of-sample design, exact small-sample inference, independent recalculation of key statistics, and a complete audit trail.

In conclusion, a three-gene oxeiptosis transcriptional proxy is not reproducible as an indicator of pathway activity in HIRI across the cohorts examined. Claims that oxeiptosis is activated in HIRI should rest on protein-level evidence—AIFM1 Ser116 dephosphorylation and KEAP1–PGAM5 dissociation—rather than on transcript-level signatures.

## Data Availability Statement

All source data are publicly available from the NCBI Gene Expression Omnibus under accessions GSE151648, GSE12720, GSE14951, GSE171539, GSE189539, GSE315482, GSE171982, GSE279693, GSE10652, GSE10654 and GSE302628. Derivative tables, frozen gene sets with SHA256 checksums, preregistration files, analysis scripts and complete audit trails are available in the versioned repository `oxeiptosis-hiri-proxy-reproducibility` (https://github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility; MIT licence; release tag v0.2.3). File-level SHA256 checksums for every deposited artifact are listed in MANIFEST.tsv at that tag; `scripts/verify_manifest.py` verifies them and the tag was checked from a clean clone. Raw GEO data are not redistributed because of size; all accession numbers and download URLs are recorded in the repository.

## Acknowledgments

The author thanks the investigators who deposited the public datasets used in this study.

## References

1. Choi EK, Lim DG. Hepatic ischemia-reperfusion injury with respect to oxidative stress and inflammatory response: a narrative review. J Yeungnam Med Sci. 2023;40(2):115–122. PMID: 35306779.
2. George J, Lu Y, Tsuchishima M, Tsutsumi M. Cellular and molecular mechanisms of hepatic ischemia-reperfusion injury: the role of oxidative stress and therapeutic approaches. Redox Biol. 2024. PMID: 38970988. DOI: 10.1016/j.redox.2024.103258.
3. Yu H, Cao Y, Wang J, et al. Identification of key genes related to metabolic cell death in hepatic ischemia-reperfusion injury from transcriptome data and mechanism research using single-cell data. Front Immunol. 2026. PMID: 41550926. DOI: 10.3389/fimmu.2025.1695979.
4. Holze C, Michaudel C, Mackowiak C, et al. Oxeiptosis, a ROS-induced caspase-independent apoptosis-like cell-death pathway. Nat Immunol. 2018;19(2):130–140. DOI: 10.1038/s41590-017-0013-y. PMID: 29255269.
5. Scaturro P, Pichlmair A. Oxeiptosis—a cell death pathway to mitigate damage caused by radicals. Cell Death Differ. 2018;25(7):1191–1193. DOI: 10.1038/s41418-018-0134-3.
6. Fatokun AA, Dawson VL, Dawson TM. Parthanatos: mitochondrial-linked mechanisms and therapeutic opportunities. Br J Pharmacol. 2014;171(8):2000–2016. PMID: 24684389. DOI: 10.1111/bph.12416.
7. Huang P, Chen G, Jin W, Mao K, Wan H, He Y. Molecular mechanisms of parthanatos and its role in diverse diseases. Int J Mol Sci. 2022;23(13):7292. PMID: 35806303. DOI: 10.3390/ijms23137292.
8. Sosa RA, Terry AQ, Kaldas FM, et al. Disulfide High-Mobility Group Box 1 Drives Ischemia-Reperfusion Injury in Human Liver Transplantation. Hepatology. 2021. PMID: 32426849.
9. Wang L, Li J, He S, et al. Resolving the graft ischemia-reperfusion injury during liver transplantation at the single cell resolution. Cell Death Dis. 2021. PMID: 34103479.
10. Sun XL, Zhang YL, Xi SM, et al. MiR-330-3p suppresses phosphoglycerate mutase family member 5-induced mitophagy to alleviate hepatic ischemia-reperfusion injury. J Cell Biochem. 2018. PMID: 30269356. DOI: 10.1002/jcb.27711.
11. Liu R, Wang G, Qian Y, et al. Hexosamine biosynthesis dysfunction-induced LIFR N-glycosylation deficiency exacerbates steatotic liver ischemia/reperfusion injury. Metabolism. 2025. PMID: 40185397. DOI: 10.1016/j.metabol.2025.156258.
12. Huber N, Sakai N, Eismann T, et al. Age-related decrease in proteasome expression contributes to defective nuclear factor-kappaB activation during hepatic ischemia/reperfusion. Hepatology. 2009;49(5):1718–1728. PMID: 19206148. DOI: 10.1002/hep.22840.

## Supporting Information

- **S1 Table.** Complete audit trails from all analysis rounds.
- **S2 Table.** Probe selection for GPL570 and GPL5759.
- **S3 Table.** Full single-cell marker correlation results.
- **S1 File.** Frozen preregistration documents for studies 2 and 3, the
   z-score clarification, and the bootstrap/permutation decision note, each
   with SHA256 checksum.
- **S2 File.** Analysis scripts, central configuration and gene-set provenance.
- **S3 File.** PLOS ONE Human Participants Research Checklist (all items not
   applicable: public de-identified GEO data only).
