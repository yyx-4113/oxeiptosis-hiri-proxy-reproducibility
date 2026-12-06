"""Step 1: verify every GEO series against the original NCBI records.

Usage: python scripts/01_geo_metadata_audit.py

Outputs (all under project/):
  data/raw/geo_soft/<GSE>_self.soft.txt   raw series SOFT
  data/raw/geo_soft/<GSE>_gsm.soft.txt    raw sample SOFT
  data/manifest/data_manifest.tsv         one row per GSE
  data/manifest/gsm_characteristics.tsv   long table of sample characteristics
  data/manifest/geo_audit_report.md       human-readable verification report
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import (  # noqa: E402
    ROOT,
    fetch_text,
    load_config,
    parse_series_self,
    parse_soft_samples,
    path,
    sha256_file,
    write_tsv,
)

GEO_BASE = "https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi"


def soft_url(gse: str, target: str) -> str:
    return f"{GEO_BASE}?acc={gse}&targ={target}&form=text&view=brief"


def cache_soft(gse: str, target: str) -> tuple[Path, str]:
    out_dir = path("raw_soft")
    out_path = out_dir / f"{gse}_{target}.soft.txt"
    text = fetch_text(soft_url(gse, target))
    out_path.write_text(text, encoding="utf-8")
    return out_path, sha256_file(out_path)


def count_characteristics(samples: list[dict]) -> dict[str, Counter]:
    result: dict[str, Counter] = {}
    for sample in samples:
        for key, value in sample.get("chars", {}).items():
            result.setdefault(key, Counter())[value] += 1
    return result


def main() -> int:
    cfg = load_config()
    manifest_rows: list[dict] = []
    char_rows: list[dict] = []
    report_lines: list[str] = []
    utc_now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    report_lines.append("# GEO 元数据复核报告")
    report_lines.append("")
    report_lines.append(f"生成时间：{utc_now}")
    report_lines.append("")
    report_lines.append("数据来源：NCBI GEO 官方 SOFT 记录（`acc.cgi?form=text&view=brief`）。")
    report_lines.append("每一行均可由 `data/raw/geo_soft/` 下的原始文件与 SHA256 复现。")
    report_lines.append("")
    report_lines.append("## 汇总")
    report_lines.append("")
    report_lines.append("| GSE | 角色 | 物种 | 实测样本数 | 平台 | 类型 | 声称内容 | 状态 |")
    report_lines.append("|---|---|---|---:|---|---|---|---|")

    for entry in cfg["datasets"]:
        gse = entry["gse"]
        try:
            self_path, self_sha = cache_soft(gse, "self")
            gsm_path, gsm_sha = cache_soft(gse, "gsm")
            series = parse_series_self(self_path.read_text(encoding="utf-8"))
            samples, _ = parse_soft_samples(gsm_path.read_text(encoding="utf-8"))
            status = "OK"
        except Exception as exc:  # keep going, report the failure explicitly
            series, samples = {}, []
            self_sha = gsm_sha = ""
            status = f"ERROR: {type(exc).__name__}: {exc}"
            (path("raw_soft") / f"{gse}_error.txt").write_text(str(exc), encoding="utf-8")

        counts = count_characteristics(samples)

        def phase_from_title(title: str) -> str:
            lowered = title.lower()
            if "post" in lowered:
                return "Post"
            if "pre" in lowered:
                return "Pre"
            if "don" in lowered:
                return "Don"
            return ""

        for sample in samples:
            phase = phase_from_title(sample.get("title", ""))
            sample["phase"] = phase
            if phase:
                counts.setdefault("title_derived_phase", Counter())[phase] += 1
            for key, value in sample.get("chars", {}).items():
                char_rows.append(
                    {
                        "gse": gse,
                        "gsm": sample.get("gsm", ""),
                        "title": sample.get("title", ""),
                        "key": key,
                        "value": value,
                        "phase": phase,
                        "organism": sample.get("organism", ""),
                        "platform": sample.get("platform", ""),
                        "sample_type": sample.get("sample_type", ""),
                    }
                )

        manifest_rows.append(
            {
                "gse": gse,
                "role": entry["role"],
                "priority": entry["priority"],
                "species_claimed": entry["species"],
                "species_observed": samples[0].get("organism", "") if samples else "",
                "n_samples_observed": len(samples),
                "platform": series.get("Series_platform_id", ""),
                "gdstype": series.get("Series_type", ""),
                "date": series.get("Series_pdat", ""),
                "title": series.get("Series_title", ""),
                "claimed": entry["claimed"],
                "status": status,
                "self_soft_sha256": self_sha,
                "gsm_soft_sha256": gsm_sha,
                "self_url": soft_url(gse, "self"),
                "gsm_url": soft_url(gse, "gsm"),
            }
        )

        report_lines.append(
            f"| {gse} | {entry['role']} | {entry['species']} | {len(samples)} | "
            f"{series.get('Series_platform_id', '-')} | {series.get('Series_type', '-').replace('|', '/')} | "
            f"{entry['claimed']} | {status} |"
        )

        report_lines.append("")
        report_lines.append(f"### {gse} — {series.get('Series_title', '(unavailable)')}")
        report_lines.append("")
        report_lines.append(f"- 实测样本数：**{len(samples)}**；声称：{entry['claimed']}")
        report_lines.append(
            f"- 物种：{samples[0].get('organism', '-') if samples else '-'}；平台：{series.get('Series_platform_id', '-')}；"
            f"发布日期：{series.get('Series_pdat', '-')}"
        )
        report_lines.append(f"- 状态：{status}")
        report_lines.append(f"- 原始记录：`{self_path.name if self_sha else '-'}` / `{gsm_path.name if gsm_sha else '-'}`")
        if counts:
            report_lines.append("- 样本特征字段取值分布：")
            for key in sorted(counts):
                values = ", ".join(f"`{v}` × {n}" for v, n in sorted(counts[key].items()))
                report_lines.append(f"  - `{key}`: {values}")
        else:
            report_lines.append("- 未解析到样本特征字段。")
        report_lines.append("")

    write_tsv(
        manifest_rows,
        [
            "gse", "role", "priority", "species_claimed", "species_observed", "n_samples_observed",
            "platform", "gdstype", "date", "title", "claimed", "status",
            "self_soft_sha256", "gsm_soft_sha256", "self_url", "gsm_url",
        ],
        path("manifest") / "data_manifest.tsv",
    )
    write_tsv(
        char_rows,
        ["gse", "gsm", "title", "key", "value", "phase", "organism", "platform", "sample_type"],
        path("manifest") / "gsm_characteristics.tsv",
    )

    report_lines.append("## 复核结论边界")
    report_lines.append("")
    report_lines.append("- 本报告只核实 GEO 元数据，不核实表达矩阵内容、不重算任何统计量。")
    report_lines.append("- 凡标记为 ERROR 的条目不得进入后续分析。")
    report_lines.append("- `characteristics` 中的分组标签是提交者自述，不等于独立的实验验证。")
    report_lines.append("")
    (path("manifest") / "geo_audit_report.md").write_text(
        "\n".join(report_lines) + "\n", encoding="utf-8"
    )

    summary = {
        "generated_utc": utc_now,
        "n_datasets": len(manifest_rows),
        "n_ok": sum(1 for row in manifest_rows if row["status"] == "OK"),
        "n_error": sum(1 for row in manifest_rows if row["status"] != "OK"),
        "manifest": str(path("manifest") / "data_manifest.tsv"),
    }
    (path("logs") / "geo_audit_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
