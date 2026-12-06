# 氧死亡轴转录代理：训练队列与外部验证方向一致性

生成时间：2026-11-30 05:32:08 UTC

## 方法要点

- 训练队列 GSE151648：80 样本，40 对配对（Post − Pre）。
- 外部验证 GSE12720：63 样本，21 对配对（Post − Pre）。
- 训练为 RNA-seq counts → CPM → log2(x+1)；验证为 Affymetrix 探针矩阵 → log2(x+1)。
- 两个队列各自在队列内做 z-score；跨平台不比较绝对值，只比较方向。
- Bootstrap 1000 次配对重采样，seed=20261127；双侧 t 检验与 Wilcoxon 符号秩检验。
- 主评分 axis_score 无方向假设；directional_proxy 为先验假设，仅作敏感性分析。

## GPL570 探针选择

| 基因 | 探针 | 候选探针数 | 选择规则 |
|---|---|---:|---|
| KEAP1 | 202417_at | 1 | highest mean log2 expression across all 63 samples |
| PGAM5 | 1555943_at | 2 | highest mean log2 expression across all 63 samples |
| AIFM1 | 205512_s_at | 1 | highest mean log2 expression across all 63 samples |

## 结果（Post − Pre；95% CI 来自 bootstrap）

| 指标 | 训练均值 (95% CI) | 训练 dz | 训练 p(t) | 验证均值 (95% CI) | 验证 dz | 验证 p(t) | 方向一致 |
|---|---:|---:|---:|---:|---:|---:|---|
| z_KEAP1 | -1.080 (-1.325, -0.838) | -1.390 | 0.0000 | -0.626 (-1.027, -0.204) | -0.638 | 0.0084 | 是 |
| z_PGAM5 | 0.054 (-0.180, 0.321) | 0.067 | 0.6723 | 0.360 (-0.119, 0.834) | 0.325 | 0.1516 | 是 |
| z_AIFM1 | -0.687 (-1.026, -0.345) | -0.632 | 0.0003 | -0.493 (-0.932, -0.133) | -0.553 | 0.0198 | 是 |
| axis_score | -0.571 (-0.778, -0.363) | -0.843 | 0.0000 | -0.253 (-0.521, 0.013) | -0.406 | 0.0779 | 是 |
| directional_proxy | 0.113 (-0.007, 0.234) | 0.291 | 0.0732 | -0.075 (-0.294, 0.136) | -0.142 | 0.5228 | 否 |

## 结论边界

- 所有数值为转录代理的预测性描述，不是氧死亡活性的直接测量。
- GSE12720 原始研究问题是活体 vs 死者供肝的早期表达差异，并非专门 IRI 队列；
  其 Pre/Post 配对只能作为有限外部验证。
- 若 axis_score 与 directional_proxy 结论冲突，以无方向假设的 axis_score 为准。
- AIFM1 Ser116 去磷酸化与 KEAP1–PGAM5 解离均未在转录组层面观测，须湿实验确认。

## 可追溯性

- 审计追踪表：`D:\2026.11\氧死亡\缺血再灌注损伤\project\results\audit\audit_trail.tsv`（68 条记录）
- 方向一致性表：`D:\2026.11\氧死亡\缺血再灌注损伤\project\results\tables\direction_consistency.tsv`
- 样本级评分：`axis_scores_train.tsv`、`axis_scores_validation.tsv`
- 输入文件 SHA256：见 `data/manifest/data_manifest.tsv` 与 `logs/gene_mapping_summary.json`
