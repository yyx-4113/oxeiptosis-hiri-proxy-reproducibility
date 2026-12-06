# GitHub 归档操作手册（中文）

## 1. 仓库信息
- 仓库名：`yyx-4113/oxeiptosis-hiri-proxy-reproducibility`（kebab-case）
- 默认分支：`main`
- 当前稿件引用标签：`v0.5.0`（本节下方的 `v0.1.0` 命令仅作首次发布示例；新版本须改标签号，不得覆盖既有 tag）
- 本地构建源：`project/scripts/16_build_repro_repo.py`（从冻结产物复制，不重算）

## 2. 首次创建与发布
1. 在项目根目录运行 `python project/scripts/16_build_repro_repo.py`，生成 `repro_repo/`。
2. 进入 `repro_repo/`，执行：
   - `git init -b main`
   - `git remote add origin https://github.com/yyx-4113/oxeiptosis-hiri-proxy-reproducibility.git`
   - `git add -A && git commit -m "Release v0.1.0: reproducible three-gene oxeiptosis proxy assessment"`
   - `git tag -a v0.1.0 -m "Artifacts supporting manuscript v0.1"`
   - `git push -u origin main --tags`
3. 确认 GitHub Releases 页面存在基于该 tag 的 release；不需要重新上传文件。

## 3. 校验
- 本地或 CI 运行 `python scripts/verify_manifest.py`，输出 `n_fail = 0` 才算完整。
- 稿件 Data Availability 必须写实名 URL + tag，禁止 "available on request"。
- 原始 GEO 数据不入库，仅保留下载地址与 SHA256；README 已说明。

## 4. 更新纪律
- 任何产物改动须升版本并重新生成 MANIFEST；不得覆盖 v0.1.0 标签。
- 基因集、预注册文件的 SHA256 为冻结值，不得静默改动。
