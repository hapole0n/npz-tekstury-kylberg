"""roi.py – jedna wspólna ścieżka obrazu dla wszystkich zbiorów: kadr c × c → zmniejszenie do f × f (INTER_AREA)
→ skala szarości 8 bit → wyrównanie jasności (średnia 127, odchylenie 40) → BMP 8 bit z paletą szarości + legenda MaZda.

Samokontrola:  python roi.py
"""
from __future__ import annotations

import struct
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from PIL import Image

import wspolne as W

SREDNIA, ODCHYLENIE = 127.0, 40.0
ZBIOR = W.ROOT.parent / "lab09" / "zbior_roboczy"
KLASY = ["lentils1", "linseeds1", "oatmeal1", "pearlsugar1", "rice1", "rice2", "sesameseeds1", "sand1", "grass1", "stone1"]


def plik_kylberg(klasa_nr: int, nr: int) -> Path:
    return ZBIOR / f"{klasa_nr:02d}_Kyberge_{KLASY[klasa_nr - 1]}" / f"{nr}.jpg"


def szary(p: Path) -> np.ndarray:
    """Obraz jako szarość 8 bit: równe kanały → jeden kanał, kolor → BT.601 (tryb L w Pillow)."""
    with Image.open(p) as im:
        a = np.asarray(im)
        if a.ndim == 2:
            if a.dtype != np.uint8:
                raise ValueError(f"{p}: oczekiwano 8 bit, jest {a.dtype}")
            return a
        a = a[..., :3]
        if (a[..., 0] == a[..., 1]).all() and (a[..., 0] == a[..., 2]).all():
            return a[..., 0]
        return np.asarray(im.convert("RGB").convert("L"))


def zrob_roi(obraz: np.ndarray, x: int, y: int, c: int, f: int) -> tuple[np.ndarray, int]:
    """ROI f × f (uint8) po wyrównaniu jasności i liczba pikseli obciętych do 0–255."""
    k = obraz[y:y + c, x:x + c]
    if k.shape != (c, c):
        raise ValueError(f"kadr poza obrazem: x={x}, y={y}, c={c}, obraz {obraz.shape}")
    k = k.astype(np.float64)
    if c != f:
        k = cv2.resize(k, (f, f), interpolation=cv2.INTER_AREA)
    s = k.std()
    if s < 1e-6:
        raise ValueError("ROI jednolity – brak tekstury")
    k = np.rint((k - k.mean()) / s * ODCHYLENIE + SREDNIA)
    return np.clip(k, 0, 255).astype(np.uint8), int(((k < 0) | (k > 255)).sum())


def siatka(bok: int, c: int, n: int) -> list[tuple[int, int]]:
    """Pozycje n × n niepokrywających się kadrów c × c, rozłożonych równo w obrazie (n = 1 → środek)."""
    if n * c > bok:
        raise ValueError(f"{n} × {c} px nie mieści się w {bok} px")
    odstep = (bok - n * c) / (n + 1)
    p = [int(round(odstep + i * (c + odstep))) for i in range(n)]
    return [(x, y) for y in p for x in p]


def zapisz_bmp(a: np.ndarray, p: Path) -> None:
    """BMP 8 bit/piksel, paleta 256 szarości; kontrola nagłówka i odczyt zwrotny piksel w piksel."""
    p.parent.mkdir(parents=True, exist_ok=True)
    Image.fromarray(a).save(p)
    b = p.read_bytes()
    off = struct.unpack_from("<I", b, 10)[0]
    ih, szer, wys, _, bity, kompr = struct.unpack_from("<IiiHHI", b, 14)
    pal = np.frombuffer(b[14 + ih:14 + ih + 1024], np.uint8).reshape(256, 4)
    dobrze = (bity == 8 and kompr == 0 and (pal[:, :3] == np.arange(256)[:, None]).all()
              and off + ((szer + 3) // 4) * 4 * abs(wys) == len(b))
    with Image.open(p) as im:
        if not dobrze or not np.array_equal(np.asarray(im), a):
            raise RuntimeError(f"Niepoprawny BMP: {p}")


def zapisz_zbior(kod: str, wiersze: list[dict], f: int) -> pd.DataFrame:
    """wiersze: id, klasa (0…9), obraz (uint8) → BMP klasaK/N.bmp (N = 1… w kolejności wierszy) + legenda.csv."""
    baza = W.katalog_zbioru(kod)
    licznik: dict[int, int] = {}
    leg = []
    for w in wiersze:
        k = int(w["klasa"])
        n = licznik[k] = licznik.get(k, 0) + 1
        bmp = f"klasa{k}/{n}.bmp"
        zapisz_bmp(w["obraz"], baza / bmp)
        (baza / f"klasa{k}-par").mkdir(exist_ok=True)
        a = w["obraz"].astype(float)
        leg.append(dict(klasa=k, nr=n, plik_bmp=bmp, plik_par=f"klasa{k}-par/klasa{k}-{n}.par", szer_px=f, wys_px=f,
                        jasnosc_srednia=a.mean(), jasnosc_wariancja=a.var(), id_roi=w["id"]))
    leg = pd.DataFrame(leg)
    W.zapisz_csv(leg, W.plik_legendy(kod))
    return leg


if __name__ == "__main__":
    a = np.random.default_rng(0).integers(60, 200, (331, 331)).astype(np.uint8)
    r, _ = zrob_roi(a, 10, 10, 300, 75)
    assert r.shape == (75, 75) and abs(r.mean() - 127) < 1 and abs(r.std() - 40) < 1
    assert siatka(331, 331, 1) == [(0, 0)] and len(set(siatka(331, 150, 2))) == 4
    for c, n in ((150, 2), (100, 3), (75, 4)):
        s = sorted({x for x, _ in siatka(331, c, n)})
        assert s[0] >= 0 and s[-1] + c <= 331 and all(q - p >= c for p, q in zip(s, s[1:]))
    assert szary(plik_kylberg(1, 0)).shape == (331, 331)
    print("roi.py: OK")
