# GEO 元数据复核报告

生成时间：2026-11-27 08:15:19 UTC

数据来源：NCBI GEO 官方 SOFT 记录（`acc.cgi?form=text&view=brief`）。
每一行均可由 `data/raw/geo_soft/` 下的原始文件与 SHA256 复现。

## 汇总

| GSE | 角色 | 物种 | 实测样本数 | 平台 | 类型 | 声称内容 | 状态 |
|---|---|---|---:|---|---|---|---|
| GSE151648 | training | Homo sapiens | 80 | GPL21290 | Expression profiling by high throughput sequencing | 80 samples; 40 pre / 40 post; IRI+ 23 / IRI- 17 | OK |

### GSE151648 — Transcriptomics of Human Liver Ischemia and Reperfusion Injury

- 实测样本数：**80**；声称：80 samples; 40 pre / 40 post; IRI+ 23 / IRI- 17
- 物种：Homo sapiens；平台：GPL21290；发布日期：-
- 状态：OK
- 原始记录：`GSE151648_self.soft.txt` / `GSE151648_gsm.soft.txt`
- 样本特征字段取值分布：
  - `iri`: `IRI+` × 46, `IRI-` × 34
  - `timepoint`: `Post-transplant` × 40, `Pre-transplant` × 40

| GSE12720 | external_validation | Homo sapiens | 63 | GPL570 | Expression profiling by array | 11 post / 9 pre | OK |

### GSE12720 — Unique early gene expression patterns in adult to adult living donor liver grafts compared to deceased donor grafts

- 实测样本数：**63**；声称：11 post / 9 pre
- 物种：Homo sapiens；平台：GPL570；发布日期：-
- 状态：OK
- 原始记录：`GSE12720_self.soft.txt` / `GSE12720_gsm.soft.txt`
- 样本特征字段取值分布：
  - `title_derived_phase`: `Don` × 21, `Post` × 21, `Pre` × 21
  - `unparsed`: `Donor type = Deceased Donor` × 39, `Donor type = Living Donor` × 24

| GSE14951 | sensitivity | Homo sapiens | 15 | GPL570 | Expression profiling by array | 15 samples, GPL570, few reperfused | OK |

### GSE14951 — Gene expression profile in human orthotopic liver transplantation

- 实测样本数：**15**；声称：15 samples, GPL570, few reperfused
- 物种：Homo sapiens；平台：GPL570；发布日期：-
- 状态：OK
- 原始记录：`GSE14951_self.soft.txt` / `GSE14951_gsm.soft.txt`
- 样本特征字段取值分布：
  - `age`: `27 years` × 1, `29 years` × 2, `34 years` × 1, `38 years` × 1, `40 years` × 1, `47 years` × 1, `48 years` × 3, `53 years` × 1, `58 years` × 1, `83 years` × 1, `Not available` × 1, `not available` × 1
  - `arrayexpress repository sample id`: `data retrieved from arrayexpress database, E-AFMX-11-448274667` × 1, `data retrieved from arrayexpress database, E-AFMX-11-448274747` × 1, `data retrieved from arrayexpress database, E-AFMX-11-448274825` × 1, `data retrieved from arrayexpress database, E-AFMX-11-448274905` × 1, `data retrieved from arrayexpress database, E-AFMX-11-448274985` × 1
  - `donor`: `brain dead donor` × 5
  - `gender`: `female` × 8, `male` × 7
  - `protocol`: `cold ischemia_6h 50min; Warm ischemia_40min` × 1, `cold ischemia_6h 50min; Warm ischemia_50min` × 1, `cold ischemia_7h 30min; Warm ischemia_40min` × 1, `cold ischemia_8h 15min; Warm ischemia_60min` × 2
  - `tissue`: `donor liver` × 5, `normal liver` × 5, `transplanted liver, 2 hours after reperfusion` × 5
  - `title_derived_phase`: `Don` × 5

| GSE171539 | scRNA_localization | Homo sapiens | 3 | GPL20795 | Expression profiling by high throughput sequencing | 3 samples, 14313 cells | OK |

### GSE171539 — Resolving the graft ischemia-reperfusion injury during liver transplantation at the single cell resolution

- 实测样本数：**3**；声称：3 samples, 14313 cells
- 物种：Homo sapiens；平台：GPL20795；发布日期：-
- 状态：OK
- 原始记录：`GSE171539_self.soft.txt` / `GSE171539_gsm.soft.txt`
- 样本特征字段取值分布：
  - `tissue`: `liver` × 3
  - `title_derived_phase`: `Post` × 1, `Pre` × 2
  - `treatment`: `End of preservation donor liver in liver transplatation` × 1, `Post-reperfusion donor liver in liver transplatation` × 1, `Pre-procurement donor liver tisseue in liver transplatation` × 1

| GSE189539 | scRNA_validation | Homo sapiens | 8 | GPL24676 | Expression profiling by high throughput sequencing | 4 post-2h / 4 pre | OK |

### GSE189539 — A single-cell landscape of human liver transplantation reveals a pathogenic immune niche associated with early allograft dysfunction

