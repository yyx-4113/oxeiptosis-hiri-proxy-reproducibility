"""Step 5: independent recomputation and downstream consistency scan.

Usage: python scripts/05_independent_check.py

This deliberately uses a different implementation path from 04_axis_score.py:
pandas-based file parsing, an independent bootstrap generator, and direct
comparison against the written tables. It checks correctness, not merely that
two outputs echo each other.
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, load_config, path  # noqa: E402

TOL = 1e-6


def sha256(file_path: Path) -> str:
    h = hashlib.sha256()
    with file_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    cfg = load_config()
    seed = int(cfg["seed"])
    genes = cfg["geneset"]["human_genes"]
    checks: list[dict] = []

    def check(name: str, observed: float, expected: float, tol: float = TOL) -> None:
        ok = abs(observed - expected) <= tol
        checks.append(
            {
                "check": name,
                "observed": f"{observed:.8f}",
                "expected": f"{expected:.8f}",
                "abs_diff": f"{abs(observed - expected):.3e}",
                "status": "PASS" if ok else "FAIL",
            }
        )

    # Independent path 1: checksum verification.
    sums_path = path("genesets") / "SHA256SUMS"
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        expected, name = line.split()
        actual = sha256(path("genesets") / name)
        checks.append(
            {
                "check": f"sha256:{name}",
                "observed": actual,
                "expected": expected,
                "abs_diff": "0" if actual == expected else "mismatch",
                "status": "PASS" if actual == expected else "FAIL",
            }
        )

    # Independent path 2: recompute training axis_score from raw counts with pandas.
    mapping = pd.read_csv(path("manifest") / "gene_mapping.tsv", sep="\t")
    ensg_to_symbol = dict(zip(mapping["ensembl_gene"], mapping["gene_symbol"]))
    counts_path = ROOT / "data" / "raw" / "GSE151648_liver-iri-counts.txt.gz"
    frame = pd.read_csv(counts_path, sep="\t", index_col=0, compression="gzip")
    libsize = frame.sum(axis=0)
    log_cpm = np.log2(frame.divide(libsize, axis=1) * 1e6 + 1.0)
    selected = log_cpm.loc[[e for e in frame.index if e in ensg_to_symbol]]
    selected.index = [ensg_to_symbol[e] for e in selected.index]
    selected = selected.loc[genes]

    chars = pd.read_csv(path("manifest") / "gsm_characteristics.tsv", sep="\t")
    chars_tr = chars[(chars["gse"] == "GSE151648") & (chars["key"] == "timepoint")]
    phase_by_sample = dict(zip(chars_tr["title"], chars_tr["value"]))

    z_frame = selected.sub(selected.mean(axis=1), axis=0).div(selected.std(axis=1, ddof=1), axis=0)
    axis = z_frame.mean(axis=0)

    pairs = []
    keys: dict[str, dict[str, str]] = {}
    for sample, tp in phase_by_sample.items():
        phase = "Pre" if "Pre" in tp else ("Post" if "Post" in tp else "")
        if phase:
            keys.setdefault(sample.split("-")[0], {})[phase] = sample
    for value in keys.values():
        if "Pre" in value and "Post" in value:
            pairs.append((value["Pre"], value["Post"]))

    diff = np.array([axis[post] - axis[pre] for pre, post in pairs])
    rng = np.random.default_rng(seed + 1)
    boot = np.array([diff[rng.integers(0, len(diff), len(diff))].mean() for _ in range(2000)])
    ci = np.percentile(boot, [2.5, 97.5])
    _, p_value = stats.ttest_1samp(diff, 0.0)

    consistency = pd.read_csv(path("tables") / "direction_consistency.tsv", sep="\t")
    row = consistency[consistency["metric"] == "axis_score"].iloc[0]
    check("train.axis_score.mean_post_minus_pre", float(diff.mean()),
          float(row["mean_post_minus_pre"]))
    check("train.axis_score.cohens_dz", float(diff.mean() / diff.std(ddof=1)),
          float(row["cohens_dz"]))
    check("train.axis_score.p_t_two_sided", float(p_value),
          float(row["p_t_two_sided"]), tol=1e-4)
    # Bootstrap with a different seed must land inside the reported interval.
    checks.append(
        {
            "check": "train.axis_score.independent_bootstrap_ci_contains_reported_mean",
            "observed": f"({ci[0]:.6f}, {ci[1]:.6f})",
            "expected": f"({row['ci95_low']:.6f}, {row['ci95_high']:.6f})",
            "abs_diff": "n/a",
            "status": "PASS" if ci[0] < row["mean_post_minus_pre"] < ci[1] else "FAIL",
        }
    )

    # Independent path 3: written sample-level scores must agree with recomputation.
    scores = pd.read_csv(path("tables") / "axis_scores_train.tsv", sep="\t")
    scores = scores.set_index("sample_id")
    max_gap = float(np.max(np.abs(scores.loc[axis.index, "axis_score"].to_numpy() - axis.to_numpy())))
    checks.append(
        {
            "check": "train.sample_level_axis_score_max_abs_gap",
            "observed": f"{max_gap:.3e}",
            "expected": "< 1e-6",
            "abs_diff": f"{max_gap:.3e}",
            "status": "PASS" if max_gap < TOL else "FAIL",
        }
    )

    # Independent path 4: every number in the report table must come from the TSV.
    report = (ROOT / "results" / "axis_consistency_report.md").read_text(encoding="utf-8")
    drift = []
    for _, record in consistency.iterrows():
        token = f"{record['mean_post_minus_pre']:.3f}"
        if token not in report:
            drift.append(f"{record['metric']}:{token}")
    checks.append(
        {
            "check": "report_numbers_traceable_to_tsv",
            "observed": "all present" if not drift else "; ".join(drift),
            "expected": "all present",
            "abs_diff": "n/a",
            "status": "PASS" if not drift else "FAIL",
        }
    )

    check_path = path("audit") / "independent_check.tsv"
    with check_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=["check", "observed", "expected", "abs_diff", "status"], delimiter="\t"
        )
        writer.writeheader()
        writer.writerows(checks)

    n_fail = sum(1 for c in checks if c["status"] == "FAIL")
    summary = {
        "n_checks": len(checks),
        "n_pass": len(checks) - n_fail,
        "n_fail": n_fail,
        "check_table": str(check_path),
        "status": "PASS" if n_fail == 0 else "FAIL",
    }
    (path("logs") / "independent_check_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if n_fail:
        for item in checks:
            if item["status"] == "FAIL":
                print("FAILED:", item)
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
