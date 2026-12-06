"""Step 20 (rounds 5-7): precision of the reported 95% bootstrap intervals.

Round 5 ran the primary analysis with 1,000 paired resamples and used this
script to quantify Monte Carlo error by recomputing every interval with 10,000
resamples. Round 6 made 10,000 the primary count; the 1,000-resample run is
retained here as the *historical* comparison reported in S4 Table. Both
streams use the same per-metric seed, so the historical 1,000 draws are a
prefix of the primary 10,000 draws and only the extra replicates differ.

The primary count is read from central_config.json; the historical count is
fixed at 1,000 because it describes the analysis actually run in round 5.
Re-running this script under the shipped configuration therefore regenerates
the shipped table (round 7, R7-1); no gate may hard-code a bound from it.

Inputs are the frozen per-sample score tables; paired differences are rebuilt
with the same pairing rules as 04_axis_score.py, imported rather than
re-implemented.

Usage: python scripts/20_bootstrap_stability.py
"""
from __future__ import annotations

import csv
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import load_config, path  # noqa: E402

METRICS = ("z_KEAP1", "z_PGAM5", "z_AIFM1", "axis_score", "directional_proxy")
HISTORICAL_N = 1000  # round-5 primary; fixed historical fact, not a tunable threshold


def load_module(name: str, filename: str):
    spec = importlib.util.spec_from_file_location(name, ROOT / "scripts" / filename)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_scores(name: str) -> list[dict]:
    with (path("tables") / name).open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t"))


def train_pairs(rows: list[dict]) -> list[tuple[int, int]]:
    by_key: dict[str, dict[str, int]] = {}
    for idx, row in enumerate(rows):
        phase = row["phase"].lower()
        if phase.startswith("pre"):
            by_key.setdefault(row["title"].split("-")[0], {})["Pre"] = idx
        elif phase.startswith("post"):
            by_key.setdefault(row["title"].split("-")[0], {})["Post"] = idx
    return [(v["Pre"], v["Post"]) for v in by_key.values() if "Pre" in v and "Post" in v]


def validation_pairs(rows: list[dict], mod) -> list[tuple[int, int]]:
    title_by_sample = {row["sample_id"]: row["title"] for row in rows}
    index = {row["sample_id"]: i for i, row in enumerate(rows)}
    return [(index[pre], index[post]) for pre, post in mod.build_pairs(title_by_sample)]


def ci(diff: np.ndarray, n_boot: int, seed: int) -> tuple[float, float]:
    rng = np.random.default_rng(seed)
    n = len(diff)
    means = np.array([diff[rng.integers(0, n, n)].mean() for _ in range(n_boot)])
    lo, hi = np.percentile(means, [2.5, 97.5])
    return float(lo), float(hi)


def main() -> int:
    import hashlib

    cfg = load_config()
    base_seed = int(cfg["seed"])
    boot_n = int(cfg["analysis"]["bootstrap_n"])
    mod = load_module("axis_score_04", "04_axis_score.py")

    cohorts = [
        ("GSE151648", read_scores("axis_scores_train.tsv"), train_pairs),
        ("GSE12720", read_scores("axis_scores_validation.tsv"),
         lambda rows: validation_pairs(rows, mod)),
    ]

    rows_out: list[dict] = []
    for dataset, rows, pair_fn in cohorts:
        pairs = pair_fn(rows)
        if not pairs:
            raise RuntimeError(f"No pairs rebuilt for {dataset}")
        for metric in METRICS:
            values = np.array([float(r[metric]) for r in rows])
            diff = np.array([values[post] - values[pre] for pre, post in pairs])
            key = f"{base_seed}|{dataset}|{metric}".encode("utf-8")
            seed = int.from_bytes(hashlib.sha256(key).digest()[:8], "big")
            lo_h, hi_h = ci(diff, HISTORICAL_N, seed)
            lo_p, hi_p = ci(diff, boot_n, seed)
            rows_out.append({
                "dataset": dataset,
                "metric": metric,
                "n_pairs": len(pairs),
                "boot_n_historical": HISTORICAL_N,
                "ci_low_historical": f"{lo_h:.6f}",
                "ci_high_historical": f"{hi_h:.6f}",
                "boot_n_primary": boot_n,
                "ci_low_primary": f"{lo_p:.6f}",
                "ci_high_primary": f"{hi_p:.6f}",
                "abs_delta_low": f"{abs(lo_p - lo_h):.6f}",
                "abs_delta_high": f"{abs(hi_p - hi_h):.6f}",
                "mean_diff": f"{diff.mean():.6f}",
            })

    out_path = path("tables") / "bootstrap_stability.tsv"
    with out_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows_out[0].keys()),
                                delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows_out)

    max_delta = max(max(float(r["abs_delta_low"]), float(r["abs_delta_high"]))
                    for r in rows_out)
    worst = max(rows_out,
                key=lambda r: max(float(r["abs_delta_low"]), float(r["abs_delta_high"])))
    summary = {
        "table": "results/tables/bootstrap_stability.tsv",
        "bootstrap_n_historical": HISTORICAL_N,
        "bootstrap_n_primary": boot_n,
        "n_metric_cohort_cells": len(rows_out),
        "max_abs_ci_bound_change": round(max_delta, 4),
        "worst_cell": f"{worst['dataset']}/{worst['metric']}",
        "all_bounds_change_lt_0.02": max_delta < 0.02,
    }
    (path("logs") / "bootstrap_stability_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