- 实测样本数：**8**；声称：4 post-2h / 4 pre
- 物种：Homo sapiens；平台：GPL24676；发布日期：-
- 状态：OK
- 原始记录：`GSE189539_self.soft.txt` / `GSE189539_gsm.soft.txt`
- 样本特征字段取值分布：
  - `Sex`: `Female` × 2, `Male` × 6
  - `age`: `53` × 2, `62` × 2, `63` × 2, `65` × 2
  - `condition`: `after LT` × 4, `before LT` × 4

| GSE315482 | scRNA_spatial | Mus musculus | 10 | GPL24247 | Expression profiling by high throughput sequencing | scRNA 4 IR + 4 Sham; ST 2+2 | OK |

### GSE315482 — Single-Cell Multi-omics Profiling of Mouse Hepatic Immune Microenvironment Reveals Neutrophil-Kupffer Cell Crosstalk via Thrombospondin-1/CD36 after Surgical Stress

- 实测样本数：**10**；声称：scRNA 4 IR + 4 Sham; ST 2+2
- 物种：Mus musculus；平台：GPL24247；发布日期：-
- 状态：OK
- 原始记录：`GSE315482_self.soft.txt` / `GSE315482_gsm.soft.txt`
- 样本特征字段取值分布：
  - `batch`: `batch: Batch1` × 4, `batch: Batch2` × 2, `batch: Batch3` × 4
  - `cell type`: `CD45+ immune cells` × 6, `tissue section` × 4
  - `genotype`: `wild-type (WT C57BL/6)` × 10
  - `tissue`: `liver` × 10
  - `treatment`: `ischemia-reperfusion injury (60min ischemia/6h reperfusion)` × 6, `sham operation` × 4

| GSE171982 | in_silico_perturbation | Mus musculus | 6 | GPL24247 | Expression profiling by high throughput sequencing | WT vs IRF8-cKO, 1h ischemia / 12h reperfusion | OK |

### GSE171982 — Transcriptome sequencing of liver tissue in hepatocyte-specific IRF8-deficient mice (IRF8-cKO) mice and wild type (WT) mice that were subjected to warm ischemia/reperfusion(I/R) injury

- 实测样本数：**6**；声称：WT vs IRF8-cKO, 1h ischemia / 12h reperfusion
- 物种：Mus musculus；平台：GPL24247；发布日期：-
- 状态：OK
- 原始记录：`GSE171982_self.soft.txt` / `GSE171982_gsm.soft.txt`
- 样本特征字段取值分布：
  - `strain`: `C57bl/6 mice of wild type` × 3, `C57bl/6 mice with hepatocyte-specific IRF8-deficient mice (IRF8-cKO)` × 3
  - `tissue`: `ischemic injury lobe of liver tissues` × 6
  - `treatment`: `1 hour ischemia and 12 hour  reperfusion` × 6

| GSE279693 | metabolic_context | Mus musculus | 12 | GPL28330 | Expression profiling by high throughput sequencing | 12 samples NS/NI/HS/HI 3 each | OK |

### GSE279693 — Transcriptional analysis on ischemia-reperfusion injury of mouse normal or steatotic livers

- 实测样本数：**12**；声称：12 samples NS/NI/HS/HI 3 each
- 物种：Mus musculus；平台：GPL28330；发布日期：-
- 状态：OK
- 原始记录：`GSE279693_self.soft.txt` / `GSE279693_gsm.soft.txt`
- 样本特征字段取值分布：
  - `genotype`: `WT` × 12
  - `tissue`: `Liver` × 12
  - `treatment`: `HFD-IRI` × 3, `HFD-Sham` × 3, `ND-IRI` × 3, `ND-Sham` × 3

| GSE10652 | age_time_course | Mus musculus | 24 | GPL5759 | Expression profiling by array | young/adult hepatic ischemia | OK |

### GSE10652 — Divergent genome expression profiles during hepatic ischemia in young and adult mice

- 实测样本数：**24**；声称：young/adult hepatic ischemia
- 物种：Mus musculus；平台：GPL5759；发布日期：-
- 状态：OK
- 原始记录：`GSE10652_self.soft.txt` / `GSE10652_gsm.soft.txt`
- 样本特征字段取值分布：
  - `unparsed`: `1month_30/0` × 3, `1month_60/0` × 3, `1month_90/0` × 3, `1month_sham` × 3, `1year_30/0` × 3, `1year_60/0` × 3, `1year_90/0` × 3, `1year_sham` × 3

| GSE10654 | age_time_course | Mus musculus | 12 | GPL5759 | Expression profiling by array | age-dependent expression after I/R | OK |

### GSE10654 — Age-dependent gene expression profiles after hepatic ischemia/reperfusion in mice

- 实测样本数：**12**；声称：age-dependent expression after I/R
- 物种：Mus musculus；平台：GPL5759；发布日期：-
- 状态：OK
- 原始记录：`GSE10654_self.soft.txt` / `GSE10654_gsm.soft.txt`
- 样本特征字段取值分布：
  - `unparsed`: `1month_90/1` × 3, `1month_sham` × 3, `1year_90/1` × 3, `1year_sham` × 3

## 复核结论边界

- 本报告只核实 GEO 元数据，不核实表达矩阵内容、不重算任何统计量。
- 凡标记为 ERROR 的条目不得进入后续分析。
- `characteristics` 中的分组标签是提交者自述，不等于独立的实验验证。

