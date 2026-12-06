# 第 9 轮复核台账（2026-12-06）：投稿短标题调整

## 触发

用户要求将稿件 Short title 改为 "Oxeiptosis proxy reproducibility in liver injury"（48 字符），
同步到第 3 行并重建 DOCX。

## 改动

1. 稿件第 3 行 Short title 从 "Three-gene oxeiptosis proxy reproducibility"（43 字符）
   改为 "Oxeiptosis proxy reproducibility in liver injury"（48 字符，PLOS ONE 上限 70 字符）。
2. 稿件与 DOCX 的哈希进入仓库 MANIFEST；DAS 指向固定 tag。为保证投稿文件与存档版本一致，
   `central_config.json` 版本从 0.5.2 升到 0.5.3，稿件 DAS、cover letter（两份）、
   pre_submission_checklist、UPLOAD_ORDER 同步。
3. 投稿系统 Short title 栏、数据可用性 tag 写入清单与 UPLOAD_ORDER。
4. 所有 v0.1.0–v0.5.2 旧 tag 保留，不覆盖、不重指。

## 核实后不属于缺陷的项

- 15 号门禁不检查 Short title 内容；18 号门禁检查 DOCX 可重建性、连续行号与表格数，
  短标题改动不影响这些检查项。
- SI 的 8 个文件与稿件正文的数字、统计结果均未改动，只有版本标签与短标题变化。

## 验证

- 重建顺序 `21 → 19 → 23 → 18 → 15 → 16`：与第 8 轮教训一致，脚本或台账变更后必须先重跑 23。
- 15 号稿件门禁、18 号投稿资产门禁、16 号仓库 MANIFEST 全绿。
- 干净 clone 中初始与全流程重建后 MANIFEST 均全绿，工作区干净。
- 投稿包 14 个上传项的字节与 SHA256 逐项匹配 UPLOAD_ORDER。

## 边界

- 本轮只调整短标题与版本标签，不替换统计结果、不改动 SI 文件正文、不投稿、不做动物实验。
- APC $2,477 仍为第三方交叉核验值，官网费用表按期刊名的行抓取不到，提交当天人工确认。
