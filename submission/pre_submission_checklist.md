# 投稿前逐项核对清单（PLOS ONE Research Article）

核对日期：2026-12-06。今天是准备日；**真正提交当天必须重新核对 APC 与投稿入口**（费率按 submission date 计价）。

## 1. 稿件本体

- [x] 稿件 md：`oxeiptosis-proxy-reproducibility_submission_v0.5.md`（文件名 51 字符，≤60）
- [x] 稿件 DOCX：`submission/oxeiptosis-proxy-reproducibility_submission_v0.5.docx`（由 `scripts/21_build_docx.py` 从 md 重建，不再手工生成）
- [x] 摘要 300 词（≤300，按稿件审计脚本词数规则），摘要内无引文；post hoc 队列已在摘要中声明，不只在 Results
- [x] 正文 Fig 1–4 / Table 1–4 已按首次引用升序出现；图注与表格在正文内
- [x] Vancouver 引用 12 条，逐条含年份;卷(期):页；第 7 轮把 [3] 的 2026 更正为 2025（PubMed `pubdate`=2025、卷 16、DOI 均一致），核验表 `data/manifest/reference_verification.tsv` 随仓库分发，门禁 `reference_years_match_pubmed` 从该表派生期望值
- [x] 作者无 MD/PhD/MS 头衔；单位全称正确
- [x] Data Availability 为实名仓库 URL + tag，无 "available on request"
- [x] 数字审计 `15_manuscript_audit.py` **78/78 PASS**（含 Study 4 的数值/标签/样本核算/预注册哈希，以及第 7 轮新增的 S4 可重跑性、最大变化派生、引用年份核验 3 项门禁；IRI 分层 CI 与 release tag 均为派生式）
- [x] 图表/资产审计 `18_submission_assets_audit.py` **41/41 PASS**（Table 1 现 13 行、Table 3 含 H4a/H4b 且逐行回溯产物、Table 4 为 8 条、DOCX 可重建性/行号/表格数，及第 8 轮新增的两条重建确定性门禁）
- [x] 空间分析已落实：GSE315482 的 4 张 Visium 切片 spot 层面共检出率 3.3–7.2%，摘要/结果/图 3 三处一致；2 个无上载矩阵的 scRNA 样本已在 Methods 与 Table 1 披露

### 提交前必须人工完成的一项

- [x] **连续行号（2026-12-06 已完成）**：DOCX 的 `word/document.xml` 中 `<w:sectPr>` 写入 `<w:lnNumType w:countBy="1" w:start="1" w:restart="continuous"/>`，由 `scripts/19_add_line_numbers.py` 生成并验证幂等；除该节点外所有 zip 成员逐字节不变。脚本写入的是 Word 原生"布局 → 行号 → 连续"对应字段，Word/WPS 打开即显示连续行号。PLOS ONE 原文要求 "Include page numbers and line numbers in the manuscript file. Use continuous line numbers (do not restart the numbering on each page)."（2026-12-06 核实）。**投稿前请在 Word 中目视确认首页与末页行号连续。**

## 2. 图与表上传方式

- [x] 图文件为单独 PNG（300 dpi）：`submission/figures/fig1_study_flow.png` 至 `fig4_model_control.png`
- [ ] 上传时按首次出现顺序命名/标记为 Fig 1–4；图注保留在正文，不放入图片文件
- [x] Table 1–4 已嵌入正文，不单独上传
- [x] 补充材料清单 8 项（S1–S5 Table、S1–S3 File）已列于稿件 References 之后的 Supporting Information；S5 Table 承载 Study 4 的探针映射、排除名单、逐基因与 CRC-Met 敏感性结果

## 3. 数据安全与伦理

- [x] 仅用公共 GEO 数据，无人类受试者、无动物实验；Methods 已明确
- [x] 预注册冻结文件与 SHA256 已入仓库
- [x] 湿实验最小验证方案已写为 `submission/wet_lab_minimal_validation_protocol.md`；本次投稿不包含湿实验结果，不需要伦理批件

