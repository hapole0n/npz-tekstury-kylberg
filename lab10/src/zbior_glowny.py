"""Fazy 4–5: kadrowanie i obróbka całego zbioru (c → f z pilota, k = 1) → BMP, wynik/mapa_roi.csv, arkusze, parametry."""
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw, ImageFont

import roi as R
import wspolne as W

w = pd.read_csv(W.QC / "pilot_roi.csv", sep=";").query("wybrany").iloc[0]
C, F, N = int(w.c), int(w.f), 1                  # N × N ROI w obrazie
pod = pd.read_csv(W.ROOT / "wynik" / "podzial_zdjec.csv", sep=";").set_index(["klasa", "zdjecie"]).zbior
wiersze, mapa, rowne = [], [], 0
for k, klasa in enumerate(R.KLASY, 1):
    for nr in range(160):
        p = R.plik_kylberg(k, nr)
        rgb = np.asarray(Image.open(p))
        rowne += int(rgb.ndim == 2 or (rgb == rgb[..., :1]).all())
        a = R.szary(p)
        for r, (x, y) in enumerate(R.siatka(a.shape[0], C, N), 1):
            o, obc = R.zrob_roi(a, x, y, C, F)
            ident = f"{k:02d}_{nr:03d}_{r}"
            wiersze.append(dict(id=ident, klasa=k - 1, obraz=o))
            mapa.append(dict(id=ident, klasa_nr=k, klasa=klasa, plik_zrodlowy=f"{p.parent.name}/{p.name}", zdjecie=nr // 40 + 1,
                             zbior=pod[(klasa, nr // 40 + 1)], roi_nr=r, x=x, y=y, c=C, f=F, obciete_px=obc))
leg = R.zapisz_zbior("K", wiersze, F)
mapa = pd.DataFrame(mapa)
mapa["plik_bmp"] = leg.plik_bmp.to_numpy()
assert (mapa.id == leg.id_roi).all() and mapa.id.is_unique and len(mapa) == 1600 * N * N
mapa.drop(columns="obciete_px").to_csv(W.ROOT / "wynik" / "mapa_roi.csv", sep=";", index=False, encoding="utf-8")
W.zapisz_json(W.ROOT / "wynik" / "parametry_roi.json", dict(
    c=C, f=F, k=N * N, interpolacja="cv2.INTER_AREA", normalizacja="ROI po zmniejszeniu: średnia 127, odchylenie 40, obcięcie 0–255",
    opcje_mazda="domyślne MaZda 4.6 (histogram, gradient, RLM, COM d=1…5, AR, falki Haara; bez normalizacji)", liczba_cech=int(w.cech_mazda)))
st = dict(roi=len(mapa), obrazy_rowne_kanaly=rowne, obciete_proc=100 * mapa.obciete_px.sum() / (len(mapa) * F * F),
          obciete_max_proc_roi=100 * mapa.obciete_px.max() / F / F, srednia_min=leg.jasnosc_srednia.min(),
          srednia_max=leg.jasnosc_srednia.max(), odch_min=leg.jasnosc_wariancja.min() ** .5, odch_max=leg.jasnosc_wariancja.max() ** .5,
          train=int((mapa.zbior == "train").sum()), test=int((mapa.zbior == "test").sum()))
W.zapisz_json(W.QC / "roi_statystyka.json", st)
print(C, F, N, st)
kat = W.QC / "arkusze_roi"
kat.mkdir(exist_ok=True)
cz = ImageFont.truetype(str(W.ROOT / "prezentacja/fonts/IBMPlexMono-Bold.ttf"), 15)
for k in range(10):
    g = [x for x in wiersze if x["klasa"] == k]
    im = Image.new("RGB", (16 * 96 + 8, 10 * 112 + 40), "white")
    d = ImageDraw.Draw(im)
    d.text((8, 8), f"klasa {k + 1:02d} {R.KLASY[k]} – ROI {C} → {F} px; podpis = nr pliku / zdjęcie", fill="black", font=cz)
    for i, x in enumerate(g):
        X, Y = 8 + i % 16 * 96, 36 + i // 16 * 112
        im.paste(Image.fromarray(x["obraz"]), (X, Y))
        nr = int(x["id"][3:6])
        d.text((X, Y + F + 1), f"{nr}/{nr // 40 + 1}", fill="black", font=cz)
    im.save(kat / f"{k + 1:02d}_{R.KLASY[k]}.png")
