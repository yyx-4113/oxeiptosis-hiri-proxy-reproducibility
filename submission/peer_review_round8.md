# 第 8 轮复核：投稿包可复现性缺陷（2026-12-06）

边界：本轮为项目内部可复现性复核，不是期刊审稿。触发原因是投稿前清单中
“提交当天再次确认干净 clone 全部 PASS”一项，在第 7 轮结论之后重新执行。

## 发现（MAJOR）

**R8-1 干净 clone 中重跑 17 号图表脚本会破坏 MANIFEST。**
- 初态：`git clone --branch v0.5.1`，`scripts/verify_manifest.py` = 144/144 PASS。
- 依次运行 15（78/78）、18（39/39）、17（17/17）后，`verify_manifest.py` = 143/144 FAIL：
  `submission/figures_tables_for_manuscript.md` 期望 6473 字节 / SHA256 `9b08bcc5…`，
  重建后 6527 字节 / SHA256 `9919ac15…`。
- 根因：`17_figures_tables.py` 用 `Path.write_text()` 写 Markdown；Windows 上
  默认把 `\n` 转成 CRLF，而复现仓库 `.gitattributes` 为 `* -text` 且 16 号构建脚本
  统一规范化为 LF。`17` 是投稿包重建流程中的一步，故“重建 → MANIFEST 全绿”
  的既有声明在 Windows 上不成立（与第 1 轮 CRLF/LF 缺陷同源，但在新文件上复发）。
- 修复：改为 `write_bytes(("\n".join(snippets) + "\n").encode("utf-8"))`，显式 LF。
  新增门禁 `regen:figures_tables_lf_writer`（检查写出方式）与
  `regen:figures_tables_no_crlf`（检查分发文件无 CRLF）。18 号门禁 39 → 41 项。

**R8-2 版本号仍有多处硬编码，违反此前已确立的“期望值从分发产物派生”纪律。**
- `16_build_repro_repo.py` 的 `RELEASE_TAG`、`CITATION.cff` 的 `version`、
  `GITHUB_DEPOSIT_SOP.md` 的当前标签均为字面量 `v0.5.1`。
- 修复：从 `config/central_config.json` 派生 `RELEASE_TAG = "v" + CFG["version"]`，
  CITATION 与 SOP 模板随该值生成。稿件 DAS、cover letter、checklist、UPLOAD_ORDER
  统一升到 v0.5.2。15 号门禁原本就从 config 派生期望标签，修复后仍 78/78。

## 已核实不是缺陷

- 投稿包 14 个上传项（DOCX、Fig 1–4、SI 8 项、UPLOAD_MANIFEST）在当前 v0.5.1 目录中
  字节与 SHA256 全部匹配 `UPLOAD_ORDER.md`；远端 tag `v0.5.1` 对象
  `b84bc016…`、commit `b3365a5…` 与本地一致；v0.1.0 tag 对象 `13bb191a…` 未动。
- 15（78/78）、18（修复前 39/39）、17（17/17）在 clone 中均通过；缺陷只出现在
  “重跑脚本后”的一致性，而非报告数字本身。
- PLOS ONE 官网费用页程序化抓取仍丢失期刊名列：`All other articles $2,477`，
  其后多个 `Research Article $2,596/$3,165` 行无法对应到期刊名。因此不把
  $2,477 写成“官网直接核实到 PLOS ONE 行”，保持第三方交叉值口径。

**R8-3 构建顺序错误使 SI 脚本包在 clone 中重建后哈希变化。**
- 首次推送 v0.5.2 后，在干净 clone 重跑 23 号脚本，`verify_manifest.py`
  从 145/145 掉到 143/145：`S2_File_analysis_scripts.zip` 与
  `UPLOAD_MANIFEST.tsv` 不符。逐成员比较发现唯一差异是 zip 内
  `scripts/16_build_repro_repo.py`：项目副本比仓库副本少一行
  `submission/peer_review_round8.md`（本轮新增台账后，先重建了 16，后重建 23）。
- 这不是算法随机性，而是发布顺序缺陷：**16 号脚本变更后必须重跑 23，再重跑 18/16**。
  按 `23 → 18 → 15 → 16` 顺序重建后，项目与 clone 的 SI 字节一致
  （UPLOAD_MANIFEST sha256 `ce6b04b3…`），重新校验 145/145 PASS。
- 处置：v0.5.2 tag 推送后数分钟内发现并修复，按既有先例（v0.4.0）删除并重指
  该 tag 到修复 commit；v0.1.0 tag 对象 `13bb191a…` 及 v0.5.1 及更早快照未动。

## 修复后门槛与版本

- 15 **78/78**、18 **41/41**、17 **17/17**；16 重建 **145** 文件 MANIFEST
  （新增本台账）。
- 版本 v0.5.2；所有 v0.1.x–v0.5.1 旧 tag 保留，不覆盖。
- 投稿动作与湿实验仍为人工项，本轮不代替作者提交，也不执行动物实验。