## 4. 仓库与版本

- [x] 仓库：`https://github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility`（public）
- [x] tag v0.1.0：分析产物；v0.1.1：图表；v0.1.2/v0.1.3：版本引用统一。全部 v0.1.x **保留不覆盖**（v0.1.0 tag 对象 `13bb191a…` / commit `4440eca…`）。
- [x] **tag v0.2.3（同行评审第 1 轮后）**：修复 MANIFEST CRLF/LF 字节不一致；纳入独立种子 CI 重算、预注册决策说明、Human Participants Checklist、同行评审台账。
- [x] **tag v0.3.0（第 5 轮编辑审核后）**：新增空间 spot 层面分析表、bootstrap 稳健性表、DOCX 可重建脚本（21）、参考文献完整性门禁。
- [x] **tag v0.4.0（第 6 轮：精度与样本量追问后）**：bootstrap **10,000 次升为主分析**（点估计不变，无区间跨零关系改变）；纳入 GSE228783 SuperSeries 的两个配对人体队列（GSE228781 69 样本/11 例、GSE228782 83 样本/21 例，共 152 样本）作为 **post hoc 扩展**，分析计划先哈希后跑；稿件升 v0.4，Data Availability/cover letter/本清单统一指向 v0.4.0。
- [x] **tag v0.5.0（第 7 轮编辑审核后）**：S4 bootstrap precision 表改为脚本可重跑（历史 1,000 次 vs 主分析 10,000 次，列名与配置对齐）；参考文献 [3] 年份更正为 2025 并分发 PubMed 核验表；清理 Study 4 脚本死代码；摘要/结果措辞校准。稿件、cover letter、本清单统一指向 v0.5.0
- [x] **tag v0.5.1（投稿包准备，历史版本）**：新增 `scripts/23_build_supporting_information.py`，从冻结产物生成 8 个可单独上传的 Supporting Information 文件（S1–S5 Table、S1–S3 File）及 `UPLOAD_MANIFEST.tsv`；稿件/cover letter 的数据可用性标签当时为 v0.5.1
- [x] **tag v0.5.2（第 8 轮可复现性修复）**：`17_figures_tables.py` 改为显式写 LF 字节；在干净 clone 重跑 17 曾使 MANIFEST 从 144/144 掉到 143/144（Windows `Path.write_text` 产生 CRLF），修复后新增 `regen:figures_tables_lf_writer` 与 `regen:figures_tables_no_crlf` 两条门禁；版本号改由 `central_config.json` 派生，CITATION/SOP 不再硬编码；稿件/cover letter/清单/上传包 DAS 统一指向 v0.5.2
- [x] CITATION.cff / MIT LICENSE / README / GITHUB_DEPOSIT_SOP.md / author_verification_statement.md / release.yml 齐全
- [x] **tag v0.5.3（短标题调整，历史版本）**：稿件 Short title 改为 "Oxeiptosis proxy reproducibility in liver injury"（48 字符，PLOS ONE 上限 70）；投稿系统 Short title 栏填同一字符串
- [x] **tag v0.5.4（PLOS 技术退回重提）**：稿件 Methods 补写 GEO 数据访问日期（2026-11-27 至 2026-12-06）与"作者无法识别个体"声明；按官方 2026-05 版模板填写 Human Participants Research Checklist，作为 Other 文件上传；DAS/cover letter/上传包 tag 同步 v0.5.4，旧 tag 全保留
- [ ] **提交当天：再次确认 v0.5.4 远端可访问、MANIFEST 在干净 clone 中全部 PASS（第 8 轮见 `peer_review_round8.md`，第 9 轮见 `peer_review_round9.md`，第 10 轮重提见 `peer_review_round10.md`）**

## 5. Cover letter 与投稿系统填报

