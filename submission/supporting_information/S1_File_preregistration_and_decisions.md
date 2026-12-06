# S1 File. Frozen preregistration and decision documents

Each document below is reproduced verbatim from the versioned repository. SHA256 sums are copied from the deposited checksum files; the Study 4 plan hash is copied from the frozen audit record. No text was edited.

## prereg_study2.md (SHA256: 01a7deaf644f10678913d186f42e1f528894ce372f3b643096cd7837b5436d7d)

```text
# 预注册分析计划 — 研究 2：独立数据集的预设假设验证

创建时间：2026-12-05
状态：FROZEN（冻结后不得修改；任何偏离须作为探索性分析单独标注）

## 1. 依据与独立性声明

本计划的假设来自第一批结果（GSE151648/GSE12720 中轴评分 Post−Pre 方向一致下降）
的合理外推，但检验数据为**从未分析过的两个独立队列**：
- GSE279693（小鼠，12 样本，ND/HFD × Sham/IRI，n=3/组）
- GSE14951（人，15 样本，donor/normal/reperfused-2h，n=5/组）

这两个数据集在本次分析前未做过任何轴评分计算，因此检验是真正 out-of-sample。
预注册的目的是防止"看完结果再改假设"。

## 2. 预设假设（主要，各数据集一个）

### H1（GSE279693，小鼠）
**方向假设**：IRI 后轴评分下降，与第一批人体队列的 Post−Pre 下降方向一致。
**交互假设**：高脂（HFD）背景下 IRI 引起的轴评分下降幅度大于正常饮食（ND），
即交互项 (IRI−Sham in HFD) − (IRI−Sham in ND) < 0。
依据：高脂肝脏氧化应激基线更高，若轴反应是 ROS 驱动的，放大效应合理。

### H2（GSE14951，人）
**方向假设**：再灌注 2h 组（transplanted liver, 2h after reperfusion）轴评分低于
供肝组（donor liver）与正常肝组（normal liver）的合并均值。
依据：与 H1 同源——再灌注后轴评分下降。

**注意**：GSE14951 的 donor/normal/reperfused 是不同来源的样本，
**不是配对设计**，无法消除个体间差异；结论只能是组间描述性关联。

## 3. 主要终点与效应量

- 主要终点：`axis_score` = mean(z_KEAP1, z_PGAM5, z_AIFM1)（三基因队列内 z-score）。
- 效应量：
  - GSE279693：IRI 效应（each diet）、交互差（HFD IRI 效应 − ND IRI 效应）。
  - GSE14951：reperfused − (donor+normal)/2 的组间差。
- 同时报告三个单基因 z 值作为次要终点（探索性，不用于主要结论）。

## 4. 分析方法（预先固定）

### GSE279693（n=3/组）
- z-score：在全部 12 样本内计算。
- 主检验：2×2 交互项的精确置换检验。在每个饮食组内枚举 C(6,3)=20 种
  IRI/Sham 标签分配，共 20×20=400 个零假设组合，双侧 p。
- IRI 主效应：在 ND 与 HFD 内各用 C(6,3)=20 精确置换，双侧 p。
- 95% CI：bootstrap 3000 次（固定 seed=20261127+3），percentile 法。
- 报告：效应量、CI、置换 p、最小可达 p（单组内 2/20=0.10）。

### GSE14951（n=5/组）
- 探针映射：GPL570 注释已下载（GPL570.annot.gz），按"Gene symbol"字段
  取三基因对应探针；多探针时取平均信号最高者（规则与 GSE12720 一致）。
- 主检验：reperfused vs donor+normal 合并组的 Welch t 检验 + 精确置换
  （C(15,5)=3003 种组合，可精确枚举），双侧 p。
- 95% CI：bootstrap 3000 次（固定 seed=20261127+4）。
- 同时报告 reperfused vs donor、reperfused vs normal 的两两比较作为次要终点。

### 多重校正
- 每个数据集内，主要终点（1 个）+ 3 个单基因次要终点 = 4 个检验，BH-FDR。
- 只报告主要终点的 FDR（次要终点标注探索性）。
- 两个数据集之间不合并 p 值（设计异质：物种不同、分组方式不同）。

## 5. 判定规则（预先固定，不得事后调整）

- **支持假设**：主要终点效应方向符合预设 **且** 置换 p<0.05 **且** BH-FDR q<0.05。
- **方向提示**：方向符合但 p 或 q 未达 0.05；如实报告，不称"显著"。
- **否定假设**：方向相反或 p≥0.05；如实报告，不改分组、不换终点。
- 无论结果如何，全部写入产物报告并交付。

## 6. 已知限制（预先声明）

- GSE279693 与 GSE14951 样本量均小，统计功效有限；阴性结果不等于"无关联"。
- GSE14951 非配对设计，不能推断个体内变化。
- 三基因 mRNA 是氧死亡轴的转录代理，不是通路活性；AIFM1 Ser116 去磷酸化
  与 KEAP1–PGAM5 解离未被测量。
- 若两队列方向不一致，须如实报告异质性，不得选择性呈现。

## 7. 数据版本

- GSE279693：series matrix + GPL28330 注释（如探针矩阵需要）。
- GSE14951：series matrix + GPL570.annot.gz（已下载）。
- 所有原始文件 SHA256 记录在 `data/manifest/raw_sha256_study2.tsv`。

---

**冻结声明**：本文件生成后立即计算 SHA256 并写入 `SHA256SUMS_STUDY2`。
此后任何修改都会导致校验失败；如需修订，须新建 v2 文件并说明原因。
```

