"""Faza 6: liczby na slajdy (prezentacja\\liczby.tex, wyłącznie z qc\\*.csv, qc\\pobranie.json i wynik\\wybrane_klasy.csv)
oraz rysunki (prezentacja\\rysunki\\). Na slajdach liczby zależne od danych stoją tylko jako makra z liczby.tex."""
import json
import shutil
from pathlib import Path

import pandas as pd
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
QC, RYS = ROOT / "qc", ROOT / "prezentacja" / "rysunki"
inw = pd.read_csv(QC / "inwentarz.csv", sep=";")
kl = pd.read_csv(QC / "klasy.csv", sep=";")
dup = pd.read_csv(QC / "duplikaty.csv", sep=";")
gr = pd.read_csv(QC / "grupy_zrodlowe.csv", sep=";")
wyb = pd.read_csv(ROOT / "wynik" / "wybrane_klasy.csv", sep=";")
pob = json.loads((QC / "pobranie.json").read_text(encoding="utf-8"))


def baza(z):
    g = kl[kl.zrodlo == z]
    return len(g), int(g.liczba_obrazow.sum()), int(g.liczba_obrazow.min()), int(g.liczba_obrazow.max())


kth, ky, ui = baza("KTH-TIPS"), baza("Kylberg"), baza("UIUC")
ky_gr = gr[gr.zrodlo == "Kylberg"].groupby(["klasa", "grupa"]).podzbior.nunique()
wyb_gr = gr[gr.klasa.isin(wyb.klasa)].groupby("klasa").grupa.nunique()
assert wyb_gr.nunique() == 1
L = {
    "Obrazy": len(inw), "ObrazyReadme": pob["readme"]["obrazy"], "Klasy": inw.klasa.nunique(),
    "Bok": int(inw.szerokosc.iloc[0]), "Train": int((inw.podzbior == "train").sum()), "Valid": int((inw.podzbior == "valid").sum()),
    "RozmiarMB": round(pob["rozmiar_bajty"] / 1e6),
    "KTHklasy": kth[0], "KTHobrazy": kth[1], "KTHmin": kth[2], "KTHmax": kth[3],
    "KYklasy": ky[0], "KYobrazy": ky[1], "KYnaKlase": ky[2], "UIklasy": ui[0], "UIobrazy": ui[1], "UInaKlase": ui[2],
    "Duplikaty": int(dup.rodzaj.str.startswith("dokł").sum()), "PrawieDuplikaty": int((~dup.rodzaj.str.startswith("dokł")).sum()),
    "DuplikatyMiedzyKlasami": int((~dup.ta_sama_klasa).sum()),
    "KYzdjecia": len(ky_gr), "KYzdjeciaObaPodzbiory": int((ky_gr == 2).sum()),
    "KYzdjeciaNaKlase": int(gr[gr.zrodlo == "Kylberg"].groupby("klasa").grupa.nunique().iloc[0]),
    "KYfragmentyNaZdjecie": int(ky[2] / gr[gr.zrodlo == "Kylberg"].groupby("klasa").grupa.nunique().iloc[0]),
    "WybraneKlasy": len(wyb), "WybraneObrazy": int(wyb["liczba_obrazów"].sum()),
    "WybraneNaKlase": int(wyb["liczba_obrazów"].min()), "WybraneZdjecia": int(wyb_gr.sum()),
}
assert ky[2] == ky[3] and ui[2] == ui[3] and wyb["liczba_obrazów"].nunique() == 1
tex = ["% GENEROWANE: narzedzia\\slajdy_dane.py – nie edytować ręcznie (źródło: qc\\*.csv, qc\\pobranie.json, wynik\\wybrane_klasy.csv)"]
tex += [f"\\def\\{k}{{{v}}}" for k, v in L.items()]
# wiersze tabeli na slajd 09: nr, nazwa, obrazy, zdjęcia źródłowe
tex.append("\\def\\TabelaKlas{" + ", ".join(
    f"{r.nr:02d}/{r.nazwa_pl}/{r.liczba_obrazów}/{wyb_gr[r.klasa]}" for r in wyb.itertuples()) + "}")
(ROOT / "prezentacja" / "liczby.tex").write_text("\n".join(tex) + "\n", encoding="utf-8")

# ---- rysunki ----
shutil.copy2(ROOT / "materialy" / "zbior_5" / "sample.png", RYS / "sample.png")
shutil.copy2(ROOT.parent.parent / "NPZ_prezentacja" / "prezentacja" / "zdjecia" / "logo_weii.png", RYS / "logo_weii.png")


def mini(klasa, nr, plik, bok=400):
    s = inw[(inw.klasa == klasa) & (inw.plik == f"{nr}.jpg")].sciezka.iloc[0]
    Image.open(ROOT / s).convert("RGB").resize((bok, bok), Image.LANCZOS).save(RYS / plik)


for plik, (k, nr) in {"baza_kth_1.png": ("KTH_wool", 0), "baza_kth_2.png": ("KTH_cork", 108),
                      "baza_ky_1.png": ("Kyberge_canvas1", 0), "baza_ky_2.png": ("Kyberge_rice1", 20),
                      "baza_ui_1.png": ("UIUC01_bark1", 0), "baza_ui_2.png": ("UIUC14_brick1", 0)}.items():
    mini(k, nr, plik)
for i, k in enumerate(["Kyberge_lentils1", "Kyberge_rice2", "Kyberge_oatmeal1", "Kyberge_sesameseeds1",
                       "Kyberge_sand1", "Kyberge_grass1"], 1):
    mini(k, 20, f"tytul_{i}.png", 300)

# jedno zdjęcie Kylberga złożone z 40 fragmentów (ryż biały, zdjęcie 1: nr 0–39, 8 kolumn × 5 wierszy)
C = 220
zd = Image.new("RGB", (8 * C, 5 * C), "white")
for nr in range(40):
    s = inw[(inw.klasa == "Kyberge_rice1") & (inw.plik == f"{nr}.jpg")].sciezka.iloc[0]
    zd.paste(Image.open(ROOT / s).convert("RGB").resize((C, C), Image.LANCZOS), ((nr % 8) * C, (nr // 8) * C))
d = ImageDraw.Draw(zd)
F = ImageFont.truetype(str(ROOT / "prezentacja" / "fonts" / "IBMPlexMono-Bold.ttf"), 30)
for nr in range(40):
    x, y = (nr % 8) * C, (nr // 8) * C
    d.rectangle([x, y, x + C - 1, y + C - 1], outline="white", width=2)
    train = nr % 2 == 1  # podział autorów: nieparzyste → train, parzyste → valid
    d.rectangle([x + 8, y + 8, x + 118, y + 50], fill="#1C2F7A" if train else "#E8A317")
    d.text((x + 63, y + 29), f"{'T' if train else 'V'} {nr}", fill="white" if train else "#2A2A2A", font=F, anchor="mm")
zd.save(RYS / "zdjecie_ryz.png")
print("\n".join(tex))
