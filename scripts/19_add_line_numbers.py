#!/usr/bin/env python3
"""Add continuous line numbering to the submission DOCX (OOXML edit).

PLOS ONE requires consecutive line numbers across the manuscript. The local
DOCX toolchain has no line-number API, so we write the OOXML node directly:

    <w:lnNumType w:countBy="1" w:start="1" w:restart="continuous"/>

inserted into the single <w:sectPr> of word/document.xml, after <w:pgMar>
(ECMA-376 CT_SectPr child order). All other zip members are copied byte-for-byte.

Idempotent: running twice leaves the file unchanged.
"""
from __future__ import annotations

import hashlib
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

# Resolve in both layouts: source project (project/submission) and clean clone
# (submission/ at the repository root), so the documented reproduction commands
# work after cloning.
_BASE = Path(__file__).resolve().parents[1]
_NAME = "oxeiptosis-proxy-reproducibility_submission_v0.4.docx"
DOCX = (_BASE / "submission" / _NAME if (_BASE / "submission" / _NAME).exists()
        else _BASE.parent / "project" / "submission" / _NAME)
PART = "word/document.xml"
NODE = '<w:lnNumType w:countBy="1" w:start="1" w:restart="continuous"/>'


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def main() -> None:
    if not DOCX.exists():
        raise SystemExit(f"Missing DOCX: {DOCX}")

    with zipfile.ZipFile(DOCX) as z:
        names = z.namelist()
        originals = {n: z.read(n) for n in names}
        infos = {i.filename: i for i in z.infolist()}

    xml = originals[PART].decode("utf-8")
    if "lnNumType" in xml:
        if NODE in xml:
            print(f"ALREADY PRESENT: {DOCX.name}; no change (sha256 {sha256(DOCX.read_bytes())[:16]})")
            return
        raise SystemExit("lnNumType exists with unexpected attributes; refusing to overwrite")

    # exactly one sectPr in the body, inserted after pgMar per CT_SectPr order
    sects = list(re.finditer(r"<w:sectPr\b.*?</w:sectPr>", xml, re.S))
    if len(sects) != 1:
        raise SystemExit(f"Expected 1 sectPr, found {len(sects)}; refusing ambiguous edit")
    sect = sects[0].group(0)
    if "<w:pgMar" not in sect:
        raise SystemExit("sectPr has no pgMar; refusing ambiguous insertion point")
    new_sect = re.sub(r"(<w:pgMar\b[^>]*/>)", r"\1" + NODE, sect, count=1)
    if new_sect == sect:
        raise SystemExit("Failed to insert line-number node")
    new_xml = xml[: sects[0].start()] + new_sect + xml[sects[0].end() :]

    # verify the ONLY textual change is the inserted node
    if new_xml.replace(NODE, "", 1) != xml:
        raise SystemExit("OOXML change scope check failed; aborting")

    before = sha256(DOCX.read_bytes())
    with tempfile.NamedTemporaryFile(delete=False, suffix=".docx", dir=DOCX.parent) as tmp:
        tmp_path = Path(tmp.name)
    try:
        with zipfile.ZipFile(tmp_path, "w") as zout:
            for name in names:
                data = new_xml.encode("utf-8") if name == PART else originals[name]
                info = infos[name]
                # preserve compression type, timestamps and external attrs
                zi = zipfile.ZipInfo(name, date_time=info.date_time)
                zi.compress_type = info.compress_type
                zi.external_attr = info.external_attr
                zi.internal_attr = info.internal_attr
                zi.create_system = info.create_system
                zout.writestr(zi, data)
        shutil.move(str(tmp_path), DOCX)
    finally:
        if tmp_path.exists():
            tmp_path.unlink()

    after = sha256(DOCX.read_bytes())
    print(f"Added continuous line numbering to {DOCX.name}")
    print(f"sha256 {before[:16]} -> {after[:16]}")

    # postconditions
    with zipfile.ZipFile(DOCX) as z:
        check = z.read(PART).decode("utf-8")
        check_sect = re.search(r"<w:sectPr\b.*?</w:sectPr>", check, re.S).group(0)
        assert NODE in check_sect
        for n in names:
            if n != PART:
                assert z.read(n) == originals[n], f"unexpected change in {n}"
        assert check.replace(NODE, "", 1) == xml
    print("verified: lnNumType continuous; all other zip members byte-identical")


if __name__ == "__main__":
    main()
