"""ekstrakcja_prowadzacego.py – uruchomienie skryptu prowadzącego `ekstrakcjaDanych.py` (bez zmian logiki).

Skrypt prowadzącego czyta pliki klasaK-N.par z katalogu roboczego („Wszystkie pliki *.PAR powinny być
w katalogu roboczym programu”), dlatego:
  1. katalog roboczy qc/ekstrakcja_<kod>/ – płaskie kopie wszystkich raportów zbiory/<zbiór>/klasaK-par/klasaK-N.par;
  2. kopia robocza skryptu – oryginał materialy/ekstrakcjaDanych.py ze zmienionymi WYŁĄCZNIE parametrami:
     liczebności klas (z legenda_klas.csv), odkomentowane wiersze klas 2 i 3 oraz dopisane analogiczne wiersze
     klasy 4 (liczba klas 2 → 5); różnice zapisywane w qc/ekstrakcja_<kod>_diff.txt (DECYZJE.md, faza 7);
  3. wynik DATA_FULL.csv kopiowany do zbiory/<zbiór>/data_full.csv.
Użycie:  python ekstrakcja_prowadzacego.py [--zbior A]
"""
from __future__ import annotations

import argparse
import difflib
import os
import shutil
import subprocess
import sys

import wspolne as W

ORYGINAL = W.ROOT / "materialy" / "ekstrakcjaDanych.py"


def kopia_robocza(liczebnosci: dict[int, int]) -> str:
    """Tekst skryptu z podmienionymi parametrami (CRLF zachowane)."""
    t = ORYGINAL.read_bytes().decode("utf-8")
    nl = "\r\n" if "\r\n" in t else "\n"
    zam = [
        (f"LICZEBNOSC_KLASY_0 = 10{nl}LICZEBNOSC_KLASY_1 = 10{nl}#LICZEBNOSC_KLASY_2 = {nl}#LICZEBNOSC_KLASY_3 = {nl}",
         "".join(f"LICZEBNOSC_KLASY_{k} = {n}{nl}" for k, n in sorted(liczebnosci.items()))),
    ]
    ost = max(liczebnosci)
    # wiersze klas 2 i 3 odkomentowane, klas 4…9 dopisane na ich wzór
    dod = "".join(f"        print('*** KLASA {k} ***'){nl}        dodajKlase(writer, 'klasa{k}-', LICZEBNOSC_KLASY_{k}){nl}"
                  for k in range(2, ost + 1))
    eks = "".join(f"    print('*** TWORZENIE PLIKÓW TYMCZASOWYCH - KLASA {k} ***'){nl}"
                  f"    ekstrakcjaDanych('klasa{k}-', LICZEBNOSC_KLASY_{k}){nl}" for k in range(2, ost + 1))
    suma = lambda n: "+".join(f"LICZEBNOSC_KLASY_{i}" for i in range(n))
    ety = "".join(f"    dane.loc[{suma(k)}:{suma(k + 1)}-1,'F'] = {k}{nl}" for k in range(2, ost + 1))
    kom = lambda wzor: "".join(wzor.format(k=k, nl=nl) for k in (2, 3))
    zam += [
        (kom("        #print('*** KLASA {k} ***'){nl}        #dodajKlase(writer, 'klasa{k}-', LICZEBNOSC_KLASY_{k}){nl}"), dod),
        ("".join(f"    #dane.loc[{suma(k)}:{suma(k + 1)}-1,'F'] = {k}{nl}" for k in (2, 3)), ety),
    ]
    i = t.index("    #print('*** TWORZENIE PLIKÓW TYMCZASOWYCH - KLASA 2")
    zam.append((t[i:t.index("    scalanieDanych()", i)], eks))
    for stary, nowy in zam:
        if t.count(stary) != 1:
            raise SystemExit(f"Nie znaleziono (dokładnie raz) fragmentu skryptu prowadzącego:\n{stary}")
        t = t.replace(stary, nowy)
    return t


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--zbior", default="K", choices=sorted(W.ZBIORY_LAB2))
    kod = ap.parse_args().zbior
    leg = W.czytaj_csv(W.plik_legendy(kod))
    baza = W.katalog_zbioru(kod)
    liczebnosci = {int(k): int(n) for k, n in leg.groupby("klasa").size().items()}
    if sorted(liczebnosci) != list(range(10)):
        raise SystemExit(f"Kopia robocza przewiduje klasy 0–9, a w legendzie są: {sorted(liczebnosci)}")

    rob = W.QC / f"ekstrakcja_{kod}"
    if rob.exists():
        shutil.rmtree(rob)
    rob.mkdir(parents=True)
    for p in leg["plik_par"]:
        src = baza / p
        if not src.exists():
            raise SystemExit(f"Brak raportu {src} – najpierw mazda.py uruchom i kontrola_par.py")
        shutil.copy2(src, rob / src.name)

    tekst = kopia_robocza(liczebnosci)
    (rob / ORYGINAL.name).write_bytes(tekst.encode("utf-8"))
    oryg = ORYGINAL.read_bytes().decode("utf-8").splitlines()
    diff = "\n".join(difflib.unified_diff(oryg, tekst.splitlines(), "materialy/ekstrakcjaDanych.py",
                                          f"qc/ekstrakcja_{kod}/ekstrakcjaDanych.py", lineterm=""))
    W.zapisz_txt(W.QC / f"ekstrakcja_{kod}_diff.txt", diff + "\n")

    print(f"Katalog roboczy: {rob} ({len(leg)} raportów .par); liczebności klas: {liczebnosci}")
    env = dict(os.environ, PYTHONIOENCODING="utf-8")
    wyn = subprocess.run([sys.executable, ORYGINAL.name], cwd=rob, env=env, capture_output=True, text=True,
                         encoding="utf-8", errors="replace")
    W.zapisz_txt(W.QC / f"ekstrakcja_{kod}_stdout.txt", wyn.stdout + ("\n--- stderr ---\n" + wyn.stderr if wyn.stderr else ""))
    if wyn.returncode != 0:
        print(wyn.stderr[-3000:])
        raise SystemExit(f"Skrypt prowadzącego zakończył się błędem (kod {wyn.returncode}) – qc/ekstrakcja_{kod}_stdout.txt")
    wynik = rob / "DATA_FULL.csv"
    cel = baza / W.NAZWA_DATA_FULL
    shutil.copy2(wynik, cel)
    for p in rob.glob("*.par"):          # kopie raportów niepotrzebne po zakończeniu (oryginały w klasaK-par/)
        p.unlink()
    wiersze = sum(1 for _ in open(cel, encoding="utf-8")) - 1
    print(f"Skrypt prowadzącego: OK → {wynik.name} skopiowany jako {cel} ({wiersze} wierszy danych)")
    print(f"Różnice kopii roboczej względem oryginału: qc/ekstrakcja_{kod}_diff.txt")


if __name__ == "__main__":
    main()
