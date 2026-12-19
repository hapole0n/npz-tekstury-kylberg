"""Faza 5: mRMR, L1, permutacja; stabilność, konsensus, wspólne top-10, szybka kontrola. Tylko zdjęcia treningowe."""
import itertools
import json
import re
import time

import numpy as np
import pandas as pd
from joblib import Parallel, delayed
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import accuracy_score, f1_score
from sklearn.preprocessing import StandardScaler

import rankingi as R
import wspolne11 as W

TOP, NMAX = 10, 20
GRUPY = ["histogram", "gradient", "RLM", "COM", "AR", "falki"]


def grupa(c):
    if re.match(r"S\(", c):
        return "COM"
    if re.match(r"(Horzl|Vertl|45dgr|135dr|135dgr)_", c):
        return "RLM"
    if c.startswith("Gr"):
        return "gradient"
    if c.startswith("Teta") or c == "Sigma":
        return "AR"
    if c.startswith("Wav"):
        return "falki"
    assert re.match(r"(Mean|Variance|Skewness|Kurtosis|Perc\.)", c), c
    return "histogram"


def zapisz_pliki(m, ranking):
    for z in ("TRAIN", "TEST"):
        d = pd.read_csv(W.WYN / f"DATA_{z}.csv", sep=";", dtype=str)
        W.zapisz(d[ranking + ["F"]], W.SEL / f"DATA_{m}_{z}.csv")


