# Cover letter — PLOS ONE Research Article

**Manuscript title:** Reproducibility of a three-gene transcriptional proxy for oxeiptosis across hepatic ischemia–reperfusion cohorts

**Article type:** Research Article (methods and reproducibility assessment)

**Corresponding author:** Yongxin Yang  
The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China  
Email: 960856791@qq.com · ORCID: 0009-0004-9698-6552

Dear Editor,

I am submitting the manuscript above for consideration as a Research Article in *PLOS ONE*.

This study asks a narrow, testable question: whether a three-gene KEAP1/PGAM5/AIFM1 transcriptional proxy for oxeiptosis behaves reproducibly across independent hepatic ischemia–reperfusion injury cohorts. The question is important because the decisive molecular events of oxeiptosis—AIFM1 Ser116 dephosphorylation and KEAP1–PGAM5 dissociation—are post-translational and cannot be measured by transcript abundance alone. Gene-set-intersection workflows make such a proxy easy to build, and doing so implicitly treats the three messenger RNAs as though they reported pathway activity.

We evaluated eleven public GEO cohorts, including bulk, single-cell and spatial datasets, and, after those results were known, two further paired human cohorts (152 samples, 30 analysable pairs) under an analysis plan hashed before their expression values were read. Two rounds of out-of-sample hypotheses were written and hashed before analysis of the corresponding datasets. Inference used exact or Monte Carlo permutation, per-metric bootstrap confidence intervals, Benjamini–Hochberg correction and independent recalculation of key statistics from raw source files. Every reported number is linked to an audit trail.

The results do not support the proxy as an indicator of oxeiptosis activity. The primary cohort showed a decrease after transplantation, and an external cohort showed the same direction, but its interval crossed zero. No association was detected with injury severity, age or genotype. The two larger paired cohorts then disagreed in sign (−0.594, 95% CI −1.753 to +0.178, and +0.176, −0.163 to +0.498; exact sign-flip p=0.348 and 0.321), so the additional sample did not produce a consistent direction. In a previously unanalysed cohort with verified successful ischemia–reperfusion modelling, the proxy did not differ between injury and sham (+0.039, 95% CI −0.861 to +0.926; exact permutation p=0.942), an interval that still contains the primary-cohort effect and therefore does not exclude a moderate decrease. At single-cell resolution all three genes were co-detected in only 0.03–0.38% of cells; in four Visium sections the corresponding figure was 3.3–7.2% of spots, consistent with multicellular sampling rather than pathway activity. We report these null results in full and draw a methodological conclusion: transcriptomic cell-death studies should distinguish transcript abundance from pathway activity, preregister validation hypotheses and use small-sample-appropriate inference.

This is not a claim that oxeiptosis is absent from hepatic ischemia–reperfusion injury. Protein-level studies are required to address that biological question. Nor is the manuscript a commentary or opinion piece: it is an empirical, preregistered, multi-cohort evaluation with a complete reproducible artifact trail.

All source data are public in NCBI GEO. Derivative tables, frozen gene sets with SHA256 checksums, preregistration documents, analysis scripts and audit trails are available at https://github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility (release tag v0.5.4; MANIFEST.tsv records file-level SHA256 checksums, verified from a clean clone). No new patient samples or animal experiments were generated; the study used only de-identified public data and therefore did not require ethical approval. The author declares no competing interests and received no specific funding.

I confirm that the manuscript is original, is not under consideration elsewhere, and that all authors have approved the final version.

Sincerely,

Yongxin Yang
