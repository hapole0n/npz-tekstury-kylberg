"""Faza 2: qc\\inwentarz.csv, qc\\klasy.csv, qc\\duplikaty.csv (dane_surowe tylko czytamy)."""
import hashlib
from pathlib import Path

import imagehash
import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DANE, QC = ROOT / "dane_surowe", ROOT / "qc"


def zrodlo(klasa):
    return "KTH-TIPS" if klasa.startswith("KTH_") else "Kylberg" if klasa.startswith("Kyberge_") else "UIUC"


rows = []
for f in sorted(DANE.glob("*/*/*")):
    if not f.is_file():
        continue
    b = f.read_bytes()
    with Image.open(f) as im:
        im.load()
        a = np.asarray(im.convert("RGB"), dtype=np.int16)
        # „szary w RGB”: kanały prawie równe (JPEG daje drobne różnice)
        roznica = int(np.abs(a[..., 0] - a[..., 1]).max() + np.abs(a[..., 1] - a[..., 2]).max())
        rows.append(dict(sciezka=str(f.relative_to(ROOT)), klasa=f.parent.name, podzbior=f.parent.parent.name,
                         plik=f.name, szerokosc=im.width, wysokosc=im.height, tryb=im.mode, bajty=len(b),
                         sha256=hashlib.sha256(b).hexdigest(), phash=str(imagehash.phash(im)),
                         max_roznica_kanalow=roznica, jasnosc_srednia=round(float(a.mean()), 1),
                         odch_std=round(float(a.mean(axis=2).std()), 1)))
inw = pd.DataFrame(rows)
inw["zrodlo"] = inw.klasa.map(zrodlo)
inw.to_csv(QC / "inwentarz.csv", sep=";", index=False, encoding="utf-8")

# duplikaty: dokładne (sha256) i prawie identyczne (pHash, odległość Hamminga <= 4)
h = np.array([int(x, 16) for x in inw.phash], dtype=np.uint64)
dup = []
for sha, g in inw.groupby("sha256"):
    if len(g) > 1:
        for i in range(1, len(g)):
            dup.append((g.index[0], g.index[i], "dokładny (sha256)", 0))
bity = np.unpackbits(h.view(np.uint8).reshape(-1, 8), axis=1)  # n x 64
for i in range(len(h) - 1):
    d = (bity[i + 1:] != bity[i]).sum(axis=1)
    for j in np.nonzero(d <= 4)[0]:
        j = i + 1 + j
        if inw.sha256[i] != inw.sha256[j]:
            dup.append((i, j, "prawie identyczny (pHash ≤ 4)", int(d[j - i - 1])))
D = pd.DataFrame([dict(plik_a=inw.sciezka[a], plik_b=inw.sciezka[b], klasa_a=inw.klasa[a], klasa_b=inw.klasa[b],
                       rodzaj=r, odleglosc_phash=d, ta_sama_klasa=inw.klasa[a] == inw.klasa[b],
                       ten_sam_podzbior=inw.podzbior[a] == inw.podzbior[b]) for a, b, r, d in dup],
                 columns=["plik_a", "plik_b", "klasa_a", "klasa_b", "rodzaj", "odleglosc_phash", "ta_sama_klasa",
                          "ten_sam_podzbior"])
D.to_csv(QC / "duplikaty.csv", sep=";", index=False, encoding="utf-8")

k = inw.groupby("klasa").agg(zrodlo=("zrodlo", "first"), liczba_obrazow=("plik", "size"),
                             train=("podzbior", lambda s: (s == "train").sum()),
                             valid=("podzbior", lambda s: (s == "valid").sum()),
                             rozmiary=("szerokosc", lambda s: ",".join(sorted({f"{w}x{inw.wysokosc[i]}" for i, w in s.items()}))),
                             tryby=("tryb", lambda s: ",".join(sorted(set(s)))),
                             max_roznica_kanalow=("max_roznica_kanalow", "max"),
                             jasnosc_srednia=("jasnosc_srednia", "mean"), odch_std=("odch_std", "mean")).reset_index()
k["kolor"] = np.where(k.max_roznica_kanalow <= 12, "odcienie szarości", "kolor")
nd = pd.concat([D.klasa_a, D.klasa_b]).value_counts()
k["duplikaty_dokladne"] = k.klasa.map(pd.concat([D[D.rodzaj.str.startswith("dokł")].klasa_a,
                                                 D[D.rodzaj.str.startswith("dokł")].klasa_b]).value_counts()).fillna(0).astype(int)
k["pary_phash_le4"] = k.klasa.map(pd.concat([D[~D.rodzaj.str.startswith("dokł")].klasa_a,
                                             D[~D.rodzaj.str.startswith("dokł")].klasa_b]).value_counts()).fillna(0).astype(int)
k["jasnosc_srednia"] = k.jasnosc_srednia.round(1)
k["odch_std"] = k.odch_std.round(1)
k["uwagi"] = ""
k.to_csv(QC / "klasy.csv", sep=";", index=False, encoding="utf-8")

print(inw.groupby("zrodlo").agg(klasy=("klasa", "nunique"), obrazy=("plik", "size")))
print("razem", len(inw), "klas", inw.klasa.nunique())
print("rozmiary", inw.groupby(["szerokosc", "wysokosc"]).size().to_dict(), "tryby", inw.tryb.value_counts().to_dict())
print("duplikaty", D.rodzaj.value_counts().to_dict(), "między klasami", int((~D.ta_sama_klasa).sum()))
print(k.to_string())
