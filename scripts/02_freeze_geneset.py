"""Step 2: freeze the study-defined oxeiptosis-axis gene set and checksum it.

Usage: python scripts/02_freeze_geneset.py

The set is intentionally limited to the three mechanistic core genes. It is a
study-defined transcriptional proxy, NOT an MSigDB canonical gene set.
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import load_config, path, sha256_file  # noqa: E402

SOURCE = "Holze C et al. Nat Immunol 2018;19(2):130-140. PMID 29255269. DOI 10.1038/s41590-017-0013-y"


def main() -> int:
    cfg = load_config()
    gs = cfg["geneset"]
    out_dir = path("genesets")
    created = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    human_gmt = out_dir / "oxeiptosis_axis_human.gmt"
    mouse_gmt = out_dir / "oxeiptosis_axis_mouse.gmt"

    human_gmt.write_text(
        "\t".join(
            [
                gs["name"] + "_HS",
                f"STUDY_DEFINED|{SOURCE}|transcriptional_proxy|v{cfg['version']}",
                *gs["human_genes"],
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    mouse_gmt.write_text(
        "\t".join(
            [
                gs["name"] + "_MM",
                f"STUDY_DEFINED|{SOURCE}|transcriptional_proxy|v{cfg['version']}",
                *gs["mouse_orthologs"],
            ]
        )
        + "\n",
        encoding="utf-8",
    )

    checksums = {p.name: sha256_file(p) for p in (human_gmt, mouse_gmt)}
    (out_dir / "SHA256SUMS").write_text(
        "\n".join(f"{digest}  {name}" for name, digest in checksums.items()) + "\n",
        encoding="utf-8",
    )

    provenance = f"""# 氧死亡轴基因集来源与冻结说明

生成时间：{created}
项目版本：{cfg['version']}　随机种子：{cfg['seed']}

## 身份

- 名称：`{gs['name']}`（人 `_HS`，小鼠 `_MM`）
- 人源基因：{', '.join(gs['human_genes'])}
- 小鼠同源基因：{', '.join(gs['mouse_orthologs'])}
- 原始文献：{SOURCE}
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
| `{human_gmt.name}` | `{checksums[human_gmt.name]}` |
| `{mouse_gmt.name}` | `{checksums[mouse_gmt.name]}` |

校验和同时写入 `SHA256SUMS`。任何基因或描述变更必须升版本并重新冻结，
不得覆盖本文件。

## 使用边界

- 不得将本基因集称为"已验证的 oxeiptosis signature"。
- 不得在无湿实验的情况下从评分推断细胞死亡方式。
- 跨物种分析须使用 `_MM` 版本，不得混用。
"""
    (out_dir / "gene_set_provenance.md").write_text(provenance, encoding="utf-8")

    summary = {
        "created_utc": created,
        "human_genes": gs["human_genes"],
        "mouse_genes": gs["mouse_orthologs"],
        "checksums": checksums,
        "files": [str(human_gmt), str(mouse_gmt), str(out_dir / "gene_set_provenance.md")],
    }
    (path("logs") / "geneset_freeze_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
