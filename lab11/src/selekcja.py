"""Faza 4: 6 metod prowadzącego (podział i walidacja po zdjęciach) oraz komplet zapasowy; niezależna kontrola rankingów."""
import re
import shutil

import numpy as np

import przetwarzanie
import rankingi as R
import wspolne11 as W

W1 = ["FISHER", "ANOVA", "RELIEF"]
W2 = ["SFS", "SBS", "RFE"]


def czasy_filtrow(wiersze):
    t = {m: next(c for c, w in wiersze if f"DATA_{m}_TRAIN" in w) for m in W1}
    t0 = next((c for c, w in wiersze if w.strip() == "START"), 0)
    return {"FISHER": t["FISHER"] - t0, "ANOVA": t["ANOVA"] - t["FISHER"], "RELIEF": t["RELIEF"] - t["ANOVA"]}


def czasy_wrapperow(wiersze, metody):
    return {m: next(c for c, w in wiersze if f"RANKING_CECH_{m}.csv" in w) - next(c for c, w in wiersze if f"METODA {m}" in w) for m in metody}


def etap(nazwa, kat, kod):
    """Uruchamia etap raz; po przerwaniu gotowe etapy są czytane z dziennika (ostatni wiersz: KONIEC)."""
    log = W.QC / "logi" / f"{nazwa}.txt"
    if not (log.exists() and log.read_text(encoding="utf-8").rstrip().endswith("KONIEC")):
        W.uruchom(nazwa, kat, kod + "; print('KONIEC')")
    return [(float(c), w) for c, w in re.findall(r"^\[ *([\d.]+) s\] (.*)$", log.read_text(encoding="utf-8"), flags=re.M)]


def skopiuj(kat, cel, metody):
    cel.mkdir(parents=True, exist_ok=True)
    for m in metody:
        for z in ("TRAIN", "TEST"):
            shutil.copyfile(kat / f"DATA_{m}_{z}.csv", cel / f"DATA_{m}_{z}.csv")
            a, b = W.wczytaj(kat / f"DATA_{m}_{z}.csv"), W.wczytaj(kat / f"DATA_{z}.csv")
            assert sorted(a) == sorted(b) and a[b.columns].equals(b), (m, z)      # tylko inna kolejność kolumn


if __name__ == "__main__":
    kat = W.PRACA / "2_selekcja"
    for z in ("DATA_TRAIN.csv", "DATA_TEST.csv"):
        shutil.copyfile(W.WYN / z, kat / z)
    X, y, g = W.trening()
    W.zapisz(W.indeks().query("zbior == 'train'")[["fold"]], kat / "FOLDY.csv")
    f = etap("2_filtry", kat, "import selekcja_Filter as s; print('START'); s.main()")
    # komplet zapasowy: oryginalne skrypty, losowo 70/30; bez SFS i SBS
    zk, cel = W.PRACA / "zapasowy", W.WYN / "zapasowy_podzial_prowadzacego"
    etap("z_przetwarzanie", zk, "import przetwarzanieWstepne as p; p.main()")
    from sklearn.model_selection import train_test_split
    i = W.indeks()
    a, b = train_test_split(np.arange(len(i)), test_size=0.3, random_state=100)
    tr = np.zeros(len(i), bool)
    tr[a] = True
    par = przetwarzanie.sprawdz(zk, a, b)
    zf = etap("z_filtry", zk, "import selekcja_Filter as s; print('START'); s.main()")
    zw = etap("z_rfe", zk, "import selekcja_Wrapper as s; s.wczytajDane(); s.rfe()")
    etap("z_sortowanie", zk, "import sortowanie_Wrapper as s; s.wczytajDane('RANKING_CECH_RFE.csv'); s.sortujCechy('RFE')")
    skopiuj(zk, cel / W.SEL.name, W1 + ["RFE"])
    zdj = i[["klasa", "zdjecie"]].apply(tuple, axis=1)
    W.json_zapisz(dict(opis="podział losowy 70/30, random_state = 100 – procedura prowadzącego; komplet zapasowy, bez wpływu na wyniki",
                       wiersze=dict(train=int(tr.sum()), test=int((~tr).sum())),
                       zdjecia_wspolne_train_test=len(set(zdj[tr]) & set(zdj[~tr])),
                       czas_s={k: round(v, 1) for k, v in {**czasy_filtrow(zf), **czasy_wrapperow(zw, ["RFE"])}.items()}, **par),
                  cel / "parametry_przetwarzania.json")
    print("zapasowy:", tr.sum(), (~tr).sum(), "cech", len(par["cechy_koncowe"]), "wspólne zdjęcia", len(set(zdj[tr]) & set(zdj[~tr])))

    w = []                                                 # funkcje skryptu bez zmian, każda metoda w osobnym procesie
    for m in W2:
        w += etap(f"2_{m.lower()}", kat, f"import selekcja_Wrapper as s; s.wczytajDane(); s.{m.lower()}()")
    etap("2_sortowanie", kat, "import sortowanie_Wrapper as s; s.main()")
    skopiuj(kat, W.SEL, W1 + W2)
    czas = {**czasy_filtrow(f), **czasy_wrapperow(w, W2)}

    # kontrola: te same rankingi z niezależnych funkcji (rankingi.py), na tych samych danych
    zgodne = {}
    for m in W1 + W2:
        plik = list(W.wczytaj(W.SEL / f"DATA_{m}_TRAIN.csv").columns[:-1])
        moje = [X.columns[j] for j in R.FUNKCJE[m](X.to_numpy(), y, g)]
        zgodne[m] = plik == moje
        print(f"{m:7s} {czas[m]:8.1f} s  zgodny: {zgodne[m]}  {plik[:5]}")
    W.json_zapisz(dict(czas_s={k: round(v, 2) for k, v in czas.items()}, zgodne_z_kontrola=zgodne), W.QC / "selekcja6.json")
    assert all(zgodne.values()), zgodne
