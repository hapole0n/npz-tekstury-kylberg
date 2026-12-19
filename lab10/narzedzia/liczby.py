"""Liczby i rysunki do slajdów i raportu – wyłącznie z plików wyników (qc/, wynik/). Wyjście: prezentacja/liczby.tex,
../raport/liczby_lab10.tex, prezentacja/rysunki/*.png (kopie w ../raport/rysunki/)."""
import shutil
import sys
from collections import Counter
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib import font_manager as fm
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import roi as R          # noqa: E402
import wspolne as W      # noqa: E402

QC, WYN, RYS, RAP = ROOT / "qc", ROOT / "wynik", ROOT / "prezentacja" / "rysunki", ROOT.parent / "raport"
csv = lambda p: pd.read_csv(p, sep=";")
pl = lambda x, n: f"{x:.{n}f}".replace(".", "{,}")
wz, pil, fol = csv(QC / "wzorce.csv"), csv(QC / "pilot_roi.csv"), csv(QC / "pilot_foldy.csv")
mapa, par, st = csv(WYN / "mapa_roi.csv"), W.czytaj_json(WYN / "parametry_roi.json"), W.czytaj_json(QC / "roi_statystyka.json")
full, mz = csv(WYN / "data_full.csv"), csv(WYN / "mapa_zewn.csv")
log = pd.read_csv(QC / "mazda_log.csv")
wyb = pil[pil.wybrany].iloc[0]
naj = pil.loc[pil.macro_f1.idxmax()]
bez = pil[(pil.c == 100) & (pil.f == 100)].iloc[0]
cechy = [c for c in full.columns if c != "F" and not c.startswith("_")]
gr = Counter(W.grupa_cechy(c) for c in cechy)
K = log[log.zbior == "K"]
nazwa = dict(zip(R.KLASY, W.NAZWY_KLAS))
imin, imax = wz.mediana.idxmin(), wz.mediana.idxmax()
assert len(full) == len(mapa) and K.poprawne.sum() == len(mapa) and len(cechy) == par["liczba_cech"] == sum(gr.values())
L = dict(
    KadrC=par["c"], RoiF=par["f"], RoiK=par["k"], RoiRazem=len(mapa), RoiTrain=st["train"], RoiTest=st["test"],
    OkresMin=f"{wz.mediana[imin]:.0f}", OkresMax=f"{wz.mediana[imax]:.0f}", KlasaOkresMin=nazwa[wz.klasa[imin]], KlasaOkresMax=nazwa[wz.klasa[imax]],
    ZiarnoMin=f"{wz.rozmiar_px_granulometria.min():.0f}", ZiarnoMax=f"{wz.rozmiar_px_granulometria.max():.0f}",
    PowtorzeniaMin=pl(par["c"] / wz.mediana.max(), 0), OkresMinPo=pl(wz.mediana.min() * par["f"] / par["c"], 1),
    PilotWarianty=len(pil), PilotRoi=int(pil.roi.iloc[0]), PilotRazem=int(pil.roi.sum()), PilotNaKlase=int(pil.roi.iloc[0]) // 10,
    FWyb=pl(wyb.macro_f1, 3), FNaj=pl(naj.macro_f1, 3), NajC=int(naj.c), NajF=int(naj.f), FBez=pl(bez.macro_f1, 3),
    RoznicaPP=pl(100 * (naj.macro_f1 - wyb.macro_f1), 1), CzasRoi=pl(wyb.s_na_roi, 1),
    ObcieteProc=pl(st["obciete_proc"], 2), CechRazem=len(cechy), KolumnyFull=full.shape[1], WierszeFull=full.shape[0],
    PomocniczeFull=full.shape[1] - 1 - len(cechy),
    CechHist=gr["histogram"], CechGrad=gr["gradient"], CechRLM=gr["RLM"], CechCOM=gr["COM"], CechAR=gr["AR"], CechFal=gr["falkowe"],
    SkaleFal=gr["falkowe"] // 4, MazdaMin=f"{K.czas_s.sum() / 60:.0f}", MazdaPartie=len(K), MazdaAwarie=int((K.status != "ok").sum()),
    MazdaSek=pl(K.czas_s.sum() / len(mapa), 1),
    ZewRoi=len(mz), ZewKlasy=mz.klasa.nunique(), ZewObrazy=mz.plik_zrodlowy.nunique(), ZewNaKlase=int(mz.groupby("klasa").size().iloc[0]),
    ZewOrientacje=mz.orientacja.nunique(), ZewKadr=int(mz.kadr.iloc[0]))
tex = ["% GENEROWANE: lab10/narzedzia/liczby.py – nie edytować ręcznie"] + [f"\\def\\{k}{{{v}}}" for k, v in L.items()]
tex.append("\\def\\TabelaPilot{" + ", ".join(
    f"{r.c}/{r.f}/{pl(r.f1_LDA, 3)}/{pl(r.f1_SVM, 3)}/{pl(r.macro_f1, 3)}/{pl(r.s_na_roi, 2)}/{r.skale_falkowe}/{int(r.wybrany)}" for r in pil.itertuples()) + "}")
tex.append("\\def\\WierszePilot{" + " ".join(
    f"{r.c} & {r.f} & {pl(r.f1_LDA, 3)} & {pl(r.f1_SVM, 3)} & {pl(r.macro_f1, 3)} & {pl(r.s_na_roi, 2)} & {r.skale_falkowe} \\\\" for r in pil.itertuples()) + "}")