if __name__ == "__main__":
    X, y, g = W.trening()
    A, cechy = X.to_numpy(), list(X.columns)
    czas = json.loads((W.QC / "selekcja6.json").read_text(encoding="utf-8"))["czas_s"]
    pelne = {m: list(W.wczytaj(W.SEL / f"DATA_{m}_TRAIN.csv").columns[:-1]) for m in W.METODY[:6]}
    for m in W.METODY[6:]:
        t = time.perf_counter()
        r = R.FUNKCJE[m](A, y, g, zwroc=True) if m == "L1" else R.FUNKCJE[m](A, y, g)
        if m == "L1":
            r, l1 = r
        czas[m] = round(time.perf_counter() - t, 2)
        pelne[m] = [cechy[j] for j in r]
        assert sorted(pelne[m]) == sorted(cechy)
        print(m, czas[m], "s", pelne[m][:5], flush=True)

    # rankingi na każdym foldzie: uczą się na 2 zdjęciach klasy, trzecie odłożone
    czesc = {}
    for f in range(3):
        sc = StandardScaler().fit(A[g != f])
        czesc[f] = sc.transform(A[g != f]), y[g != f], g[g != f], sc.transform(A[g == f]), y[g == f]
    zad = [(m, f) for m in W.METODY[:8] for f in range(3)]
    wyn = Parallel(n_jobs=6)(delayed(R.FUNKCJE[m])(*czesc[f][:3]) for m, f in zad)
    wyn += [R.perm(*czesc[f][:3]) for f in range(3)]
    foldowe = {f: {} for f in range(3)}
    for (m, f), r in zip(zad + [("PERM", f) for f in range(3)], wyn):
        foldowe[f][m] = [cechy[j] for j in r]

    stab = pd.DataFrame([dict(cecha=c, grupa=grupa(c), **{m: sum(c in foldowe[f][m][:TOP] for f in range(3)) for m in W.METODY}) for c in cechy])
    stab["razem"] = stab[W.METODY].sum(axis=1)
    pelne["KONSENSUS"], suma = R.konsensus({m: pelne[m] for m in W.METODY}, dict(zip(stab.cecha, stab.razem)))
    for f in range(3):
        foldowe[f]["KONSENSUS"], _ = R.konsensus({m: foldowe[f][m] for m in W.METODY}, {})
    W.zapisz(stab.sort_values(["razem", "cecha"], ascending=[False, True]), W.WYN / "stabilnosc.csv")
    bez, _ = R.konsensus({m: pelne[m] for m in W.METODY if m != "ANOVA"}, dict(zip(stab.cecha, stab.razem)))
    for m in W.METODY[6:] + ["KONSENSUS"]:
        zapisz_pliki(m, pelne[m])
    metody = W.METODY + ["KONSENSUS"]
    W.zapisz(pd.DataFrame({"miejsce": range(1, len(cechy) + 1), **{m: pelne[m] for m in metody}}), W.WYN / "rankingi.csv")
    W.zapisz(pd.DataFrame([dict(miejsce=i + 1, cecha=c, grupa=grupa(c), suma_miejsc=suma[c], stabilnosc=int(stab.set_index("cecha").razem[c]))
                           for i, c in enumerate(pelne["KONSENSUS"])]), W.WYN / "konsensus.csv")
    wsp = pd.DataFrame([[len(set(pelne[a][:TOP]) & set(pelne[b][:TOP])) for b in metody] for a in metody], index=metody, columns=metody)
    W.zapisz(wsp.reset_index(names="metoda"), W.WYN / "wspolne_top10.csv")
    gr = pd.DataFrame([dict(grupa=x, wszystkie=sum(grupa(c) == x for c in cechy), **{m: sum(grupa(c) == x for c in pelne[m][:TOP]) for m in metody}) for x in GRUPY])
    W.zapisz(gr, W.WYN / "grupy_top10.csv")
    W.zapisz(pd.DataFrame([dict(fold=f + 1, metoda=m, miejsce=i + 1, cecha=c) for f in range(3) for m in metody for i, c in enumerate(foldowe[f][m])]),
             W.QC / "rankingi_foldy.csv")

    # szybka kontrola: LDA na N pierwszych cechach; ranking foldu nie widział odłożonego zdjęcia
    w = []
    for m, f in itertools.product(metody, range(3)):
        Xa, ya, _, Xb, yb = czesc[f]
        for zrodlo, r in (("fold", foldowe[f][m]), ("pelny", pelne[m])):
            for N in range(1, min(NMAX, len(cechy)) + 1):
                k = [cechy.index(c) for c in r[:N]]
                p = LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto").fit(Xa[:, k], ya).predict(Xb[:, k])
                w.append(dict(metoda=m, ranking=zrodlo, N=N, fold=f + 1, accuracy=accuracy_score(yb, p), macro_f1=f1_score(yb, p, average="macro")))
    kr = pd.DataFrame(w)
    W.zapisz(kr, W.QC / "krzywe_foldy.csv", float_format="%.5f")
    kr = kr.groupby(["metoda", "ranking", "N"], sort=False)[["accuracy", "macro_f1"]].mean().reset_index()
    W.zapisz(kr, W.WYN / "krzywe_top_n.csv", float_format="%.5f")
    jac = {m: float(np.mean([len(set(foldowe[a][m][:TOP]) & set(foldowe[b][m][:TOP])) for a, b in ((0, 1), (0, 2), (1, 2))])) for m in metody}
    pods = pd.DataFrame([dict(metoda=m, czas_s=czas.get(m), wspolne_top10_miedzy_foldami=round(jac[m], 2),
                              **{f"acc_N{N}": kr[(kr.metoda == m) & (kr.ranking == "fold") & (kr.N == N)].accuracy.iloc[0] for N in (5, 10, 15, 20) if N <= len(cechy)},
                              srednia_acc=kr[(kr.metoda == m) & (kr.ranking == "fold") & (kr.N >= 2)].accuracy.mean()) for m in metody])
    W.zapisz(pods, W.WYN / "metody_podsumowanie.csv", float_format="%.4f")
    W.json_zapisz(dict(l1=l1, konsensus_bez_anova_wspolne_top10=len(set(bez[:TOP]) & set(pelne["KONSENSUS"][:TOP])),
                       fisher_rowny_anova=pelne["FISHER"] == pelne["ANOVA"]), W.QC / "analiza.json")
    print(pods.round(3).to_string(index=False)); print(wsp.to_string()); print(gr.to_string(index=False))
    print(stab.sort_values("razem", ascending=False).head(12).to_string(index=False)); print("KONSENSUS", pelne["KONSENSUS"][:12]); print(l1)
