"""Faza 2: zdjęcia testowe ustalone PRZED eksperymentami – w każdej klasie losowo 1 z 4 dużych zdjęć (default_rng(100))."""
import numpy as np
import pandas as pd

import roi as R
import wspolne as W

rng = np.random.default_rng(100)
w = []
for k in R.KLASY:                               # kolejność klas 01…10
    test = int(rng.integers(1, 5))
    w += [dict(klasa=k, zdjecie=z, zbior="test" if z == test else "train") for z in range(1, 5)]
df = pd.DataFrame(w)
assert (df[df.zbior == "test"].groupby("klasa").size() == 1).all() and df.klasa.nunique() == 10
(W.ROOT / "wynik").mkdir(exist_ok=True)
df.to_csv(W.ROOT / "wynik" / "podzial_zdjec.csv", sep=";", index=False, encoding="utf-8")
print(df[df.zbior == "test"].to_string(index=False))
