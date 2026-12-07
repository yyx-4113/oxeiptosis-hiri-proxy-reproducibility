# 第 10 轮复核台账（2026-12-07）：PLOS ONE 技术退回重提

## 触发

稿件已投稿，编号 **PONE-D-26-61661**。PLOS ONE 编辑部技术检查退回，唯一问题是：
需将 Human Participants Research Checklist 作为 **Other** 文件上传；21 天内重提（截止 2026-12-28，
可申请延长至 2027-01-28）。本轮不代替作者登录投稿系统。

## 核实

- 官网 policy 页要求填写官方 checklist（Last Modified May 2026），下载链接为
  `PLOS_Human_Participants_Research_Checklist_2026.pdf`，共 3 问：
  ① 是否取得伦理批准（未取得须说明理由）；② 前瞻性招募的 Methods 行号；
  ③ 回顾性数据的访问日期与是否可识别个体，并给出 Methods 行号。
- 官方 PDF 为静态表格、无 AcroForm 表单域；本环境不支持直接编辑 PDF，
  故以 Word 版逐项复刻三个问题并填写，附原始 PDF 供核对。
- 检查稿件发现真实缺口：Methods 虽说明"公开去标识数据、无需伦理批准"，
  但未写数据访问日期，而官方第 3 问明确要求。按作者裁决补写。

## 改动（按用户裁决）

1. Methods 第 35 行补写：GEO 数据访问窗口 2026-11-27 至 2026-12-06；作者无法识别个体。
   最早日期有 `data/manifest/geo_audit_report.md`（2026-11-27 08:15 UTC）与
   git commit `1ef28cc`（2026-11-27 16:21 +0800）双重溯源。
2. 版本升 v0.5.4：config、稿件 DAS、cover letter 两份、checklist、UPLOAD_ORDER 同步；
   所有旧 tag（含 v0.5.3）保留不覆盖。
3. 新增重提目录 `submission/resubmission/`：官方空白 PDF、填写完成的 Word 版、
   Enter Comments 回复文本。
4. Checklist 上传 Item Type 必须是 **Other**，不是 Supporting Information。

## 验证

- 重建顺序 `21→19→23→18→15→16`：15 号 78/78、18 号 41/41、17 号 17/17；
  仓库 MANIFEST 146/146。
- 干净 clone 初始与全流程重建后 MANIFEST 均全绿，工作区干净。
- 投稿包 14 项字节/SHA256 与 UPLOAD_ORDER 逐项一致。

## 边界

- 本轮不登录 Editorial Manager、不代替作者提交、不做动物实验。
- APC $2,477 仍为第三方交叉核验值，重提前人工确认 PLOS ONE 行。
- 填写版为 Word 文件；如系统或编辑明确要求 PDF 签名版，需作者自行用 PDF 编辑器填写官方 PDF 后替换。
