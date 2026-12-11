"""Faza 2: grupy źródłowe (z którego zdjęcia / próbki pochodzi obraz) → qc\\grupy_zrodlowe.csv, qc\\kylberg_styki.csv.
Kylberg: styki krawędzi fragmentów. Fragment nr i i nr i+1 (ten sam wiersz) oraz nr i i i+8 (wiersz niżej) mają ciągłą krawędź;
na granicy zdjęć (przed wierszem 5, 10, 15 = nr 40, 80, 120) styk się urywa. KTH-TIPS2: bloki po 108 obrazów = próbki a–d."""
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
QC = ROOT / "qc"
inw = pd.read_csv(QC / "inwentarz.csv", sep=";")
inw["nr"] = inw.plik.str[:-4].astype(int)

styki = []
for k in sorted(inw[inw.zrodlo == "Kylberg"].klasa.unique()):
    g = inw[inw.klasa == k].sort_values("nr")
    assert list(g.nr) == list(range(160)), k
    A = np.array([np.asarray(Image.open(ROOT / s).convert("L"), dtype=np.float32) for s in g.sciezka])
    wewn = float(np.abs(A[:, -1, :] - A[:, -2, :]).mean())  # różnica sąsiednich wierszy pikseli wewnątrz fragmentu
    v = [float(np.mean([np.abs(A[8 * r + c, -1, :] - A[8 * r + 8 + c, 0, :]).mean() for c in range(8)])) for r in range(19)]
    poz = float(np.mean([np.abs(A[i, :, -1] - A[i + 1, :, 0]).mean() for i in range(159) if i % 8 != 7]))
    skoki = sorted(int(r) + 1 for r in np.argsort(v)[-3:])
    styki.append(dict(klasa=k, roznica_wewnatrz=round(wewn, 1), styk_poziomy=round(poz, 1),
                      styk_pionowy_mediana=round(float(np.median(v)), 1),
                      skoki_przed_wierszem=",".join(map(str, skoki)),
                      skok_do_mediany=round(sorted(v)[-3] / float(np.median(v)), 2),
                      zgodne_z_4x40=skoki == [5, 10, 15]))
S = pd.DataFrame(styki)
S.to_csv(QC / "kylberg_styki.csv", sep=";", index=False, encoding="utf-8")
assert S.zgodne_z_4x40.all(), S[~S.zgodne_z_4x40]


def grupa(r):
    if r.zrodlo == "Kylberg":
        return f"zdjęcie {r.nr // 40 + 1}", f"wiersz {r.nr % 40 // 8 + 1}, kolumna {r.nr % 8 + 1}", "pewne (styki krawędzi)"
    if r.zrodlo == "KTH-TIPS":
        n = (inw.klasa == r.klasa).sum()
        if n == 432:
            return f"próbka {'abcd'[r.nr // 108]}", "", "prawdopodobne (bloki 108 = 4 próbki KTH-TIPS2)"
        return "do ustalenia", "", "niepewne (KTH-TIPS + KTH-TIPS2, duplikaty)"
    return f"zdjęcie {r.nr}", "", "osobne zdjęcia (UIUC: 40 zdjęć na klasę)"


inw[["grupa", "polozenie", "pewnosc"]] = inw.apply(lambda r: pd.Series(grupa(r)), axis=1)
inw[["sciezka", "klasa", "zrodlo", "podzbior", "nr", "grupa", "polozenie", "pewnosc"]].to_csv(
    QC / "grupy_zrodlowe.csv", sep=";", index=False, encoding="utf-8")
# podział train/valid autorów a grupy: ile zdjęć Kylberg ma fragmenty w obu podzbiorach
ky = inw[inw.zrodlo == "Kylberg"].groupby(["klasa", "grupa"]).podzbior.nunique()
print(S.to_string())
print("zdjęcia Kylberg z fragmentami w train i valid:", int((ky == 2).sum()), "z", len(ky))
