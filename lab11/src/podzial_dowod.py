"""Faza 3: podział losowy i podział po zdjęciach – szybka kontrola, TYLKO zdjęcia treningowe, te same cechy i modele."""
import numpy as np
import pandas as pd
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.metrics import accuracy_score, f1_score
from sklearn.model_selection import KFold, PredefinedSplit, train_test_split
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

import wspolne11 as W

i = W.indeks()
tr = (i.zbior == "train").to_numpy()
d = W.wczytaj(W.PRACA / "1_przetwarzanie" / "DATA_FULL.csv")[tr]
X, y, fold = d.drop(columns="F").to_numpy(), d.F.to_numpy(), i.fold.to_numpy()[tr]
assert len(y) == 1200 and (fold >= 0).all()
n = np.arange(len(y))
SCHEMATY = [("losowo 70/30 (prowadzący)", [train_test_split(n, test_size=0.3, random_state=100)]),
            ("losowo 70/30, 200 powtórzeń", [train_test_split(n, test_size=0.3, random_state=s) for s in range(200)]),
            ("losowo, 10 foldów", list(KFold(10, shuffle=True, random_state=100).split(n))),
            ("losowo, 3 foldy (tyle danych co po zdjęciach)", list(KFold(3, shuffle=True, random_state=100).split(n))),
            ("po zdjęciach, 3 foldy", list(PredefinedSplit(fold).split()))]
w = []
for nazwa, podzialy in SCHEMATY:
    for model, m in (("LDA", LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")), ("kNN", KNeighborsClassifier(5))):
        for f, (a, b) in enumerate(podzialy, 1):
            p = make_pipeline(StandardScaler(), m).fit(X[a], y[a]).predict(X[b])
            w.append(dict(podzial=nazwa, model=model, fold=f, n_uczenie=len(a), n_kontrola=len(b), bledy=int((p != y[b]).sum()),
                          accuracy=accuracy_score(y[b], p), macro_f1=f1_score(y[b], p, average="macro")))
f = pd.DataFrame(w)
W.zapisz(f, W.QC / "podzial_foldy.csv", float_format="%.5f")
s = f.groupby(["podzial", "model"], sort=False).agg(foldy=("fold", "size"), n_uczenie=("n_uczenie", "mean"), accuracy=("accuracy", "mean"),
                                                    acc_min=("accuracy", "min"), acc_max=("accuracy", "max"), macro_f1=("macro_f1", "mean")).reset_index()
W.zapisz(s, W.WYN / "podzial_porownanie.csv", float_format="%.5f")
print(s.round(4).to_string(index=False)); print(f[f.podzial.str.startswith("po")].round(4).to_string(index=False))
