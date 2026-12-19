"""Faza 1: usunięcie kolumn pomocniczych `_…` i kolumn z brakami. Wartości przepisane jako tekst."""
import pandas as pd

import wspolne11 as W

d = pd.read_csv(W.L10 / "data_full.csv", sep=";", dtype=str, keep_default_na=False)
liczby = d.apply(pd.to_numeric, errors="coerce")
pom = [k for k in d.columns if k.startswith("_")]
braki = [k for k in d.columns if k not in pom and liczby[k].isna().any()]
c = d.drop(columns=pom + braki)
assert c.columns[-1] == "F" and len(c) == len(W.indeks()) and all(k.startswith("_Area") for k in pom)
for kat in ("1_przetwarzanie", "zapasowy"):
    W.zapisz(c, W.PRACA / kat / "DATA_FULL.csv")
W.zapisz(W.indeks(), W.PRACA / "1_przetwarzanie" / "PODZIAL.csv")
W.json_zapisz(dict(wierszy=len(c), cech_przed=d.shape[1] - 1, usuniete_pomocnicze=pom, usuniete_z_brakami=braki,
                   cech_po=c.shape[1] - 1), W.QC / "czyszczenie.json")
print(d.shape, "→", c.shape, "| pomocnicze", len(pom), "| z brakami", len(braki))
