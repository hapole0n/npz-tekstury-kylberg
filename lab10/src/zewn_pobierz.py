"""Faza 8: pobranie 54 oryginałów PNG Kylberg Sintorn Rotation Dataset (6 klas × 9 orientacji) z publicznej strony autorów."""
import hashlib
import json
from concurrent.futures import ThreadPoolExecutor

import requests

import wspolne as W

URL = "https://filedn.com/lkCRue0RhPO7ercIrqFRl2Y/datasets/KylbergSintornRotation/png-originals/"
KLASY = ["lentils01", "flaxseed01", "oatmeal01", "pearlsugar01", "rice01", "seeds02"]
KAT = W.ROOT / "dane_zewnetrzne" / "ksrd"


def pobierz(n: str) -> dict:
    p = KAT / n
    for _ in range(3):
        with requests.get(URL + n, stream=True, timeout=60) as r:
            r.raise_for_status()
            dl = int(r.headers["Content-Length"])
            if not (p.exists() and p.stat().st_size == dl):
                with open(p, "wb") as f:
                    for b in r.iter_content(1 << 20):
                        f.write(b)
        if p.stat().st_size == dl:
            return dict(plik=n, bajty=dl, sha256=hashlib.sha256(p.read_bytes()).hexdigest())
    raise RuntimeError(f"niepełny plik {n}")


KAT.mkdir(parents=True, exist_ok=True)
with ThreadPoolExecutor(3) as ex:
    w = list(ex.map(pobierz, [f"{k}-r{a:03d}.png" for k in KLASY for a in range(0, 360, 40)]))
(W.QC / "zewn_pobranie.json").write_text(json.dumps(dict(zrodlo=URL, pliki=w), indent=1), encoding="utf-8")
print(len(w), "plików,", sum(x["bajty"] for x in w), "B")
