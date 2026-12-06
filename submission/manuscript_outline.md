# 稿件大纲与图表计划（Research Article）

定位：方法学评估 / 可重复性研究。研究问题不是"oxeiptosis 在 HIRI 中起作用"，而是
"三基因氧死亡转录代理能否可靠推断 HIRI 中的氧死亡通路活性"。

## 工作标题

Reproducibility of a three-gene oxeiptosis transcriptional proxy across hepatic ischemia–reperfusion cohorts

## 摘要结构（≤300 words，PLOS ONE 硬性）

1. 背景：HIRI 中 PCD 转录组研究饱和；oxeiptosis 决定性事件为翻译后修饰，RNA 不可观测。
2. 目的：检验三基因转录代理的可重复性与统计稳健性。
3. 方法：11 个 GEO 队列；预注册 out-of-sample 假设；精确置换 + 逐指标 bootstrap + BH-FDR；独立审计。
4. 结果：训练队列下降、外部验证 CI 跨 0；预注册队列方向反转（GSE302628，p=0.942）；单细胞三基因共检出率 0.03–0.38%。
5. 结论：转录代理不足以推断通路活性；给出可操作规范建议。所有结果为预测性描述，需蛋白层面验证。

## IMRaD 结构与数字来源

| 章节 | 内容 | 数字来源（产物文件） |
|---|---|---|
| Introduction | oxeiptosis 机制（Ser116 去磷酸化、KEAP1–PGAM5 解离、线粒体滞留）；与 parthanatos 区分；领域模板饱和 | 方案 v0.3 第 1 节、第 9 节；文献 1、5、7、11 |
| Methods — Cohorts | 11 个 GSE 的物种、平台、样本数、分组 | `data/manifest/geo_audit_report.md` |
| Methods — Gene set | 三核心基因、人鼠 Ensembl ID、GMT SHA256、MyGene URL | `genesets/SHA256SUMS`、`gene_set_provenance.md`、`data/manifest/gene_mapping.tsv` |
| Methods — Score | 队列内 z-score、等权平均、directional_proxy 定义 | `scripts/04_axis_score.py` |
| Methods — Statistics | 精确置换 / MC 置换 / bootstrap / BH-FDR / 预注册冻结 | 各 scripts 与 `preregistration/SHA256SUMS_STUDY2/3` |
| Results 1 | 训练 vs 外部验证方向一致性 | `results/axis_consistency_report.md` + `tables/direction_consistency.tsv` |
| Results 2 | IRI 严重度分层（阴性） | `results/iri_severity_report.md` |
| Results 3 | 年龄 × 再灌注交互、缺血趋势、IRF8-cKO | `results/age_timecourse_report.md`、`irf8_perturbation_report.md` |
| Results 4 | 单细胞检出率与分布 | `results/scrna_localization_report.md` |
| Results 5 | 预注册 H1/H2/H3（含 GSE302628 造模 sanity check） | `results/study2_prereg_report.md`、`study3_prereg_report.md` |
| Discussion | 代理不可推断 PTM；统计陷阱；规范建议；局限 | 方案 v0.3 第 9/10/10b 节 |
| Data Availability | 实名仓库 URL + 版本 tag + MANIFEST + GEO accession | 待建仓库（投稿前必须完成） |

## 主图（每张单独文件，图注放正文）

| 图 | 类型 | 内容 | 数据支点 |
|---|---|---|---|
| Fig 1 | 研究流程图 | 11 队列 → 三类分析（方向一致性 / 分层 / 预注册）→ 审计；标注 n 与物种 | geo_audit_report |
| Fig 2 | Forest plot | axis_score 各队列效应与 95% CI：训练 −0.571、验证 −0.253、GSE279693 交互 −0.717、GSE14951 −0.185、GSE302628 +0.039 | 五个报告 |
| Fig 3 | 柱状/点图 | 单细胞三基因检出率：任一 0.126–0.221，三基因全检出 0.0003–0.0038 | scrna_localization_report |
| Fig 4 | 对照图 | GSE302628 中炎症标志（S100a9 +3.462 等）与轴评分（+0.039）并列——造模成功而代理无响应 | study3_prereg_report |

## 主表

| 表 | 内容 |
|---|---|
| Table 1 | 队列特征（GSE、物种、平台、n、分组、用途） |
| Table 2 | 训练 vs 外部验证五指标完整结果（方向一致性） |
| Table 3 | 预注册假设 H1/H2/H3 结果、判定与 q 值 |
| Table 4 | 对转录代理类研究的报告规范建议（本文实证支持） |

## 补充材料

- S1 Table：全部审计追踪表（68+38+8+33+22+11+9+23 条）
- S2 Table：GPL570 / GPL5759 探针选择明细
- S3 Table：单细胞 marker 相关全表
- S1 File：预注册计划两份（冻结版 + SHA256）
- S2 File：所有分析脚本与中央配置

## 写作纪律

- 每个数字必须可追溯到上表产物；不得出现产物中没有的数字。
- 摘要 ≤300 words（写完用词数工具核对）。
- 不使用 commentary / opinion / perspective 措辞；用 "we tested / we found / we recommend"。
- 不写 "oxeiptosis activation"；统一写 "transcriptional proxy of the oxeiptosis axis"。
- 不写 "proved / confirmed"；阴性写 "did not detect / not supported"。
- 作者：Yongxin Yang（不加 MD/PhD），单位全称按用户记忆。
