"""Faza 0: test MaZda: po 1 ROI 50, 75 i 100 px z klasy 1 (tylko sprawdzenie programu, bez oceny cech).

Każdy rozmiar = osobne uruchomienie MaZda (ROI programu nie rośnie między obrazami). Wynik: qc/test_mazda/.
"""
import importlib
import shutil

import makra as M
import roi as R
import wspolne as W

mazda = importlib.import_module("mazda")
KAT = W.QC / "test_mazda"
shutil.rmtree(KAT, ignore_errors=True)
obraz = R.szary(R.plik_kylberg(1, 0))
wynik = {}
for f in (50, 75, 100):
    bmp, par = KAT / f"test_{f}.bmp", KAT / f"test_{f}.par"
    R.zapisz_bmp(R.zrob_roi(obraz, 0, 0, f, f)[0], bmp)
    makro = M.zapisz_makro(KAT / f"test_{f}.txt", M.tresc_makra([dict(bmp=bmp, par=par)]))
    s = mazda.wykonaj_makro(makro, [par], limit_bez_postepu=120, opis=f"{f} px")
    c = W.czytaj_par(par)["cechy"]
    wynik[f] = dict(status=s["status"], czas_s=s["czas_s"], cech=len(c), skale=W.skale_falkowe(c), pole=c["_Area"],
                    zgodna=W.lista_cech_zgodna(list(c), W.cechy_wzorcowe()))
    assert c["_Area"] == f * f, "ROI ≠ cały kadr"
W.zapisz_json(KAT / "wynik.json", wynik)
for f, w in wynik.items():
    print(f, w)