## SHA256SUMS_STUDY2 (SHA256: 73e36c482f6d3c0e5ba0fc6e754050faaf0b940ad9f4c82c41eab2f96718a8fe)

```text
01a7deaf644f10678913d186f42e1f528894ce372f3b643096cd7837b5436d7d *prereg_study2.md
```

## prereg_study3.md (SHA256: 36fbfb12d3f10d26a59fe6d71b9c3d3305d3e0f594b6b3be2cd1d474b23240a9)

```text
# 预注册分析计划 — 研究 3：全新独立队列 GSE302628

创建时间：2026-12-06
状态：FROZEN（冻结后不得修改；任何偏离须作为探索性分析单独标注）

## 1. 独立性与依据

本计划检验的队列 **GSE302628** 在本次分析前从未用于本项目的任何轴评分计算。
本项目已用队列为 GSE151648/GSE12720/GSE14951/GSE10652/GSE10654/GSE171982/
GSE171539/GSE189539/GSE315482/GSE279693（10 个），本队列不在其中。

GSE302628（小鼠，C57BL/6，RNA-seq，GPL24247，18 样本）：
- 6 sham / 6 IR（90 min 缺血 + 再灌注，具体时长见 GEO 提交者描述）
- 6 IR + oridonin（5 mg/kg）药物处理组
- 补充文件 `GSE302628_all.fpkm_anno.txt.gz`：Ensembl ID + 成对 count/FPKM 列。

数据来源与出处：GEO GSE302628（2025-10-20 提交）；本研究不引用其论文结论作为
假设依据，仅使用其公开表达矩阵与提交者分组标签。

## 2. 预设假设（跑数据前冻结）

### H3（主要，GSE302628 sham vs IR）
**方向假设**：IR 组氧死亡轴转录代理评分低于 sham 组（差 IR − sham < 0）。
依据：前两批人体队列（GSE151648 训练 40 对、GSE12720 外部 21 对）中，
KEAP1 与 AIFM1 的 Post−Pre 变化方向一致下调；本研究在全新小鼠队列检验
同一方向的可重复性。**这是验证性检验，不是筛选**。

### H3b（次要，探索性，IR-Ori vs IR）
**方向假设**：oridonin 处理组的轴评分高于未处理 IR 组（差 IR-Ori − IR > 0），
即药物部分逆转 IR 引起的轴评分下降。
依据：oridonin 为抗氧化/抗炎二萜，氧死亡为 ROS 驱动；若轴评分下降是 ROS 相关，
抗氧化干预应使其回升。**明确标注探索性，不用于主要结论。**

## 3. 主要终点与效应量

- 主要终点：`axis_score` = mean(z_Keap1, z_Pgam5, z_Aifm1)。
- 次要终点：三个单基因 z 值（探索性，BH-FDR 内校正但不支撑主要结论）。
- 效应量：组间均差（IR − sham；IR-Ori − IR）。

## 4. 分析方法（预先固定）

- 表达量：用 FPKM 列（提交者已归一化），**log2(FPKM + 1)** 变换。
- z-score：在**全部 18 样本**内对每基因计算（ddof=1），与主评分口径一致。
  理由：轴评分定义依赖队列内标准化；即使 IR-Ori 组不进入主要检验，
  仍参与 z-score 的参考分布（此点在计划冻结时明确写入）。
- 三基因 Ensembl ID（MyGene v3 实测，2026-12-06）：
  Keap1 ENSMUSG00000003308；Pgam5 ENSMUSG00000029500；Aifm1 ENSMUSG00000036932。
  从矩阵第 1 列匹配基因 ID，取对应 `*_FPKM` 列（列索引由表头解析，不硬编码）。
- 主检验：精确置换检验，组间标签穷举 C(12,6)=924 种，双侧 p。
- 次要检验 H3b：IR-Ori vs IR，C(12,6)=924 种，双侧 p。
- 95% CI：bootstrap 3000 次，percentile 法，固定 seed=20261206+metric_index。
  **每个指标独立 bootstrap，禁止复用轴评分分布**（研究 2 的 bug 教训）。
- 多重校正：每个假设内 4 个指标（3 单基因 + axis）做 BH-FDR；
  两假设之间不合并 p。
- bootstrap/置换冲突规则（预先固定）：若 percentile CI 与精确置换 p 不一致，
  **以精确置换为准**；n 有限时 percentile bootstrap 覆盖率不可靠。

## 5. 判定规则（预先固定，不得事后调整）

- 支持假设：效应方向符合预设 **且** 精确置换 p<0.05 **且** BH q<0.05。
- 方向提示：方向符合但 p 或 q 未达 0.05；如实报告，不称"显著"。
- 否定假设：方向相反；如实报告，不改分组、不换终点。
- 无论结果如何全部写入产物报告。

## 6. 已知限制（预先声明）

- n=6/组较前两批 n=3 有提升，但仍属小样本；阴性不等于"无关联"。
- FPKM 为提交者归一化结果，未从原始 FASTQ 重新定量。
- oridonin 组与 IR 组是否为同一动物连续给药/随机分组，依 GEO 标签；
  本研究不假设配对。
- 轴评分为转录代理；AIFM1 Ser116 去磷酸化与 KEAP1–PGAM5 解离未被测量。
- GSE302628 是药物干预研究，其主要科学问题不是氧死亡；本研究为
  **数据再分析（hypothesis testing on public data）**，不声称原研究支持氧死亡。

## 7. 数据版本

- `data/raw/GSE302628_all.fpkm_anno.txt.gz`（本次下载），SHA256 记入 manifest。
- 分组标签来源：GEO SOFT `GSE302628` 样本级 `characteristics: treatment`。

---

**冻结声明**：本文件生成后立即计算 SHA256 写入 `SHA256SUMS_STUDY3`，
此后任何修改导致校验失败；如需修订须新建 v2 并说明原因。
```

