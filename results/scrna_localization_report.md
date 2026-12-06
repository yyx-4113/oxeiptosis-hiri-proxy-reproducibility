# 方案 A：氧死亡轴的单细胞描述性定位

## 硬约束（先读）

- **GSE171539**：3 个样本，每个时间点恰好 1 个。细胞不是独立生物学重复，
  **禁止任何组间统计检验**；本文只报告细胞层面的描述性分布。
- **GSE189539**：合并 CSV 有 58,243 个细胞，但**没有样本归属列**，
  无法做伪批量（pseudobulk），只能报告整体细胞分布。
- **GSE315482**：系列页列出 6 个 CD45+ scRNA 文库，但只有 4 个有上载矩阵
  （2 sham / 2 IR，GSM9429339–342）；GSM9429343 与 GSM9429344 的
  `Sample_supplementary_file = NONE`，无法分析。n=2/组，**不做任何推断性检验**。
- **GSE315482 空间**：4 张 Visium 切片（2 sham / 2 IR，GSM9429345–348）有 h5 矩阵。
  检出率以 **spot** 为单位，spot 是多细胞单元，因此不能与单细胞检出率直接比较；
  n=2/组，仅描述。
- 细胞类型由经典 marker 评分推断，不是聚类注释；相关仅为探索性共定位，
  不能证明细胞类型特异的机制。

## 细胞层面轴评分分布

| 数据集 | 分组 | 细胞数 | 任一核心检出 | 三基因全检出 | 表达细胞数 | 表达细胞轴评分中位数 | IQR（表达细胞） |
|---|---|---:|---:|---:|---:|---:|---|
| GSE171539 | PP_pre-procurement | 5469 | 0.221 | 0.0038 | 1208 | 0.543 | (0.410, 1.075) |
| GSE171539 | EP_end-preservation | 5120 | 0.207 | 0.0012 | 1060 | 0.696 | (0.488, 1.227) |
| GSE171539 | PR_post-reperfusion | 3724 | 0.126 | 0.0003 | 468 | 0.894 | (0.894, 1.267) |
| GSE189539 | all_cells_no_sample_label | 58243 | 0.173 | 0.0010 | 10105 | 1.013 | (0.823, 1.071) |
| GSE315482 | sham:GSM9429339_liver_SedSham_rep1 | 3332 | 0.220 | 0.0018 | 733 | 0.909 | (0.433, 1.160) |
| GSE315482 | sham:GSM9429340_liver_SedSham_rep2 | 5183 | 0.201 | 0.0017 | 1044 | 1.165 | (0.480, 1.221) |
| GSE315482 | IR:GSM9429341_liver_SedIR_rep1 | 5118 | 0.208 | 0.0029 | 1063 | 0.897 | (0.414, 1.108) |
| GSE315482 | IR:GSM9429342_liver_SedIR_rep2 | 4604 | 0.219 | 0.0035 | 1007 | 0.765 | (0.375, 1.029) |

注：单细胞极度稀疏，三核心基因在大多数细胞中未检出；全细胞轴评分分布退化，
因此主表报告**表达细胞子集**。检出率见 `scrna_axis_distribution.tsv`。

## GSE315482 空间切片（spot 层面，描述性）

| 分组 | 样本 | spot 数 | 每 spot 中位 UMI | 任一核心检出 | 三基因全检出 | KEAP1 | PGAM5 | AIFM1 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| sham | GSM9429345 | 1925 | 15329 | 0.868 | 0.0722 | 0.502 | 0.193 | 0.685 |
| sham | GSM9429346 | 2844 | 10910 | 0.748 | 0.0331 | 0.417 | 0.122 | 0.545 |
| IR | GSM9429347 | 3438 | 11737 | 0.693 | 0.0509 | 0.411 | 0.224 | 0.385 |
| IR | GSM9429348 | 1474 | 14557 | 0.674 | 0.0427 | 0.358 | 0.193 | 0.421 |

注：Visium spot 是多细胞单元，三基因共检出率（3.3–7.2%）高于单细胞（0.03–0.38%），
这是分辨率差异，不代表通路活性；n=2/组，不做检验。

## 轴评分与细胞类型 marker 的 Spearman 相关（探索性）

