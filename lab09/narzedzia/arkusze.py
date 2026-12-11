"""Faza 2: arkusze miniatur do kontroli wizualnej (qc\\arkusze\\) + ślad kolejności indeksów (grupy źródłowe)."""
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
QC = ROOT / "qc"
OUT = QC / "arkusze"
OUT.mkdir(exist_ok=True)
FONT = ImageFont.truetype("C:/Windows/Fonts/arial.ttf", 16)
inw = pd.read_csv(QC / "inwentarz.csv", sep=";")
inw["nr"] = inw.plik.str.replace(".jpg", "", regex=False).astype(int)
inw = inw.sort_values(["klasa", "nr"])


def miniatura(sciezka, bok):
    return Image.open(ROOT / sciezka).convert("RGB").resize((bok, bok))


def siatka(pozycje, kol, bok, plik, podpis_h=22, tytul=""):
    """pozycje: lista (ścieżka, podpis)."""
    wiersze = -(-len(pozycje) // kol)
    top = 30 if tytul else 0
    ark = Image.new("RGB", (kol * (bok + 6) + 6, top + wiersze * (bok + podpis_h + 6) + 6), "white")
    d = ImageDraw.Draw(ark)
    if tytul:
        d.text((6, 6), tytul, fill="black", font=FONT)
    for i, (s, txt) in enumerate(pozycje):
        x, y = 6 + (i % kol) * (bok + 6), top + 6 + (i // kol) * (bok + podpis_h + 6)
        ark.paste(miniatura(s, bok), (x, y))
        d.text((x, y + bok + 2), txt, fill="black", font=FONT)
    ark.save(OUT / plik)


# 1) po jednym obrazie na klasę (nr 0) dla każdej bazy
for zr in ["KTH-TIPS", "Kylberg", "UIUC"]:
    g = inw[(inw.zrodlo == zr) & (inw.nr == 0)]
    siatka([(r.sciezka, r.klasa.split("_", 1)[1]) for r in g.itertuples()], 7, 200, f"baza_{zr}.png",
           tytul=f"{zr}: po 1 obrazie (nr 0) na klasę")

# 2) 8 x 8 dla kandydatów: wszystkie klasy Kylberg + klasy KTH z >= 400 obrazami; obrazy rozłożone równo po indeksach
kand = list(inw[inw.zrodlo == "Kylberg"].klasa.unique()) + \
       [k for k, n in inw[inw.zrodlo == "KTH-TIPS"].klasa.value_counts().items() if n >= 400]
for k in kand:
    g = inw[inw.klasa == k]
    idx = np.linspace(0, len(g) - 1, 64).round().astype(int)
    siatka([(g.iloc[i].sciezka, str(g.iloc[i].nr)) for i in idx], 8, 120, f"kand_{k}.png",
           tytul=f"{k}: 64 z {len(g)} obrazów, równo po numerach (podpis = nr pliku)")

# 3) ślad kolejności: średnia jasność / kolor wzdłuż numerów (czy kolejne numery tworzą bloki = jedno zdjęcie/próbka)
rows = []
for k, g in inw.groupby("klasa"):
    v = []
    for s in g.sciezka:
        a = np.asarray(Image.open(ROOT / s).convert("RGB").resize((32, 32)), dtype=np.float32) / 255
        v.append(a.reshape(-1))
    v = np.array(v)
    v = (v - v.mean(1, keepdims=True)) / (v.std(1, keepdims=True) + 1e-6)
    d_sas = np.linalg.norm(v[1:] - v[:-1], axis=1).mean()  # sąsiednie numery
    rng = np.random.default_rng(0)
    p = rng.permutation(len(v))
    d_los = np.linalg.norm(v[p][1:] - v[p][:-1], axis=1).mean()
    rows.append(dict(klasa=k, n=len(g), odl_sasiednie=round(float(d_sas), 2), odl_losowe=round(float(d_los), 2),
                     iloraz=round(float(d_sas / d_los), 3)))
pd.DataFrame(rows).to_csv(QC / "kolejnosc_indeksow.csv", sep=";", index=False, encoding="utf-8")
print(pd.DataFrame(rows).to_string())
