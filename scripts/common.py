"""Shared utilities for the oxeiptosis-HIRI project.

All paths are resolved relative to the project root (parent of scripts/).
No external dependencies beyond the Python standard library are required here.
"""

from __future__ import annotations

import hashlib
import json
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "central_config.json"


def load_config() -> dict[str, Any]:
    with CONFIG_PATH.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def path(key: str) -> Path:
    cfg = load_config()
    target = ROOT / cfg["paths"][key]
    target.mkdir(parents=True, exist_ok=True)
    return target


def sha256_file(file_path: Path) -> str:
    digest = hashlib.sha256()
    with file_path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(65536), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch_text(url: str, retries: int = 3, delay: float = 0.4) -> str:
    request = urllib.request.Request(
        url,
        headers={"User-Agent": "oxeiptosis-hiri-audit/0.1 (academic metadata verification)"},
    )
    last_error: Exception | None = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(request, timeout=90) as response:
                return response.read().decode("utf-8", errors="replace")
        except (urllib.error.URLError, TimeoutError) as exc:
            last_error = exc
            if attempt < retries - 1:
                time.sleep(delay * (attempt + 1))
    raise RuntimeError(f"Failed to fetch {url}: {last_error}")


def write_tsv(rows: list[dict[str, Any]], columns: list[str], out_path: Path) -> None:
    out_path.parent.mkdir(parents=True, exist_ok=True)
    with out_path.open("w", encoding="utf-8", newline="") as handle:
        handle.write("\t".join(columns) + "\n")
        for row in rows:
            handle.write("\t".join(str(row.get(col, "")) for col in columns) + "\n")


def parse_soft_samples(text: str) -> tuple[list[dict[str, Any]], dict[str, str]]:
    """Parse a GEO SOFT text document downloaded with targ=gsm.

    Returns a list of sample dictionaries and a dictionary of series-level fields.
    """
    samples: list[dict[str, Any]] = []
    series_fields: dict[str, str] = {}
    current: dict[str, Any] | None = None

    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("^SAMPLE = "):
            current = {"gsm": line.split("=", 1)[1].strip(), "characteristics": []}
            samples.append(current)
            continue
        if line.startswith("^SERIES = "):
            series_fields["series"] = line.split("=", 1)[1].strip()
            current = None
            continue
        if not line.startswith("!") or current is None:
            continue
        if "=" not in line:
            continue
        key, value = line[1:].split("=", 1)
        key = key.strip()
        value = value.strip()
        if key == "Sample_characteristics_ch1":
            current["characteristics"].append(value)
        elif key == "Sample_title":
            current["title"] = value
        elif key == "Sample_organism_ch1":
            current["organism"] = value
        elif key == "Sample_taxid_ch1":
            current["taxid"] = value
        elif key == "Sample_source_name_ch1":
            current["source_name"] = value
        elif key == "Sample_platform_id":
            current["platform"] = value
        elif key == "Sample_status":
            current["status"] = value
        elif key == "Sample_type":
            current["sample_type"] = value
        elif key == "Sample_supplementary_file_1":
            current["supplementary_file"] = value
        elif key == "Sample_relation" and value.startswith("SRA:"):
            current["sra"] = value
        elif key.startswith("Sample_") and key not in current:
            current[key] = value
        elif key.startswith("Series_") and key not in series_fields:
            series_fields[key] = value

    for sample in samples:
        parsed: dict[str, str] = {}
        for entry in sample.get("characteristics", []):
            if ":" in entry:
                k, v = entry.split(":", 1)
                parsed[k.strip()] = v.strip()
            else:
                parsed.setdefault("unparsed", entry)
        sample["chars"] = parsed
    return samples, series_fields


def parse_series_self(text: str) -> dict[str, str]:
    fields: dict[str, str] = {}
    for raw_line in text.splitlines():
        line = raw_line.rstrip()
        if line.startswith("^SERIES ="):
            fields["series"] = line.split("=", 1)[1].strip()
            continue
        if not line.startswith("!") or "=" not in line:
            continue
        key, value = line[1:].split("=", 1)
        fields[key.strip()] = value.strip()
    return fields
