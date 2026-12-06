# Cover letter — PLOS ONE Research Article

**Manuscript title:** Reproducibility of a three-gene transcriptional proxy for oxeiptosis across hepatic ischemia–reperfusion cohorts

**Article type:** Research Article (methods and reproducibility assessment)

**Corresponding author:** Yongxin Yang  
The Second Affiliated Hospital of Fujian University of Traditional Chinese Medicine, Fuzhou, Fujian 350003, China  
Email: 960856791@qq.com · ORCID: 0009-0004-9698-6552

Dear Editor,

I am submitting the manuscript above for consideration as a Research Article in *PLOS ONE*.

This study asks a narrow, testable question: whether the three-gene KEAP1/PGAM5/AIFM1 transcriptional proxy that is increasingly used to represent oxeiptosis behaves reproducibly across independent hepatic ischemia–reperfusion injury cohorts. The question is important because the decisive molecular events of oxeiptosis—AIFM1 Ser116 dephosphorylation and KEAP1–PGAM5 dissociation—are post-translational and cannot be measured by transcript abundance alone. A recurring transcriptomic workflow has nevertheless treated the three messenger RNAs as though they reported pathway activity.

We evaluated eleven public GEO cohorts, including bulk, single-cell and spatial datasets. Two rounds of out-of-sample hypotheses were written and hashed before analysis of the corresponding datasets. Inference used exact or Monte Carlo permutation, per-metric bootstrap confidence intervals, Benjamini–Hochberg correction and independent recalculation of key statistics from raw source files. Every reported number is linked to an audit trail.

The results do not support the proxy as an indicator of oxeiptosis activity. The training cohort showed a decrease after transplantation, and an external cohort showed the same direction, but its interval crossed zero. No association was detected with injury severity, age or genetic perturbation. In a previously unanalysed cohort with verified successful ischemia–reperfusion modelling, the proxy did not respond (IR minus sham +0.039, exact permutation p=0.942). In single-cell data, all three genes were simultaneously detected in only 0.03–0.38% of cells. We report these null results in full and draw a methodological conclusion: transcriptomic cell-death studies should distinguish transcript abundance from pathway activity, preregister validation hypotheses and use small-sample-appropriate inference.

This is not a claim that oxeiptosis is absent from hepatic ischemia–reperfusion injury. Protein-level studies are required to address that biological question. Nor is the manuscript a commentary or opinion piece: it is an empirical, preregistered, multi-cohort evaluation with a complete reproducible artifact trail.

All source data are public in NCBI GEO. Derivative tables, frozen gene sets with SHA256 checksums, preregistration documents, analysis scripts and audit trails are available at https://github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility (release tag v0.1.3; MANIFEST.tsv records file-level SHA256 checksums). No new patient samples or animal experiments were generated; the study used only de-identified public data and therefore did not require ethical approval. The author declares no competing interests and received no specific funding.

I confirm that the manuscript is original, is not under consideration elsewhere, and that all authors have approved the final version. I have no graduate-degree title and should be identified simply as Yongxin Yang.

Sincerely,

Yongxin Yang
