"""Faza 5: wynik\\wybrane_klasy.csv, qc\\mozaika_10_klas.png (+ kopia na slajd), kopia obrazów do zbior_roboczy\\NN_klasa\\."""
import hashlib
import shutil
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
QC, WYNIK, ZR = ROOT / "qc", ROOT / "wynik", ROOT / "zbior_roboczy"
# kolejność i polskie nazwy (opisy klas: dokumentacja Kylberga, tab. 3 – qc\raporty\zrodla.md)
KLASY = [("Kyberge_lentils1", "Soczewica czerwona"), ("Kyberge_linseeds1", "Siemię lniane"),
         ("Kyberge_oatmeal1", "Płatki owsiane"), ("Kyberge_pearlsugar1", "Cukier perłowy"), ("Kyberge_rice1", "Ryż biały"),
         ("Kyberge_rice2", "Ryż arborio"), ("Kyberge_sesameseeds1", "Sezam"), ("Kyberge_sand1", "Piasek"),
         ("Kyberge_grass1", "Trawa"), ("Kyberge_stone1", "Granit")]

inw = pd.read_csv(QC / "inwentarz.csv", sep=";")
kl = pd.read_csv(QC / "klasy.csv", sep=";").set_index("klasa")
inw["nr"] = inw.plik.str[:-4].astype(int)

# 1) tabela wybranych klas
w = pd.DataFrame([dict(nr=i + 1, klasa=k, nazwa_pl=n, źródło="Kylberg Texture Dataset",
                       liczba_obrazów=int((inw.klasa == k).sum()), uwagi=kl.uwagi[k] + "; 4 zdjęcia × 40 fragmentów")
                  for i, (k, n) in enumerate(KLASY)])
WYNIK.mkdir(exist_ok=True)
w.to_csv(WYNIK / "wybrane_klasy.csv", sep=";", index=False, encoding="utf-8")

# 2) mozaika: po 4 fragmenty na klasę – po jednym z każdego z 4 zdjęć źródłowych (nr 20, 60, 100, 140)
T, G, PAD, LAB = 180, 4, 24, 56
FB = ImageFont.truetype(str(ROOT / "prezentacja" / "fonts" / "IBMPlexMono-Bold.ttf"), 28)
blok = 2 * T + G
moz = Image.new("RGB", (5 * blok + 6 * PAD, 2 * (blok + LAB) + 3 * PAD), "white")
d = ImageDraw.Draw(moz)
for i, (k, n) in enumerate(KLASY):
    x0, y0 = PAD + (i % 5) * (blok + PAD), PAD + (i // 5) * (blok + LAB + PAD)
    for j, nr in enumerate([20, 60, 100, 140]):
        s = inw[(inw.klasa == k) & (inw.nr == nr)].sciezka.iloc[0]
        moz.paste(Image.open(ROOT / s).convert("RGB").resize((T, T)), (x0 + (j % 2) * (T + G), y0 + (j // 2) * (T + G)))
    d.text((x0 + blok / 2, y0 + blok + 10), f"{i + 1:02d} {n}", fill="black", font=FB, anchor="mt")
moz.save(QC / "mozaika_10_klas.png")
shutil.copy2(QC / "mozaika_10_klas.png", ROOT / "prezentacja" / "rysunki" / "mozaika.png")

# 3) zbiór roboczy: kopia bez zmian, oryginalne nazwy plików (train i valid mają w klasie różne numery – brak kolizji)
razem = 0
for r in w.itertuples():
    cel = ZR / f"{r.nr:02d}_{r.klasa}"
    cel.mkdir(parents=True, exist_ok=True)
    for s in inw[inw.klasa == r.klasa].itertuples():
        dst = cel / s.plik
        assert not dst.exists() or hashlib.sha256(dst.read_bytes()).hexdigest() == s.sha256, dst
        shutil.copy2(ROOT / s.sciezka, dst)
        assert hashlib.sha256(dst.read_bytes()).hexdigest() == s.sha256, dst
    n = len(list(cel.glob("*.jpg")))
    assert n == r.liczba_obrazów, (cel, n)
    razem += n
print(w[["nr", "klasa", "nazwa_pl", "liczba_obrazów"]].to_string(index=False))
print("zbior_roboczy:", razem, "plików, sha256 zgodne z dane_surowe")
