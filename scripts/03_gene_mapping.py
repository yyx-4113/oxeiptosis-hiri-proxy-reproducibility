"""Step 3a: resolve gene identifiers from MyGene.info and freeze the mapping.

Usage: python scripts/03_gene_mapping.py

This script exists because gene -> Ensembl mappings must not be written from
memory. Every mapping in the output is backed by a recorded query URL.
"""

from __future__ import annotations

import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from common import ROOT, fetch_text, load_config, path, sha256_file  # noqa: E402


def main() -> int:
    cfg = load_config()
    genes = cfg["geneset"]["human_genes"]
    rows = []
    queried = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")

    for symbol in genes:
        url = (
            f"https://mygene.info/v3/query?q={symbol}&scopes=symbol"
            f"&fields=symbol,ensembl.gene&species=human"
        )
        payload = json.loads(fetch_text(url))
        exact = [h for h in payload.get("hits", []) if h.get("symbol") == symbol]
        if not exact:
            raise RuntimeError(f"No exact symbol hit for {symbol} at MyGene.info")
        hit = max(exact, key=lambda h: h.get("_score", 0))
        ensembl = hit.get("ensembl", {}).get("gene", "")
        if not ensembl:
            raise RuntimeError(f"No Ensembl gene id for {symbol}")
        rows.append(
            {
                "gene_symbol": symbol,
                "ensembl_gene": ensembl,
                "mygene_id": hit.get("_id", ""),
                "match_score": hit.get("_score", ""),
                "source": "MyGene.info v3",
                "query_url": url,
                "queried_utc": queried,
            }
        )

    out_path = path("manifest") / "gene_mapping.tsv"
    with out_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "gene_symbol", "ensembl_gene", "mygene_id", "match_score",
                "source", "query_url", "queried_utc",
            ],
            delimiter="\t",
        )
        writer.writeheader()
        writer.writerows(rows)

    summary = {
        "mapping_file": str(out_path),
        "sha256": sha256_file(out_path),
        "mappings": {r["gene_symbol"]: r["ensembl_gene"] for r in rows},
    }
    (path("logs") / "gene_mapping_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