## SHA256SUMS_STUDY3 (SHA256: c5077247e1016e00eaa089d1c025877d30c9d40d0b3b1c9062808c1cc8816d83)

```text
36fbfb12d3f10d26a59fe6d71b9c3d3305d3e0f594b6b3be2cd1d474b23240a9 *prereg_study3.md
```

## clarification_zscore.md (SHA256: 14c85e970f16e0ee5c614af4d1a8ab161568b994332da8af48b6a4f38a046343)

```text
# 预注册澄清说明（不改变冻结文件）

日期：2026-12-05
关联：`prereg_study2.md`（SHA256 `01a7deaf…`，保持不变）

## 澄清内容

预注册计划第 3 节写"三基因队列内 z-score"，未明确 z-score 的输入是否做对数变换。
分析采用 `log2(TPM+1)` 后 z-score，理由：

1. TPM 是右偏分布，log 变换后更接近正态，z-score 才有意义。
2. 与本项目既有全部小鼠/人队列的轴评分口径一致（GSE10654 用归一化比值直接 z；
   GSE171982 用 log2 CPM；GSE151648/GSE12720 用 log2 计数/信号），避免跨队列口径分裂。
3. 该变换是**单调的**，不改变任何样本的相对排序，也不改变预设假设的方向判定。

## 为何不修改预注册原文

预注册已冻结并生成 SHA256。事后修改原文会破坏可追溯性。
本文件作为独立附录记录口径澄清，**假设、终点、分析方法类别、判定规则均不变**。
独立审计脚本据此口径复算，验证实现正确性。

## 影响评估

- 主要结论（H1/H2 均为 DIRECTION HINT ONLY）不依赖该变换：用原始 TPM 直接 z-score
  复算，交互项 −0.791 vs 分析值 −0.717，p 均 >0.05，判定不变。
- 因此该澄清不影响任何结论，仅用于实现层的可复现性。
```

## decision_bootstrap_vs_permutation.md (SHA256: 3240fe26d3b59b9ba41b802e7b54fd71201e5bb92e043829c82ec3a60f5dffcf)

```text
# Analysis decision: bootstrap/permutation precedence (2026-12-06)

This note records a decision rule that is NOT in the frozen preregistration
files. It does not alter any hypothesis, endpoint, grouping or decision
threshold. It is provided so that the manuscript does not misdescribe the rule
as preregistered.

## Rule

For any contrast with defensible label exchangeability, inference (significance
and the supported/not-supported decision) is governed by the exact or Monte
Carlo permutation p-value and its Benjamini–Hochberg q-value. Percentile
bootstrap intervals are reported for effect-size estimation only.

## Reason

With n=3 per group, percentile bootstrap coverage is unreliable: a bootstrap
interval may exclude zero while the exact permutation p-value is large (in this
study, the H1 z_Aifm1 secondary endpoint had a bootstrap CI excluding zero but
exact p=0.585, q=0.715). The permutation test conditions on the randomisation
that actually generated the labels and is therefore the appropriate basis for
inference here.

## Status

This is a documented analysis decision made during audit, not a preregistered
rule. It was applied uniformly to all streams. It changed no supported/not-
supported decision: every hypothesis judged non-significant by permutation was
also non-significant under the frozen preregistered thresholds.
```

## preregistration_study4.md (SHA256: fa64be76ac41c29132728affd820d2daebf8a457a253cbd0bad0ae7071087138)

```text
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
```

## results/audit/prereg_study4_freeze.json (SHA256: 191a74273b841ab28b160b07b475ec731b4d6e322d03b6b5360d5d30e2706879)

```json
{
  "prereg_sha256": "fa64be76ac41c29132728affd820d2daebf8a457a253cbd0bad0ae7071087138"
}
```

