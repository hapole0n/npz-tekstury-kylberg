"""Faza 3: pilot rozmiaru ROI (c → f) – WYŁĄCZNIE zdjęcia treningowe.

  python pilot.py bmp     – 30 obrazów na klasę (po 10 z każdego z 3 zdjęć treningowych), środkowy ROI, 5 wariantów
  python pilot.py mazda   – raporty .par wszystkich wariantów (jedna kopia MaZda naraz)
  python pilot.py ocena   – leave-one-photo-out (3 foldy), LDA i liniowy SVM → qc/pilot_roi.csv, qc/pilot_foldy.csv
"""
import sys
import time

import numpy as np
import pandas as pd

import roi as R
import wspolne as W

WARIANTY = [(100, 100), (331, 100), (225, 75), (331, 75), (200, 50)]
NA_ZDJECIE = 10
KOD = "P_{}_{}".format


def obrazy() -> pd.DataFrame:
    pod = pd.read_csv(W.ROOT / "wynik" / "podzial_zdjec.csv", sep=";")
    rng = np.random.default_rng(100)
    w = []
    for k, klasa in enumerate(R.KLASY, 1):
        tr = pod[(pod.klasa == klasa) & (pod.zbior == "train")].zdjecie.tolist()
        assert len(tr) == 3
        for fold, z in enumerate(tr):
            for nr in sorted(rng.choice(40, NA_ZDJECIE, replace=False) + 40 * (z - 1)):
                w.append(dict(klasa=k - 1, nazwa=klasa, nr_pliku=int(nr), zdjecie=z, fold=fold, id=f"{k:02d}_{nr:03d}"))
    return pd.DataFrame(w)


def bmp():
    ob = obrazy()
    ob.to_csv(W.QC / "pilot_obrazy.csv", sep=";", index=False, encoding="utf-8")
    for c, f in WARIANTY:
        wiersze, obciete = [], 0
        for o in ob.itertuples():
            (x, y), = R.siatka(331, c, 1)
            a, n = R.zrob_roi(R.szary(R.plik_kylberg(o.klasa + 1, o.nr_pliku)), x, y, c, f)
            obciete += n
            wiersze.append(dict(id=o.id, klasa=o.klasa, obraz=a))
        R.zapisz_zbior(KOD(c, f), wiersze, f)
        print(f"{c} → {f}: {len(wiersze)} ROI, obcięte piksele {obciete / len(wiersze) / f / f:.2%}")


def mazda():
    import mazda as Z
    czasy = []
    for c, f in WARIANTY:
        t = time.time()
        Z.tryb_uruchom(KOD(c, f), W.PARTIA, None)
        czasy.append(dict(c=c, f=f, roi=len(obrazy()), czas_s=round(time.time() - t, 1)))
        W.zapisz_json(W.QC / f"pilot_czas_{c}_{f}.json", czasy[-1])
    print(czasy)


def cechy(kod: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    leg = W.czytaj_csv(W.plik_legendy(kod))
    X = pd.DataFrame([W.czytaj_par(W.katalog_zbioru(kod) / p)["cechy"] for p in leg.plik_par])
    assert X.notna().all().all() and (X["_Area"] == leg.szer_px ** 2).all()
    return X[[c for c in X if not c.startswith("_")]], leg


def ocena():
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
    from sklearn.metrics import accuracy_score, f1_score
    from sklearn.preprocessing import StandardScaler
    from sklearn.svm import SVC
    ob = obrazy()
    test = pd.read_csv(W.ROOT / "wynik" / "podzial_zdjec.csv", sep=";").query("zbior == 'test'")
    assert not ob.merge(test, left_on=["nazwa", "zdjecie"], right_on=["klasa", "zdjecie"]).shape[0], "zdjęcie testowe w pilocie!"
    foldy = []
    for c, f in WARIANTY:
        X, leg = cechy(KOD(c, f))
        assert (leg.id_roi == ob.id).all()
        y = leg.klasa.to_numpy()
        for fold in range(3):
            te = (ob.fold == fold).to_numpy()
            sc = StandardScaler().fit(X[~te])
            zmienne = X[~te].std().to_numpy() > 1e-12
            A, B = sc.transform(X[~te])[:, zmienne], sc.transform(X[te])[:, zmienne]
            r = np.triu(np.abs(np.corrcoef(A, rowvar=False)), 1)
            zost = []
            for j in range(A.shape[1]):                     # zostaje pierwsza cecha z każdej pary |r| > 0,9
                if not zost or r[zost, j].max() <= 0.9:
                    zost.append(j)
            for nazwa, m in (("LDA", LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto")),
                             ("SVM", SVC(kernel="linear", C=1.0))):
                p = m.fit(A[:, zost], y[~te]).predict(B[:, zost])
                foldy.append(dict(c=c, f=f, fold=fold + 1, model=nazwa, cech=len(zost),
                                  accuracy=accuracy_score(y[te], p), macro_f1=f1_score(y[te], p, average="macro")))
    d = pd.DataFrame(foldy)
    d.to_csv(W.QC / "pilot_foldy.csv", sep=";", index=False, float_format="%.4f", encoding="utf-8")
    w = []
    for c, f in WARIANTY:
        g = d[(d.c == c) & (d.f == f)]
        cz = W.czytaj_json(W.QC / f"pilot_czas_{c}_{f}.json")
        X, leg = cechy(KOD(c, f))
        wi = dict(c=c, f=f, roi=len(leg), cech_mazda=X.shape[1], skale_falkowe=W.skale_falkowe(X.columns),
                  s_na_roi=cz["czas_s"] / cz["roi"])
        for m in ("LDA", "SVM"):
            wi[f"acc_{m}"], wi[f"f1_{m}"] = g[g.model == m][["accuracy", "macro_f1"]].mean()
        wi["acc"], wi["macro_f1"] = g.accuracy.mean(), g.macro_f1.mean()
        w.append(wi)
    s = pd.DataFrame(w)
    naj = s.macro_f1.max()
    s["wybrany"] = s.index == s[s.macro_f1 > naj - 0.01].sort_values(["f", "macro_f1"], ascending=[True, False]).index[0]
    s.to_csv(W.QC / "pilot_roi.csv", sep=";", index=False, float_format="%.4f", encoding="utf-8")
    print(s.round(4).to_string(index=False))


if __name__ == "__main__":
    dict(bmp=bmp, mazda=mazda, ocena=ocena)[sys.argv[1]]()