tex.append("\\def\\WierszeWzorce{" + " ".join(
    f"{nazwa[r.klasa]} & {r.okres_px_autokorelacja:.0f} & {r.p10:.0f}--{r.p90:.0f} & {r.rozmiar_px_granulometria:.0f} & {r.gran_p10:.0f}--{r.gran_p90:.0f} \\\\"
    for r in wz.itertuples()) + "}")
t = "\n".join(tex) + "\n"
(ROOT / "prezentacja" / "liczby.tex").write_text(t, encoding="utf-8")
(RAP / "liczby_lab10.tex").write_text(t, encoding="utf-8")

# ---- rysunki ----
shutil.copy2(QC / "wzorce.png", RYS / "wzorce.png")
for p in (ROOT / "prezentacja" / "fonts").glob("IBM*.ttf"):
    fm.fontManager.addfont(p)
plt.rcParams.update({"font.family": "IBM Plex Mono", "font.size": 18, "axes.edgecolor": "#6E6E6E"})
d = pil.sort_values("macro_f1").reset_index(drop=True)
fig, ax = plt.subplots(figsize=(9.6, 7.9), dpi=130)
for i, r in d.iterrows():
    g = fol[(fol.c == r.c) & (fol.f == r.f)].macro_f1
    ax.scatter(g, [i] * len(g), s=60, facecolor="none", edgecolor="#6E6E6E", lw=1.5, label="pojedynczy fold i model" if i == 0 else None)
    ax.scatter(r.macro_f1, i, s=330, color="#1C2F7A", marker="D" if r.wybrany else "o", zorder=3)
    ax.text(r.macro_f1, i + .2, f"{r.macro_f1:.3f}".replace(".", ","), ha="center", weight="bold", color="#2A2A2A")
ax.set_yticks(range(len(d)), [f"{r.c} → {r.f} px" + ("\nwybrany" if r.wybrany else "") for r in d.itertuples()])
ax.set_ylim(-.5, len(d) - .4)
ax.set_xlabel("macro-F1 (średnia: duży znak)")
ax.xaxis.set_major_formatter(lambda x, _: f"{x:.2f}".replace(".", ","))
ax.grid(axis="x", color="#DFDFDF")
ax.set_axisbelow(True)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.legend(loc="lower right", frameon=False, fontsize=15)
fig.tight_layout()
fig.savefig(RYS / "pilot.png")
plt.close(fig)

cz = ImageFont.truetype(str(ROOT / "prezentacja/fonts/IBMPlexMono-Bold.ttf"), 30)
bmp = lambda kod, p: Image.open(W.katalog_zbioru(kod) / p).convert("RGB").resize((150, 150), Image.NEAREST)
tr = mapa[mapa.zbior == "train"]                      # mozaika: po 1 ROI z 3 zdjęć treningowych klasy
im = Image.new("RGB", (5 * 340 + 10, 2 * 560), "white")
dr = ImageDraw.Draw(im)
for i, k in enumerate(R.KLASY):
    X, Y = 10 + i % 5 * 340, 6 + i // 5 * 560
    g = tr[tr.klasa == k].groupby("zdjecie").nth(20)
    a = R.szary(R.ZBIOR / g.plik_zrodlowy.iloc[0])
    im.paste(Image.fromarray(a).convert("RGB").resize((310, 310), Image.LANCZOS), (X, Y))
    for j, r in enumerate(g.head(2).itertuples()):
        im.paste(bmp("K", r.plik_bmp), (X + j * 160, Y + 322))
    dr.text((X + 155, Y + 480), nazwa[k], fill="#2A2A2A", font=cz, anchor="ma")
im.save(RYS / "mozaika_roi.png")

g = mz.groupby("klasa", sort=False).nth(44)           # zbiór główny (lewy) i zewnętrzny (prawy), te same klasy
im = Image.new("RGB", (960, 3 * 272), "white")
dr = ImageDraw.Draw(im)
for i, r in enumerate(g.itertuples()):
    X, Y = 5 + i % 2 * 490, i // 2 * 272
    dr.text((X + 230, Y + 1), nazwa[r.klasa], fill="#1C2F7A", font=cz, anchor="ma")
    for j, o in enumerate((bmp("K", tr[tr.klasa == r.klasa].plik_bmp.iloc[50]), bmp("Z", r.plik_bmp))):
        im.paste(o.resize((225, 225), Image.NEAREST), (X + j * 233, Y + 42))
im.save(RYS / "roi_zewn.png")
im = Image.new("RGB", (640, 964), "white")            # strona tytułowa
for i, k in enumerate(("lentils1", "rice2", "oatmeal1", "sesameseeds1", "sand1", "grass1")):
    a = R.szary(R.ZBIOR / tr[tr.klasa == k].plik_zrodlowy.iloc[20])
    im.paste(Image.fromarray(a).convert("RGB").resize((312, 312), Image.LANCZOS), (i % 2 * 326, i // 2 * 326))
im.save(RYS / "roi_tytul.png")
for n in ("wzorce.png", "pilot.png", "mozaika_roi.png", "roi_zewn.png"):
    shutil.copy2(RYS / n, RAP / "rysunki" / n)
print(t)
