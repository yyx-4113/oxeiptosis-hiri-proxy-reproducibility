"""Step 21 (review round 5, R3): build the submission DOCX from the manuscript markdown.

The v0.2.3 DOCX was produced by an unscripted step, so the submitted file could
not be regenerated from the repository - a reproducibility gap in a paper about
reproducibility. This script makes the conversion part of the pipeline:

  - headings, paragraphs, captions and pipe tables from the markdown source
  - Times New Roman 12 pt, double spacing, page numbers in the footer
  - figures are NOT embedded (PLOS ONE requires separate figure files)

Continuous line numbers are added afterwards by 19_add_line_numbers.py, because
python-docx has no line-number API.

Usage: python scripts/21_build_docx.py
"""
from __future__ import annotations

import re
import shutil
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT.parent
MANUSCRIPT_NAME = "oxeiptosis-proxy-reproducibility_submission_v0.4.md"
SOURCE = (PROJECT / MANUSCRIPT_NAME
          if (PROJECT / MANUSCRIPT_NAME).exists()
          else ROOT / "manuscript" / MANUSCRIPT_NAME)
OUT = ROOT / "submission" / MANUSCRIPT_NAME.replace(".md", ".docx")


def add_page_number(paragraph) -> None:
    run = paragraph.add_run()
    field = OxmlElement("w:fldSimple")
    field.set(qn("w:instr"), "PAGE")
    run._r.addnext(field)


def add_runs(paragraph, text: str) -> None:
    """Render **bold** spans; all other markdown markers are stripped."""
    for part in re.split(r"(\*\*[^*]+\*\*)", text):
        if not part:
            continue
        if part.startswith("**") and part.endswith("**"):
            run = paragraph.add_run(part[2:-2])
            run.bold = True
        else:
            paragraph.add_run(part.replace("`", ""))


def split_row(line: str) -> list[str]:
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return [c.replace("**", "") for c in cells]


def normalise_zip(path: Path) -> None:
    """Rewrite the package with fixed member timestamps and sorted order.

    python-docx stamps every member with the current time, so two builds of the
    same source produce different bytes and the file cannot be hashed in a
    MANIFEST. Fixing the timestamps makes the build reproducible; the extracted
    XML is byte-identical either way (checked in review round 5).
    """
    tmp = path.with_suffix(".tmp")
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for name in sorted(src.namelist()):
            info = zipfile.ZipInfo(name, date_time=(1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o600 << 16
            dst.writestr(info, src.read(name))
    shutil.move(str(tmp), str(path))


def main() -> int:
    lines = SOURCE.read_text(encoding="utf-8").split("\n")
    doc = Document()
    style = doc.styles["Normal"]
    style.font.name = "Times New Roman"
    style.font.size = Pt(12)
    style.paragraph_format.line_spacing = 2.0
    style.paragraph_format.space_after = Pt(0)

    footer_par = doc.sections[0].footer.paragraphs[0]
    footer_par.alignment = WD_ALIGN_PARAGRAPH.CENTER
    add_page_number(footer_par)

    i = 0
    n_tables = 0
    while i < len(lines):
        line = lines[i].rstrip()
        stripped = line.strip()

        if not stripped or stripped == "---":
            i += 1
            continue

        # pipe table
        if stripped.startswith("|") and i + 1 < len(lines) and set(lines[i + 1].strip()) <= set("|-: "):
            header = split_row(stripped)
            i += 2
            body = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                body.append(split_row(lines[i]))
                i += 1
            table = doc.add_table(rows=1, cols=len(header))
            table.style = "Table Grid"
            for j, text in enumerate(header):
                cell = table.rows[0].cells[j]
                cell.text = ""
                run = cell.paragraphs[0].add_run(text)
                run.bold = True
                run.font.size = Pt(8.5)
                cell.paragraphs[0].paragraph_format.line_spacing = 1.0
            for row in body:
                cells = table.add_row().cells
                for j, text in enumerate(row[:len(header)]):
                    cells[j].text = ""
                    run = cells[j].paragraphs[0].add_run(text)
                    run.font.size = Pt(8.5)
                    cells[j].paragraphs[0].paragraph_format.line_spacing = 1.0
            n_tables += 1
            doc.add_paragraph()
            continue

        if stripped.startswith("### "):
            par = doc.add_paragraph()
            run = par.add_run(stripped[4:])
            run.bold = True
            run.font.size = Pt(12)
            par.paragraph_format.space_before = Pt(10)
            i += 1
            continue

        if stripped.startswith("## "):
            par = doc.add_paragraph()
            run = par.add_run(stripped[3:])
            run.bold = True
            run.font.size = Pt(14)
            par.paragraph_format.space_before = Pt(14)
            i += 1
            continue

        if stripped.startswith("# "):
            par = doc.add_paragraph()
            run = par.add_run(stripped[2:])
            run.bold = True
            run.font.size = Pt(16)
            par.alignment = WD_ALIGN_PARAGRAPH.CENTER
            i += 1
            continue

        if stripped.startswith("- "):
            par = doc.add_paragraph(style="List Bullet")
            par.paragraph_format.line_spacing = 2.0
            add_runs(par, stripped[2:])
            i += 1
            continue

        par = doc.add_paragraph()
        add_runs(par, stripped)
        i += 1

    doc.save(OUT)
    normalise_zip(OUT)
    paragraphs = sum(1 for p in doc.paragraphs if p.text.strip())
    print(f"DOCX written: {OUT.name}")
    print(f"paragraphs with text: {paragraphs}; tables: {n_tables}; "
          f"size: {OUT.stat().st_size} bytes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
