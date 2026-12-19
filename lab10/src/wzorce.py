"""Faza 1: wielkość wzorców w klasach (px na obrazie 331 × 331), dwie niezależne metody.

- autokorelacja: 2 × promień pierwszego minimum uśrednionej kątowo funkcji autokorelacji (okres wzoru);
- granulometria: mediana średnicy w widmie wzorców (otwarcia i domknięcia dyskami; średnia dla ziaren jasnych i ciemnych).
Wyniki dla wszystkich 160 obrazów; kolumna mediana_train (tylko zdjęcia treningowe) służy do wyboru wariantów ROI.
"""
from concurrent.futures import ProcessPoolExecutor

import cv2
import numpy as np
import pandas as pd

import roi as R
import wspolne as W

PROMIENIE = list(range(1, 41))


def autokorelacja(a: np.ndarray) -> float:
    a = a - a.mean()
    n = a.shape[0]
    F = np.fft.fft2(a, s=(2 * n, 2 * n))
    ac = np.fft.ifft2(np.abs(F) ** 2).real
    okno = np.fft.ifft2(np.abs(np.fft.fft2(np.ones_like(a), s=(2 * n, 2 * n))) ** 2).real
    m = n // 2
    d = np.r_[-m:m + 1]
    blok = (ac / np.maximum(okno, 1))[np.ix_(d, d)]
    r = np.rint(np.hypot(*np.meshgrid(d, d))).astype(int).ravel()
    prof = np.bincount(r, blok.ravel())[:m] / np.bincount(r)[:m]
    prof = np.convolve(prof / prof[0], np.ones(3) / 3, "same")      # lekkie wygładzenie
    for i in range(2, m - 2):
        if prof[i] <= prof[i - 1] and prof[i] < prof[i + 1] and prof[i] < 0.2:
            return 2.0 * i
    return float("nan")


def granulometria(a: np.ndarray) -> float:
    wyn = []
    for b in (a, 255 - a):
        v = [float(b.sum())]
        for r in PROMIENIE:
            el = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
            v.append(float(cv2.morphologyEx(b, cv2.MORPH_OPEN, el, borderType=cv2.BORDER_REFLECT).sum()))
        widmo = np.maximum(-np.diff(v), 0)
        cs = np.cumsum(widmo) / widmo.sum()
        wyn.append(2 * float(np.interp(0.5, cs, PROMIENIE)) + 1)
    return float(np.mean(wyn))


def licz(z):
    cv2.setNumThreads(1)
    k, nr = z
    a = R.szary(R.plik_kylberg(k, nr))
    return dict(klasa_nr=k, klasa=R.KLASY[k - 1], nr=nr, zdjecie=nr // 40 + 1,
                okres=autokorelacja(a.astype(float)), gran=granulometria(a))


def main():
    with ProcessPoolExecutor(6) as ex:
        df = pd.DataFrame(ex.map(licz, [(k, n) for k in range(1, 11) for n in range(160)], chunksize=20))
    pod = pd.read_csv(W.ROOT / "wynik" / "podzial_zdjec.csv", sep=";")
    df = df.merge(pod, on=["klasa", "zdjecie"], how="left")
    df.to_csv(W.QC / "wzorce_obrazy.csv", sep=";", index=False, float_format="%.2f", encoding="utf-8")
    w = []
    for k, g in df.groupby("klasa", sort=False):
        t = g[g.zbior == "train"]
        w.append(dict(klasa=k, okres_px_autokorelacja=g.okres.median(), rozmiar_px_granulometria=g.gran.median(),
                      mediana=g.okres.median(), p10=g.okres.quantile(.1), p90=g.okres.quantile(.9),
                      gran_p10=g.gran.quantile(.1), gran_p90=g.gran.quantile(.9), bez_minimum=int(g.okres.isna().sum()),
                      okres_train=t.okres.median(), gran_train=t.gran.median()))
    s = pd.DataFrame(w)
    s.to_csv(W.QC / "wzorce.csv", sep=";", index=False, float_format="%.1f", encoding="utf-8")
    print(s.round(1).to_string(index=False))


if __name__ == "__main__":
    main()
