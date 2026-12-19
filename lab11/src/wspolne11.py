"""Wspólne ścieżki, foldy po zdjęciach i uruchamianie skryptów prowadzącego (Lab11)."""
import csv
import json
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
L10 = ROOT.parent / "lab10" / "wynik"
WYN, QC, PRACA = ROOT / "wynik", ROOT / "qc", ROOT / "praca"
SEL = WYN / "WYNIKI SELEKCJI CECH"
PROGRAMY = ROOT.parent.parent / "NPZ_lab4" / "materialy" / "PROGRAMY"
POPRAWIONY = ROOT.parent.parent / "NPZ_lab4" / "poprawki" / "selekcja_Filter_poprawiony.py"
METODY = ["FISHER", "ANOVA", "RELIEF", "SFS", "SBS", "RFE", "MRMR", "L1", "PERM"]


def wczytaj(p):
    return pd.read_csv(p, sep=";")


def zapisz(df, p, **kw):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(p, sep=";", index=False, encoding="utf-8", **kw)


def json_zapisz(o, p):
    Path(p).parent.mkdir(parents=True, exist_ok=True)
    Path(p).write_text(json.dumps(o, ensure_ascii=False, indent=1), encoding="utf-8")


def indeks():
    """Wiersz data_full → zdjęcie, zbiór (z podzial_zdjec.csv), fold 0–2 dla zdjęć treningowych (−1 = test)."""
    d = wczytaj(L10 / "data_full_indeks.csv")
    m = wczytaj(L10 / "mapa_roi.csv")
    p = wczytaj(L10 / "podzial_zdjec.csv")
    assert (d.id == m.id).all() and (d.zdjecie == m.zdjecie).all()
    z = d[["wiersz", "id", "F", "klasa", "zdjecie"]].merge(p[["klasa", "zdjecie", "zbior"]], on=["klasa", "zdjecie"], how="left")
    assert len(z) == len(d) and (z.zbior == d.zbior).all() and (z.wiersz == d.wiersz).all()
    tr = p[p.zbior == "train"].sort_values(["klasa", "zdjecie"])
    nr = {(r.klasa, r.zdjecie): i for _, g in tr.groupby("klasa") for i, r in enumerate(g.itertuples())}
    z["fold"] = [nr.get((r.klasa, r.zdjecie), -1) for r in z.itertuples()]
    return z


def trening():
    """Zbiór treningowy po przetwarzaniu: X, y, fold (leave-one-photo-out)."""
    d = wczytaj(WYN / "DATA_TRAIN.csv")
    i = indeks().query("zbior == 'train'")
    assert (d.F.to_numpy() == i.F.to_numpy()).all()
    return d.drop(columns="F"), d.F.to_numpy(), i.fold.to_numpy()


def uruchom(nazwa, kat, kod):
    """Uruchamia kod Pythona w katalogu roboczym; dziennik z czasem każdego wiersza → qc/logi, czas → qc/logi/czasy.csv."""
    log = QC / "logi" / f"{nazwa}.txt"
    log.parent.mkdir(parents=True, exist_ok=True)
    env = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUNBUFFERED="1", MPLBACKEND="Agg")
    t0, wiersze = time.perf_counter(), []
    p = subprocess.Popen([sys.executable, "-u", "-c", kod], cwd=kat, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                         text=True, encoding="utf-8", errors="replace")
    with open(log, "w", encoding="utf-8") as f:
        for w in p.stdout:
            wiersze.append((time.perf_counter() - t0, w.rstrip()))
            f.write(f"[{wiersze[-1][0]:9.2f} s] {w.rstrip()}\n")
            f.flush()
    kodw, czas = p.wait(), time.perf_counter() - t0
    nowy = not (QC / "logi" / "czasy.csv").exists()
    with open(QC / "logi" / "czasy.csv", "a", encoding="utf-8", newline="") as f:
        c = csv.writer(f, delimiter=";")
        if nowy:
            c.writerow(["nazwa", "start", "czas_s", "kod"])
        c.writerow([nazwa, f"{datetime.now():%Y-%m-%d %H:%M:%S}", f"{czas:.1f}", kodw])
    if kodw:
        raise SystemExit(f"{nazwa}: kod {kodw}\n" + "\n".join(w for _, w in wiersze[-15:]))
    return wiersze, czas
