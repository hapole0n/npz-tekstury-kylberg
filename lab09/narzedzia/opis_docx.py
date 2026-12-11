"""Faza 5: opis_zbioru.md → wynik\\Opis_zbioru_grupa5.docx (python-docx) → .pdf (Word przez docx2pdf)."""
import re
import sys
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Cm, Pt

ROOT = Path(__file__).resolve().parent.parent
SRC, DOCX = ROOT / "opis_zbioru.md", ROOT / "wynik" / "Opis_zbioru_grupa5.docx"

doc = Document()
for s in doc.sections:
    s.top_margin = s.bottom_margin = Cm(1.5)
    s.left_margin = s.right_margin = Cm(2.5)
st = doc.styles["Normal"]
st.font.name, st.font.size = "Calibri", Pt(11)
st.paragraph_format.space_after = Pt(4)


def tekst(p, t):
    """Dodaje tekst z pogrubieniami **…**."""
    for i, kaw in enumerate(re.split(r"\*\*", t)):
        if kaw:
            p.add_run(kaw).bold = i % 2 == 1


linie = [l.rstrip() for l in SRC.read_text(encoding="utf-8").splitlines()]
for i, l in enumerate(linie):
    if not l or l.startswith("<!--"):
        continue
    if l.startswith("# "):
        doc.add_heading(l[2:], level=1).paragraph_format.space_before = Pt(0)
    elif l.startswith("## "):
        doc.add_heading(l[3:], level=2).paragraph_format.space_before = Pt(6)
    elif i == 2:  # wiersz z grupą pod tytułem
        doc.add_paragraph().add_run(l).italic = True
    elif l.startswith("- "):
        p = doc.add_paragraph(style="List Bullet")
        tekst(p, l[2:])
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    elif re.match(r"\d+\. ", l):
        n, t = l.split(". ", 1)
        p = doc.add_paragraph()
        p.paragraph_format.left_indent, p.paragraph_format.first_line_indent = Cm(0.8), Cm(-0.8)
        p.paragraph_format.space_after = Pt(2)
        for r in [p.add_run(f"[{n}]\t")] + [p.add_run(t)]:
            r.font.size = Pt(10)
    else:
        p = doc.add_paragraph()
        tekst(p, l)
        p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
doc.core_properties.author = doc.core_properties.last_modified_by = "Oleh Kropyva, Illia Lipsha"
doc.core_properties.comments = ""
doc.core_properties.title = "Opis zbioru danych: Textures Classification Dataset"
doc.save(DOCX)

if "--pdf" in sys.argv:
    from docx2pdf import convert
    convert(str(DOCX), str(DOCX.with_suffix(".pdf")))
    import pymupdf
    print("PDF stron:", len(pymupdf.open(DOCX.with_suffix(".pdf"))))
print("ok", DOCX)
