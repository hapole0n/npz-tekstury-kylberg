"""Faza 8: zbiór zewnętrzny (KSRD) tą samą ścieżką co zbiór główny – TYLKO do kontroli końcowej projektu.

  python zbior_zewn.py bmp   – kadry 576 px (siatka 5 × 2) → 331 → 75 px → BMP, wynik/mapa_zewn.csv, arkusze
  python zbior_zewn.py csv   – raporty .par → wynik/data_zewn.csv (kolumny i etykiety F jak w data_full.csv)
"""
import sys

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

import roi as R
import wspolne as W

KAT = W.ROOT / "dane_zewnetrzne" / "ksrd"
DOPASOWANIE = {"lentils01": "lentils1", "flaxseed01": "linseeds1", "oatmeal01": "oatmeal1", "pearlsugar01": "pearlsugar1",
               "rice01": "rice1", "seeds02": "sesameseeds1"}
KADR, SIATKA = 576, (5, 2)
PAR = W.czytaj_json(W.ROOT / "wynik" / "parametry_roi.json")


def pozycje(bok: int, n: int) -> list[int]:
    o = (bok - n * KADR) / (n + 1)
    return [int(round(o + i * (KADR + o))) for i in range(n)]


def bmp():
    wiersze, mapa = [], []
    for zrodlo, klasa in DOPASOWANIE.items():
        k = R.KLASY.index(klasa) + 1
        for kat in range(0, 360, 40):
            p = KAT / f"{zrodlo}-r{kat:03d}.png"
            a = R.szary(p)
            assert a.shape == (3456, 5184), (p, a.shape)
            xy = [(x, y) for y in pozycje(a.shape[0], SIATKA[1]) for x in pozycje(a.shape[1], SIATKA[0])]
            for r, (x, y) in enumerate(xy, 1):
                maly = cv2.resize(a[y:y + KADR, x:x + KADR], (331, 331), interpolation=cv2.INTER_AREA)
                (x0, y0), = R.siatka(331, PAR["c"], 1)
                o, obc = R.zrob_roi(maly, x0, y0, PAR["c"], PAR["f"])
                ident = f"z{k:02d}_{kat:03d}_{r:02d}"
                wiersze.append(dict(id=ident, klasa=k - 1, obraz=o))
                mapa.append(dict(id=ident, klasa_nr=k, klasa=klasa, klasa_zrodlowa=zrodlo, plik_zrodlowy=p.name, orientacja=kat,
                                 roi_nr=r, x=x, y=y, kadr=KADR, c=PAR["c"], f=PAR["f"],
                                 zrodlo="Kylberg Sintorn Rotation Dataset", licencja="nie podano; wymagane cytowanie"))
    leg = R.zapisz_zbior("Z", wiersze, PAR["f"])
    mapa = pd.DataFrame(mapa)
    mapa["plik_bmp"] = leg.plik_bmp.to_numpy()
    assert (mapa.id == leg.id_roi).all()
    mapa.to_csv(W.ROOT / "wynik" / "mapa_zewn.csv", sep=";", index=False, encoding="utf-8")
    cz = ImageFont.truetype(str(W.ROOT / "prezentacja/fonts/IBMPlexMono-Bold.ttf"), 15)
    for zrodlo, g in mapa.groupby("klasa_zrodlowa"):
        im = Image.new("RGB", (15 * 96 + 8, 7 * 112 + 40), "white")
        d = ImageDraw.Draw(im)
        d.text((8, 8), f"KSRD {zrodlo} → {g.klasa.iloc[0]}; ostatni wiersz: zbiór główny (Kylberg)", fill="black", font=cz)
        for i, r in enumerate(g.itertuples()):
            X, Y = 8 + i % 15 * 96, 36 + i // 15 * 112
            im.paste(Image.open(W.katalog_zbioru("Z") / r.plik_bmp), (X, Y))
            d.text((X, Y + 76), f"{r.orientacja}/{r.roi_nr}", fill="black", font=cz)
        for i in range(15):                                    # zdjęcia treningowe zbioru głównego do porównania
            im.paste(Image.open(W.katalog_zbioru("K") / f"klasa{g.klasa_nr.iloc[0] - 1}" / f"{45 + i}.bmp"), (8 + i * 96, 36 + 6 * 112))
        im.save(W.QC / "arkusze_roi" / f"zewn_{zrodlo}.png")
    print(len(mapa), "ROI;", mapa.groupby("klasa").size().to_dict())


def csv():
    leg = W.czytaj_csv(W.plik_legendy("Z"))
    mapa = pd.read_csv(W.ROOT / "wynik" / "mapa_zewn.csv", sep=";")
    assert (leg.id_roi == mapa.id).all()
    X = pd.DataFrame([W.czytaj_par(W.katalog_zbioru("Z") / p)["cechy"] for p in leg.plik_par])
    glowny = pd.read_csv(W.ROOT / "wynik" / "data_full.csv", sep=";", nrows=1).columns
    X["F"] = leg.klasa.to_numpy()
    assert list(X.columns) == list(glowny), "inne kolumny niż data_full.csv"
    assert np.isfinite(X.to_numpy(float)).all() and (X["_Area"] == leg.szer_px ** 2).all()
    X.to_csv(W.ROOT / "wynik" / "data_zewn.csv", sep=";", index=False, float_format="%g", encoding="utf-8")
    print("data_zewn.csv:", X.shape)


if __name__ == "__main__":
    dict(bmp=bmp, csv=csv)[sys.argv[1]]()