| 数据集 | 分组 | marker | ρ | p | 细胞数 |
|---|---|---|---:|---:|---:|
| GSE171539 | PP_pre-procurement | hepatocyte | 0.000 | 0.9923 | 5468 |
| GSE171539 | PP_pre-procurement | myeloid | 0.003 | 0.825 | 5468 |
| GSE171539 | PP_pre-procurement | endothelial | 0.127 | 5.164e-21 | 5468 |
| GSE171539 | PP_pre-procurement | stellate | 0.021 | 0.1263 | 5468 |
| GSE171539 | PP_pre-procurement | lymphocyte | 0.084 | 5.873e-10 | 5468 |
| GSE171539 | EP_end-preservation | hepatocyte | 0.013 | 0.3362 | 5119 |
| GSE171539 | EP_end-preservation | myeloid | 0.037 | 0.008032 | 5119 |
| GSE171539 | EP_end-preservation | endothelial | 0.119 | 1.081e-17 | 5119 |
| GSE171539 | EP_end-preservation | stellate | 0.011 | 0.4492 | 5119 |
| GSE171539 | EP_end-preservation | lymphocyte | 0.045 | 0.001386 | 5119 |
| GSE171539 | PR_post-reperfusion | hepatocyte | 0.028 | 0.09254 | 3723 |
| GSE171539 | PR_post-reperfusion | myeloid | 0.005 | 0.7721 | 3723 |
| GSE171539 | PR_post-reperfusion | endothelial | 0.129 | 2.94e-15 | 3723 |
| GSE171539 | PR_post-reperfusion | stellate | 0.055 | 0.0007276 | 3723 |
| GSE171539 | PR_post-reperfusion | lymphocyte | 0.029 | 0.07529 | 3723 |
| GSE189539 | all_cells_no_sample_label | hepatocyte | -0.049 | 1.314e-32 | 58243 |
| GSE189539 | all_cells_no_sample_label | myeloid | 0.059 | 1.815e-46 | 58243 |
| GSE189539 | all_cells_no_sample_label | endothelial | 0.065 | 2.305e-56 | 58243 |
| GSE189539 | all_cells_no_sample_label | stellate | 0.065 | 1.804e-55 | 58243 |
| GSE189539 | all_cells_no_sample_label | lymphocyte | 0.236 | 0 | 58243 |
| GSE315482 | sham:GSM9429339_liver_SedSham_rep1 | hepatocyte | 0.038 | 0.02745 | 3332 |
| GSE315482 | sham:GSM9429339_liver_SedSham_rep1 | myeloid | 0.101 | 5.816e-09 | 3332 |
| GSE315482 | sham:GSM9429339_liver_SedSham_rep1 | endothelial | 0.130 | 4.242e-14 | 3332 |
| GSE315482 | sham:GSM9429339_liver_SedSham_rep1 | stellate | 0.035 | 0.04621 | 3332 |
| GSE315482 | sham:GSM9429339_liver_SedSham_rep1 | lymphocyte | 0.075 | 1.477e-05 | 3332 |
| GSE315482 | sham:GSM9429340_liver_SedSham_rep2 | hepatocyte | 0.061 | 1.185e-05 | 5183 |
| GSE315482 | sham:GSM9429340_liver_SedSham_rep2 | myeloid | 0.054 | 0.0001032 | 5183 |
| GSE315482 | sham:GSM9429340_liver_SedSham_rep2 | endothelial | 0.171 | 3.458e-35 | 5183 |
| GSE315482 | sham:GSM9429340_liver_SedSham_rep2 | stellate | -0.000 | 0.9734 | 5183 |
| GSE315482 | sham:GSM9429340_liver_SedSham_rep2 | lymphocyte | 0.002 | 0.9088 | 5183 |
| GSE315482 | IR:GSM9429341_liver_SedIR_rep1 | hepatocyte | 0.048 | 0.0006037 | 5118 |
| GSE315482 | IR:GSM9429341_liver_SedIR_rep1 | myeloid | 0.238 | 1.319e-66 | 5118 |
| GSE315482 | IR:GSM9429341_liver_SedIR_rep1 | endothelial | 0.206 | 2.662e-50 | 5118 |
| GSE315482 | IR:GSM9429341_liver_SedIR_rep1 | stellate | -0.019 | 0.1772 | 5118 |
| GSE315482 | IR:GSM9429341_liver_SedIR_rep1 | lymphocyte | 0.007 | 0.6038 | 5118 |
| GSE315482 | IR:GSM9429342_liver_SedIR_rep2 | hepatocyte | 0.075 | 3.605e-07 | 4604 |
| GSE315482 | IR:GSM9429342_liver_SedIR_rep2 | myeloid | 0.244 | 1.673e-63 | 4604 |
| GSE315482 | IR:GSM9429342_liver_SedIR_rep2 | endothelial | 0.229 | 7.784e-56 | 4604 |
| GSE315482 | IR:GSM9429342_liver_SedIR_rep2 | stellate | -0.068 | 4.183e-06 | 4604 |
| GSE315482 | IR:GSM9429342_liver_SedIR_rep2 | lymphocyte | 0.002 | 0.8667 | 4604 |

## 结论边界

- 单细胞轴评分基于三基因队列内 z-score；单细胞稀疏性会放大零值影响。
- 任何 marker 相关都不等于细胞类型特异的氧死亡活性；需分选细胞 + p-AIFM1 WB 验证。
- 未做聚类、未做 COMBAT 整合、未做差异表达；本步只做定位与分布描述。

- 审计追踪：`D:\2026.11\氧死亡\缺血再灌注损伤\project\results\audit\audit_trail_scrna.tsv`（61 条）
