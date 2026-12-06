"""Verify every file listed in MANIFEST.tsv against its recorded SHA256."""
from __future__ import annotations

import csv
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    manifest = ROOT / "MANIFEST.tsv"
    with manifest.open(encoding="utf-8", newline="") as fh:
        rows = list(csv.DictReader(fh, delimiter="\t"))
    n_fail = 0
    for row in rows:
        p = ROOT / row["path"]
        if not p.is_file():
            print(f"FAIL missing: {row['path']}")
            n_fail += 1
            continue
        size_ok = p.stat().st_size == int(row["bytes"])
        hash_ok = sha256(p) == row["sha256"]
        if not (size_ok and hash_ok):
            print(f"FAIL mismatch: {row['path']} size_ok={size_ok} hash_ok={hash_ok}")
            n_fail += 1
    print(f"verify_manifest: {len(rows) - n_fail}/{len(rows)} PASS, {n_fail} FAIL")
    if n_fail:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
