# 氧死亡轴基因集来源与冻结说明

生成时间：2026-11-27 08:16:31 UTC
项目版本：0.1.0　随机种子：20261127

## 身份

- 名称：`OXEIPTOSIS_AXIS_CORE`（人 `_HS`，小鼠 `_MM`）
- 人源基因：KEAP1, PGAM5, AIFM1
- 小鼠同源基因：Keap1, Pgam5, Aifm1
- 原始文献：Holze C et al. Nat Immunol 2018;19(2):130-140. PMID 29255269. DOI 10.1038/s41590-017-0013-y
- 性质：**study-defined transcriptional proxy，不是 MSigDB canonical gene set**。
  本次检索未在 MSigDB v2026.2 的 H/C2/C5 等集合中发现官方 oxeiptosis 基因集。

## 为什么只有三个基因

Holze 等定义的通路为 ROS → KEAP1 氧化 → KEAP1–PGAM5 解离 → PGAM5 去磷酸化
AIFM1 → AIFM1 核转位 → DNA 断裂。决定性事件是**翻译后修饰与蛋白互作**，
bulk RNA-seq 与 scRNA-seq 均无法直接观测。因此本基因集只覆盖机制核心三基因，
任何"氧死亡活性"的说法都必须降级为"氧死亡轴的转录代理"。

## 方向假设及其不确定性（重要）

原始文献支持的是蛋白水平事件，**没有直接证据**表明再灌注后
KEAP1 / PGAM5 / AIFM1 的 mRNA 必然按某一方向变化。因此：

1. **主评分采用无方向定义**：`axis_score = mean(z(KEAP1), z(PGAM5), z(AIFM1))`。
   只有三基因同向变化时才会出现极端评分；若方向不一致，评分本身即提示假设不成立。
2. **方向代理仅作敏感性分析**：
   `directional_proxy = (z(AIFM1) - z(KEAP1) - z(PGAM5)) / 3`，
   这是对"KEAP1–PGAM5 解离释放 AIFM1"的机制类比，**属于先验假设**。
3. 若两种定义结论冲突，以无方向评分为准，并在稿件中如实报告冲突。
4. 任何方向解释都必须经 p-AIFM1 与核/胞质 AIFM1 比值的湿实验确认。

## 冻结文件与校验和

| 文件 | SHA256 |
|---|---|
| `oxeiptosis_axis_human.gmt` | `31a4c11f3a30c91b7aa8ebfd94b57e5229d599624d8e44a707376ddb3bacc41d` |
| `oxeiptosis_axis_mouse.gmt` | `2220336b0d2814eb37f21eafbde50216e44840c773f8f940c2fb61458c4b2d4a` |

校验和同时写入 `SHA256SUMS`。任何基因或描述变更必须升版本并重新冻结，
不得覆盖本文件。

## 使用边界

- 不得将本基因集称为"已验证的 oxeiptosis signature"。
- 不得在无湿实验的情况下从评分推断细胞死亡方式。
- 跨物种分析须使用 `_MM` 版本，不得混用。