- [x] `project/submission/cover_letter.md` 已起草
- [x] Cover letter 不写"novelty"主张、不写减免费用请求（PLOS ONE 指南明确要求在系统中另行填写费用援助）
- [ ] 复制 cover letter 到 Editorial Manager 文本框；核对姓名/邮箱/ORCID
- [ ] 文章类型选 **Research Article**
- [ ] 系统课题分类建议：Bioinformatics and computational biology / Computational biology
- [ ] 关键词建议：oxeiptosis; hepatic ischemia-reperfusion injury; transcriptional proxy; reproducibility; permutation test
- [ ] 数据可用性栏填写仓库 URL + tag v0.5.4
- [ ] Short title 栏填写 `Oxeiptosis proxy reproducibility in liver injury`
- [ ] 伦理栏填 "Not applicable; publicly available de-identified GEO data only"
- [ ] 利益冲突：无；基金：无具体资助
- [ ] Build PDF for Approval → 逐页核对行号、页码、图表顺序 → Approve

## 6. APC 与入口（2026-12-06 核实；提交当天复核）

- 官网：`https://plos.org/fees` 写 "Fees are subject to change and charged at the applicable rates effective on your submission date."
- 同页列出 "All other articles $2,477"；PLOS ONE 具体 2,477 金额另经 journalfees.com 交叉核验（checked 2026-10-21）与 pubrica（read 2026-10-08）确认
- 官网当前页抓取丢失期刊名列，故不宣称已从本次抓取直接读到 "PLOS ONE — $2,477"；按既有三源交叉值 US$2,477 预算，提交当天在官网表格中人工确认
- Research4Life Group A 且无外部经费免费；Group B 其他期刊 $940；个案 PFA 须投稿时申请
- **投稿入口：https://www.editorialmanager.com/pone/default.aspx**（期刊系统 ID `pone`）。2026-12-06 三重实测：①期刊信息页 "Ready to Submit?" 直接列出 "Submission System" 链接即该 URL；②期刊页 "submit your research here" 按钮重定向至该 URL（带 `hsCtaAttrib` 跟踪参数）；③直达该 URL 返回 HTTP 200，登录页 `<div id="journalName">PLOS One`。提交当天仍从期刊主页再点一次按钮交叉确认入口未迁移

## 6a. Supporting Information 上传顺序（文件已生成，见 `submission/supporting_information/`）

| 顺序 | 文件 | 系统标签 | 说明 |
|---|---|---|---|
| 1 | `S1_Table_audit_trails.tsv` | S1 Table | 全部审计轨迹 + spot 层面空间检出 |
| 2 | `S2_Table_probe_selection.tsv` | S2 Table | GPL570 / GPL5759 探针选择 |
| 3 | `S3_Table_scrna_marker_correlations.tsv` | S3 Table | 单细胞 marker 相关全表 |
| 4 | `S4_Table_bootstrap_precision.tsv` | S4 Table | 1,000 次历史 vs 10,000 次主分析区间 |
| 5 | `S5_Table_study4.tsv` | S5 Table | Study 4 探针/排除/配对/逐基因/CRC 敏感 |
| 6 | `S1_File_preregistration_and_decisions.md` | S1 File | 预注册与决策文档 + SHA256 |
| 7 | `S2_File_analysis_scripts.zip` | S2 File | 脚本、配置、基因集出处 |
| 8 | `S3_File_human_participants_checklist.md` | S3 File | Human Participants Checklist |

- [x] 8 个文件由 `scripts/23_build_supporting_information.py` 从冻结产物生成，脚本可重跑且 S2 File zip 字节一致；逐文件 SHA256 见 `submission/supporting_information/UPLOAD_MANIFEST.tsv`
- [ ] 上传时在系统中逐项填写上表标签与说明；稿件 Supporting Information 段落已列出同样 8 项

## 7. 不可跨越的边界

- 不把本稿描述为 commentary / opinion / perspective
- 不写 "oxeiptosis activation"；统一写 "transcriptional proxy of the oxeiptosis axis"
- 不写 "proved / confirmed that oxeiptosis"；阴性写 "did not detect / not supported"
- 不在 cover letter 或稿件中声称 novelty 是录用依据
