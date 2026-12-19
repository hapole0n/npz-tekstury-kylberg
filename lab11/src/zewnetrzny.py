"""Faza 6: zbiór zewnętrzny – tylko przekształcenie parametrami ze zdjęć treningowych; nic nie jest dobierane."""
import json

import numpy as np
import pandas as pd

import wspolne11 as W

par = json.loads((W.WYN / "parametry_przetwarzania.json").read_text(encoding="utf-8"))
sr, sd, zost = pd.Series(par["srednia"]), pd.Series(par["odchylenie"]), par["cechy_koncowe"]


def przeksztalc(p):
    d = W.wczytaj(p)
    assert not set(par["cechy_wejsciowe"]) - set(d) and np.isfinite(d[par["cechy_wejsciowe"]].to_numpy(float)).all()
    Z = (d[zost] - sr[zost]) / sd[zost]
    Z["F"] = d.F
    return Z


g = przeksztalc(W.L10 / "data_full.csv")                       # kontrola: zbiór główny tą samą drogą = DATA_TRAIN/TEST
i = W.indeks()
for z, m in (("TRAIN", "train"), ("TEST", "test")):
    assert np.allclose(g[(i.zbior == m)].to_numpy(), W.wczytaj(W.WYN / f"DATA_{z}.csv")[zost + ["F"]].to_numpy(), rtol=2e-5, atol=1e-5)
Z = przeksztalc(W.L10 / "data_zewn.csv")
for m in W.METODY + ["KONSENSUS"]:
    kol = list(W.wczytaj(W.SEL / f"DATA_{m}_TRAIN.csv").columns)
    W.zapisz(Z[kol], W.SEL / f"DATA_{m}_ZEWN.csv", float_format="%g")
W.json_zapisz(dict(roi=len(Z), klasy=int(Z.F.nunique()), cech=len(zost), metod=len(W.METODY) + 1), W.QC / "zewnetrzny.json")
print("ZEWN:", Z.shape, "pliki:", len(list(W.SEL.glob("*_ZEWN.csv"))))
