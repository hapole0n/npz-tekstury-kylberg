"""Faza 6: budowa prezentacji. Tectonic → wynik\\<nazwa>.pdf, podglądy qc\\podglad\\slajd_NN.png;
z --pptx: PPTX (każdy slajd = obraz strony 1920 × 1080, notatki z tekst_wystapienia.md: „OLEH (40 s)”, „PL: …”, „RU: …”)."""
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pymupdf

ROOT = Path(__file__).resolve().parent.parent
PREZ, WYNIK, PODGLAD = ROOT / "prezentacja", ROOT / "wynik", ROOT / "qc" / "podglad"
NAZWA = "NPZ_IZIwE_IP_2.3_Kropyva_Lipsha_Poniedzialek_10.00_Lab09"
TECTONIC = shutil.which("tectonic") or str(Path.home() / ".local" / "bin" / "tectonic.exe")

bud = ROOT / "qc" / "budowa"
bud.mkdir(parents=True, exist_ok=True)
r = subprocess.run([TECTONIC, "prezentacja.tex", "--outdir", str(bud), "--keep-logs"], cwd=PREZ,
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
log = (bud / "prezentacja.log").read_text(encoding="utf-8", errors="replace") if (bud / "prezentacja.log").exists() else ""
braki = sorted(set(re.findall(r"Missing character: There is no (.+?) in font", log)))
over = len(re.findall(r"Overfull \\hbox", log))
if r.returncode:
    print(r.stdout[-3000:], r.stderr[-3000:])
    sys.exit("BŁĄD budowy")
pdf = WYNIK / f"{NAZWA}.pdf"
shutil.copy2(bud / "prezentacja.pdf", pdf)
doc = pymupdf.open(pdf)
PODGLAD.mkdir(exist_ok=True)
for i, s in enumerate(doc, 1):
    s.get_pixmap(matrix=pymupdf.Matrix(960 / s.rect.width, 960 / s.rect.width)).save(PODGLAD / f"slajd_{i:02d}.png")
print(f"PDF: {len(doc)} stron; brakujące znaki: {braki or 'brak'}; Overfull hbox: {over}")

if "--pptx" in sys.argv:
    from pptx import Presentation
    from pptx.util import Emu

    tekst = (ROOT / "tekst_wystapienia.md").read_text(encoding="utf-8")
    # sekcje „## Slajd NN – tytuł”, w nich: „**OLEH (40 s)**”, „PL: …”, „RU: …”
    sekcje = re.split(r"^## Slajd (\d+)[^\n]*\n", tekst, flags=re.M)[1:]
    notatki = {int(n): t.strip() for n, t in zip(sekcje[::2], sekcje[1::2])}
    prs = Presentation()
    prs.slide_width, prs.slide_height = Emu(12192000), Emu(6858000)  # 16:9
    for i, s in enumerate(doc, 1):
        png = bud / f"pptx_{i:02d}.png"
        s.get_pixmap(matrix=pymupdf.Matrix(1920 / s.rect.width, 1920 / s.rect.width)).save(png)
        sl = prs.slides.add_slide(prs.slide_layouts[6])
        sl.shapes.add_picture(str(png), 0, 0, prs.slide_width, prs.slide_height)
        n = notatki.get(i, "")
        kto = re.search(r"\*\*((?:OLEH|ILLIA) \(\d+ s\))\*\*", n)
        pl = re.search(r"^PL: (.+)$", n, flags=re.M)
        ru = re.search(r"^RU: (.+)$", n, flags=re.M)
        assert kto and pl and ru, f"slajd {i}: brak notatek w tekst_wystapienia.md"
        sl.notes_slide.notes_text_frame.text = f"{kto.group(1)}\nPL: {pl.group(1)}\nRU: {ru.group(1)}"
    cp = prs.core_properties
    cp.author = cp.last_modified_by = "Oleh Kropyva, Illia Lipsha"
    cp.title = "Rozpoznawanie produktów spożywczych i materiałów naturalnych na podstawie tekstury"
    cp.subject, cp.comments = "Naukowy projekt zespołowy, projekt 2, Lab09", ""
    out = WYNIK / f"{NAZWA}.pptx"
    prs.save(out)
    # kontrola: ponowne otwarcie
    p2 = Presentation(out)
    assert len(p2.slides) == len(doc), "liczba slajdów ≠ liczba stron"
    for i, sl in enumerate(p2.slides, 1):
        t = sl.notes_slide.notes_text_frame.text
        assert re.match(r"(OLEH|ILLIA) \(\d+ s\)\nPL: .+\nRU: .+", t, flags=re.S), f"slajd {i}: notatki niekompletne"
    shutil.copy2(ROOT / "tekst_wystapienia.md", WYNIK / "tekst_wystapienia.md")
    print(f"PPTX: {len(p2.slides)} slajdów, notatki PL + RU na każdym → {out.name}")
