"""Faza 2: skrypt prowadzącego z podziałem po zdjęciach, potem niezależne odtworzenie i parametry dla nowych zdjęć."""
import re
import shutil

import numpy as np
import pandas as pd

import wspolne11 as W


def odtworz(pelny, tr):
    """Niezależna kopia procedury: zwraca średnie, odchylenia, listę usuniętych cech z przyczyną i zostające."""
    X = pelny.drop(columns="F")
    sr, sd = X[tr].mean(), X[tr].std(ddof=0)
    Z = (X[tr] - sr) / sd.replace(0, 1)
    usun = {k: "stała" for k in X if Z[k].var(ddof=0) <= 0 or X.loc[tr, k].nunique() == 1}
    Z = Z.drop(columns=list(usun))
    for k in Z:
        if Z[k].var(ddof=0) <= 0.01:
            usun[k] = "prawie stała"
    Z = Z.drop(columns=[k for k in Z if k in usun])
    dup = Z.columns[Z.T.duplicated()]
    usun.update({k: "duplikat" for k in dup})
    Z = Z.drop(columns=dup)
    r = np.abs(np.corrcoef(Z.to_numpy(), rowvar=False))
    usun.update({k: "korelacja |r| > 0,9" for i, k in enumerate(Z) if i and r[i, :i].max() > 0.9})
    return sr, sd, usun, [k for k in X if k not in usun]


def sprawdz(kat, tr):
    """Porównuje pliki skryptu z odtworzeniem; zwraca parametry."""
    pelny = W.wczytaj(kat / "DATA_FULL.csv")
    sr, sd, usun, zost = odtworz(pelny, tr)
    for plik, maska in (("DATA_TRAIN.csv", tr), ("DATA_TEST.csv", ~tr)):
        d = W.wczytaj(kat / plik)
        assert list(d.columns) == zost + ["F"], (plik, "inne kolumny")
        o = (pelny.loc[maska, zost] - sr[zost]) / sd[zost]
        o, a = o.sort_values(zost).to_numpy(), d[zost].sort_values(zost).to_numpy()
        assert len(a) == maska.sum() and np.allclose(o, a, rtol=2e-5, atol=1e-5), plik
    m = pd.read_csv(kat / "MEANS.csv", header=None)[0].to_numpy()
    v = pd.read_csv(kat / "VARIANCES.csv", header=None)[0].to_numpy()
    assert np.allclose(m, sr) and np.allclose(v, sd ** 2)
    return dict(cechy_wejsciowe=list(sr.index), srednia=dict(zip(sr.index, m)), odchylenie=dict(zip(sd.index, np.sqrt(v))),
                usuniete=usun, cechy_koncowe=zost)


if __name__ == "__main__":
    kat = W.PRACA / "1_przetwarzanie"
    wiersze, czas = W.uruchom("1_przetwarzanie", kat, "import przetwarzanieWstepne as p; p.main()")
    i = W.indeks()
    tr = i.zbior == "train"
    a, b = (set(map(tuple, i[m][["klasa", "zdjecie"]].to_numpy())) for m in (tr, ~tr))
    assert not a & b and len(a) == 30 and len(b) == 10
    par = sprawdz(kat, tr)
    # kolejność wierszy DATA_TRAIN/TEST = kolejność indeksu (potrzebna do foldów po zdjęciach)
    pelny = W.wczytaj(kat / "DATA_FULL.csv")
    for plik, maska in (("DATA_TRAIN.csv", tr), ("DATA_TEST.csv", ~tr)):
        d, k = W.wczytaj(kat / plik), par["cechy_koncowe"]
        o = (pelny.loc[maska, k] - pd.Series(par["srednia"])[k]) / pd.Series(par["odchylenie"])[k]
        assert np.allclose(o.to_numpy(), d[k].to_numpy(), rtol=2e-5, atol=1e-5) and (d.F.to_numpy() == i[maska].F.to_numpy()).all()
        W.WYN.mkdir(exist_ok=True)
        shutil.copyfile(kat / plik, W.WYN / plik)
    przyczyny = pd.Series(list(par["usuniete"].values())).value_counts().to_dict()
    par = dict(opis="standaryzacja: (x − średnia) / odchylenie (tylko zdjęcia treningowe), potem tylko cechy_koncowe",
               wiersze=dict(train=int(tr.sum()), test=int((~tr).sum())), zdjecia=dict(train=len(a), test=len(b)),
               roi_na_klase=dict(train=i[tr].groupby("klasa").size().to_dict(), test=i[~tr].groupby("klasa").size().to_dict()),
               liczba_usunietych={p: przyczyny.get(p, 0) for p in ("stała", "prawie stała", "duplikat", "korelacja |r| > 0,9")},
               liczba_cech=dict(przed=len(par["cechy_wejsciowe"]), po=len(par["cechy_koncowe"])), czas_s=round(czas, 1), **par)
    W.json_zapisz(par, W.WYN / "parametry_przetwarzania.json")
    print({k: par[k] for k in ("wiersze", "zdjecia", "liczba_usunietych", "liczba_cech", "czas_s")}, "\n", par["cechy_koncowe"])
