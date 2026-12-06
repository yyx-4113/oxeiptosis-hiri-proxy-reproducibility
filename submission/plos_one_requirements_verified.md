# PLOS ONE 投稿要求核实记录（Research Article）

核实日期：2026-12-06（GMT+8）。所有条目均来自当次实测页面，不凭记忆。
说明：上一轮口头表述"PLOS ONE 官网明确写 DO NOT consider novelty"**未在本次核实的官网页面中找到原文**，故不写入本记录，也不得写入稿件。可核实的原文是 "editorial decisions do not rely on perceived significance or impact, so authors should avoid overstating their conclusions"（Submission Guidelines 页）。

## 1. 文章类型判定（已核实）

| 项 | 结论 | 出处 |
|---|---|---|
| 是否收 Commentary / essay / opinion | **不收**。原文列于 "We will not consider"：Reviews, Clinical case reports, Hypothesis or proposal papers, "Letters, commentaries, or essays", Opinion pieces, Policy papers 等 | https://journals.plos.org/plosone/s/criteria-for-publication |
| 是否收阴性/零结果 | **收**。原文："In keeping with our mission to publish all valid research, we consider negative and null results." | 同上 |
| 是否收 methods/software/database/tools | 收，须遵循相应 reporting guidelines | 同上 |
| 是否收 Registered Reports | 收（Protocol 与 Article 两种） | 同上 |
| 复制性研究的额外要求 | "If a submitted study replicates or is very similar to previous work, authors must provide a sound scientific rationale for the submitted work and clearly reference and discuss the existing literature." | 同上 |

**本稿定位**：Research Article（方法学评估 / 可重复性研究），不是 Commentary。

## 2. APC（已核实，注意计价时点）

| 项 | 结论 | 出处 |
|---|---|---|
| PLOS ONE 单篇 APC | **US$2,477**（Research Article / "All other articles" 档；官网表格以期刊为单位列出，正文抓取丢失期刊名，金额由多源交叉确认，见下） | https://plos.org/fees |
| 计价时点 | **投稿日适用费率**，不是接收日。原文："Fees are subject to change and charged at the applicable rates effective on your submission date." | 同上 |
| 低收入减免 | Research4Life Group A 且无外部经费：免费；Group B 其他期刊：US$940；另有个案 Publication Fee Assistance（须投稿时申请） | 同上 |
| 交叉核验 | journalfees.com（checked 2026-10-21）列 PLOS One list price US$2,477；pubrica（read 2026-10-08）列 PLOS ONE 多数研究论文 US$2,477、Registered Report Article US$1,088、Lab Protocol US$1,536、Study Protocol US$2,477 | https://journalfees.com/journals/plos-one ; https://pubrica.com/insights/plos-open-access-charges |

**提交前须再做**：在官网费用表格中人工确认 PLOS ONE 行的金额（本次程序化抓取未能保留期刊名列），并确认所在机构是否有 Flat Fee / Institutional Account 覆盖。

## 3. 格式要求（已核实）

| 项 | 要求 | 出处 |
|---|---|---|
| 正文字数 | **无限制**。原文："Manuscripts can be any length. There are no restrictions on word count, number of figures, or amount of supporting information." 但同时建议简明 | https://journals.plos.org/plosone/s/submission-guidelines |
| 摘要 | ≤300 words；含目标、方法、主要结果、意义；摘要内不得有引文 | 同上 |
| 稿件格式 | DOC / DOCX / RTF；LaTeX 须提交 PDF；不得加锁保护 | 同上 |
| 排版 | 双倍行距、单栏、连续行号+页码、标题层级≤3、不得使用脚注（移入正文或参考文献） | 同上 |
| 图 | 不得放主稿件；每张单独文件；按首次引用升序编号；图注放正文首次引用段落后 | 同上 |
| 表 | 放正文首次引用段落后；不得单独文件；表上标题、表下脚注 | 同上 |
| 参考文献 | Vancouver / ICMJE；方括号编号按出现顺序；前六作者后 et al.；无数量上限；不得引用 unpublished / data not shown / personal communication | 同上 |
| 数据可用性 | 支持结论的数据与元数据须存入公共仓库；须给 DOI 或 accession number；至少 CC BY | 同上 |
| 伦理 | 本研究仅用公共 GEO 数据，无人类受试者、无动物实验；须在 Methods 明确说明 | https://journals.plos.org/plosone/s/criteria-for-publication |

## 4. 投稿入口（2026-12-06 三重实测）

- **投稿系统 URL**：`https://www.editorialmanager.com/pone/default.aspx`（期刊系统 ID `pone`）。
- 证据 1（期刊官网直接给出）：`https://journals.plos.org/plosone/s/journal-information` 的 "Ready to Submit?" 段落直接列出 "Submission System" 链接，href 即上述 URL。
- 证据 2（官网按钮跟随重定向）：Submission Guidelines 页 "submit your research here" 按钮经 HubSpot 跳转后，最终 URL 为 `https://www.editorialmanager.com/pone/default.aspx?hsCtaAttrib=229456847289`，HTTP 200。
- 证据 3（登录页自述）：直达该 URL 返回 HTTP 200，页面含 `<div id="journalName" class="gray-text">PLOS One`，确认目标刊名；`<title>` 为 Editorial Manager®。
- 提交当天仍从期刊主页 "Submit your manuscript" 再点一次，交叉确认入口未迁移。

## 5. 期刊指标（联网核实，注明来源年份）

| 指标 | 数值 | 来源与年份 |
|---|---|---|
| JCR IF | 2024 JIF **2.6**；2025 JIF **2.8** | 武汉大学图书馆 SCIE 投稿指南系统（2024 IF 2.6，MULTIDISCIPLINARY SCIENCES Q2）；浙大宁波理工学院图书馆期刊库（2025=2.8 Q2，2024=2.6 Q2）。**均为第三方图书馆页面转录，非 WoS 官方直接查询** |
| JCR 分区 | 多学科科学 **Q2**（2024、2025 均 Q2） | 同上 |
| 中科院分区 | 综合性期刊 **3 区**（升级版，2025-03 与 2026-03 页面均列 3 区） | justscience 期刊页（转录中科院分区表，非官方） |
| CiteScore | 不混用、本记录不引用 | — |

**纪律提醒**：IF / 分区均为第三方来源转录，投稿系统若要求填写须以 WoS / 中科院官方当期版本为准；本记录不得作为投稿系统的最终依据。
