"""Rankingi 9 metod jako funkcje (X, y, fold) → lista kolumn od najlepszej. Walidacja wewnętrzna zawsze po zdjęciach."""
import warnings

import numpy as np
from mlxtend.feature_selection import SequentialFeatureSelector
from skfeature.function.similarity_based import fisher_score, reliefF
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import RFE, f_classif, mutual_info_classif
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.model_selection import PredefinedSplit
from sklearn.neighbors import KNeighborsClassifier

warnings.filterwarnings("ignore")
ZIARNO = 100
SIATKA_C = [0.01, 0.03, 0.1, 0.3, 1, 3, 10]


def foldy(g):
    return PredefinedSplit(np.unique(g, return_inverse=True)[1])


def fisher(X, y, g):
    return list(fisher_score.fisher_score(X, y, mode="index"))


def anova(X, y, g):
    return list(np.argsort(f_classif(X, y)[0], 0)[::-1])


def relief(X, y, g):
    return list(reliefF.reliefF(X, y, mode="index"))


def _sekwencyjna(X, y, g, wprzod):
    d = X.shape[1]
    s = SequentialFeatureSelector(KNeighborsClassifier(n_neighbors=5), d if wprzod else 1, forward=wprzod, floating=False, verbose=0,
                                  scoring="accuracy", cv=foldy(g)).fit(X, y)
    r = []
    for k in range(1, d + 1):
        r += [c for c in s.subsets_[k]["feature_idx"] if c not in r]
    return r


def sfs(X, y, g):
    return _sekwencyjna(X, y, g, True)


def sbs(X, y, g):
    return _sekwencyjna(X, y, g, False)


def rfe(X, y, g):
    return list(np.argsort(RFE(LogisticRegression(), n_features_to_select=1, step=1).fit(X, y).ranking_, kind="stable"))


def mrmr(X, y, g):
    """Iloraz: informacja wzajemna z klasą / średnia |r| z cechami już wybranymi."""
    mi = mutual_info_classif(X, y, random_state=ZIARNO)
    r = np.abs(np.corrcoef(X, rowvar=False))
    w = [int(np.argmax(mi))]
    while len(w) < X.shape[1]:
        zost = [j for j in range(X.shape[1]) if j not in w]
        w.append(zost[int(np.argmax(mi[zost] / np.maximum(r[np.ix_(zost, w)].mean(1), 1e-3)))])
    return w


def _l1(C):
    return LogisticRegression(solver="saga", l1_ratio=1, C=C, max_iter=3000, tol=1e-3, random_state=ZIARNO)


def l1_dobor(X, y, g):
    return {C: float(np.mean([f1_score(y[b], _l1(C).fit(X[a], y[a]).predict(X[b]), average="macro") for a, b in foldy(g).split()]))
            for C in SIATKA_C}


def l1(X, y, g, zwroc=False):
    ocena = l1_dobor(X, y, g)
    C = min(ocena, key=lambda c: (-round(ocena[c], 6), c))
    waga = np.abs(_l1(C).fit(X, y).coef_).sum(0)
    r = list(np.argsort(-waga, kind="stable"))
    return (r, dict(C=C, macro_f1=ocena, zerowe_cechy=int((waga == 0).sum()))) if zwroc else r


def perm(X, y, g):
    w = np.zeros(X.shape[1])
    for a, b in foldy(g).split():
        rf = RandomForestClassifier(500, random_state=ZIARNO, n_jobs=-1).fit(X[a], y[a])
        rf.n_jobs = 1                                       # małe zbiory: jeden wątek na predykcję jest szybszy
        w += permutation_importance(rf, X[b], y[b], n_repeats=10, random_state=ZIARNO, scoring="accuracy", n_jobs=-1).importances_mean
    return list(np.argsort(-w, kind="stable"))


FUNKCJE = dict(FISHER=fisher, ANOVA=anova, RELIEF=relief, SFS=sfs, SBS=sbs, RFE=rfe, MRMR=mrmr, L1=l1, PERM=perm)


def konsensus(rankingi, stabilnosc):
    """Borda: suma miejsc; remis → częstsza obecność w top-10 foldów, potem kolejność kolumn."""
    cechy = sorted(next(iter(rankingi.values())))
    suma = {c: sum(list(r).index(c) + 1 for r in rankingi.values()) for c in cechy}
    return sorted(cechy, key=lambda c: (suma[c], -stabilnosc.get(c, 0), c)), suma
