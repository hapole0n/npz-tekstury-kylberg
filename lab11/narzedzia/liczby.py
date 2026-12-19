"""Liczby i rysunki do slajdów i raportu – wyłącznie z plików wyników (qc/, wynik/). Wyjście: prezentacja/liczby.tex,
../raport/liczby_lab11.tex, prezentacja/rysunki/*.png (kopie w ../raport/rysunki/lab11_*.png)."""
import json
import shutil
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager as fm
from matplotlib.colors import LinearSegmentedColormap

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
import wspolne11 as W      # noqa: E402

RYS, RAP = ROOT / "prezentacja" / "rysunki", ROOT.parent / "raport"
NAVY, AMBER, SZARY, INK = "#1C2F7A", "#E6A117", "#9A9A9A", "#2A2A2A"
js = lambda p: json.loads(p.read_text(encoding="utf-8"))
pl = lambda x, n: f"{x:.{n}f}".replace(".", "{,}")
pr = lambda x: pl(100 * x, 1)
NAZWY = dict(FISHER="Fisher", ANOVA="ANOVA", RELIEF="ReliefF", SFS="SFS", SBS="SBS", RFE="RFE", MRMR="mRMR", L1="L1", PERM="Permutacja",
             KONSENSUS="Konsensus")
METODY = list(NAZWY)


def czas(s):
    return "< 1 s" if s < 1 else f"{s:.0f} s" if s < 90 else f"{s / 60:.0f} min"


czy, par, an, sel6, zew = (js(p) for p in (W.QC / "czyszczenie.json", W.WYN / "parametry_przetwarzania.json", W.QC / "analiza.json",
                                           W.QC / "selekcja6.json", W.QC / "zewnetrzny.json"))
zap = js(W.WYN / "zapasowy_podzial_prowadzacego" / "parametry_przetwarzania.json")
pod, met, kr, wsp, gr, stab, kon, rank = (W.wczytaj(W.WYN / f"{n}.csv") for n in (
    "podzial_porownanie", "metody_podsumowanie", "krzywe_top_n", "wspolne_top10", "grupy_top10", "stabilnosc", "konsensus", "rankingi"))
wsp = wsp.set_index("metoda").loc[METODY, METODY]
met = met.set_index("metoda").loc[METODY]
assert all(sel6["zgodne_z_kontrola"].values()) and len(kon) == par["liczba_cech"]["po"]
usu = par["liczba_usunietych"]
L = dict(
    XMazda=czy["cech_przed"], XPomocnicze=len(czy["usuniete_pomocnicze"]), XBraki=len(czy["usuniete_z_brakami"]), XPrzed=par["liczba_cech"]["przed"],
    XPo=par["liczba_cech"]["po"], XStale=usu["stała"], XPrawie=usu["prawie stała"], XDuplikaty=usu["duplikat"], XKorelacja=usu["korelacja |r| > 0,9"],
    XTrainRoi=par["wiersze"]["train"], XTestRoi=par["wiersze"]["test"], XTrainZdj=par["zdjecia"]["train"], XTestZdj=par["zdjecia"]["test"],
    ZapCech=zap["liczba_cech"]["po"] if "liczba_cech" in zap else len(zap["cechy_koncowe"]), ZapWspolne=zap["zdjecia_wspolne_train_test"],
    ZewnRoi=zew["roi"], ZewnKlasy=zew["klasy"], LC=str(an["l1"]["C"]).replace(".", "{,}"), LZero=an["l1"]["zerowe_cechy"],
    KonBezAnova=an["konsensus_bez_anova_wspolne_top10"])
for kod, poczatek in (("Los", "losowo 70/30 (prow"), ("Powt", "losowo 70/30, 200"), ("Dzies", "losowo, 10"), ("Trzy", "losowo, 3"), ("Zdj", "po zdjęciach")):
    for m in ("LDA", "kNN"):
        r = pod[pod.podzial.str.startswith(poczatek) & (pod.model == m)]
        assert len(r) == 1
        L[f"P{kod}{m}"] = pr(r.accuracy.iloc[0])
for m in METODY[:-1]:
    L[f"Czas{m.replace('L1', 'LJeden')}"] = czas(met.czas_s[m])
najl = met.drop(index="KONSENSUS").srednia_acc.idxmax()
najg = met.srednia_acc.idxmin()
konf = kr[kr.ranking == "fold"]
acc = lambda m, n: konf[(konf.metoda == m) & (konf.N == n)].accuracy.iloc[0]
L.update(NajMetoda=NAZWY[najl], NajgMetoda=NAZWY[najg], **{f"{k}{n}": pr(acc(m, i)) for k, m in (("Kon", "KONSENSUS"), ("Naj", najl), ("Najg", najg))
                                                         for n, i in (("Piec", 5), ("Dziesiec", 10), ("Dwadziescia", 20))})
pelne = stab.set_index("cecha")
L.update(StabCecha=stab.cecha.iloc[0], StabRazem=int(stab.razem.iloc[0]), StabMaks=3 * 9, StabDruga=stab.cecha.iloc[1], StabDrugaRazem=int(stab.razem.iloc[1]),
         StabTrzecia=stab.cecha.iloc[2], StabTrzeciaRazem=int(stab.razem.iloc[2]), StabNigdy=int((stab.razem == 0).sum()))
suma = gr.set_index("grupa")[METODY[:-1]].sum(axis=1)
for g, k in (("histogram", "Hist"), ("gradient", "Grad"), ("RLM", "RLM"), ("COM", "COM"), ("AR", "AR"), ("falki", "Fal")):
    L[f"Gr{k}"], L[f"GrWsz{k}"], L[f"GrKon{k}"] = int(suma[g]), int(gr.set_index("grupa").wszystkie[g]), int(gr.set_index("grupa").KONSENSUS[g])
tex = ["% GENEROWANE: lab11/narzedzia/liczby.py – nie edytować ręcznie"] + [f"\\def\\{k}{{{v}}}" for k, v in L.items()]
tex.append("\\def\\WierszePodzial{" + " ".join(
    f"{r.podzial.replace(' (tyle danych co po zdjęciach)', '')} & {r.model} & {r.n_uczenie:.0f} & {pr(r.accuracy)} & {pr(r.acc_min)}--{pr(r.acc_max)} & {pr(r.macro_f1)} \\\\" for r in pod.itertuples()) + "}")
tex.append("\\def\\WierszeMetody{" + " ".join(
    f"{NAZWY[m]} & {czas(r.czas_s) if r.czas_s == r.czas_s else '--'} & {pr(acc(m, 5))} & {pr(acc(m, 10))} & {pr(acc(m, 20))} & {pl(r.wspolne_top10_miedzy_foldami, 1)} \\\\"
    for m, r in met.iterrows()) + "}")
tex.append("\\def\\WierszeKonsensus{" + " ".join(f"{r.miejsce} & \\texttt{{{r.cecha.replace('_', chr(92) + '_').replace('%', chr(92) + '%')}}} & {r.grupa} & {r.suma_miejsc} & {r.stabilnosc} \\\\"
                                                 for r in kon.head(10).itertuples()) + "}")
t = "\n".join(tex) + "\n"
(ROOT / "prezentacja" / "liczby.tex").write_text(t, encoding="utf-8")
(RAP / "liczby_lab11.tex").write_text(t, encoding="utf-8")

# ---- rysunki ----
RYS.mkdir(parents=True, exist_ok=True)
for p in (ROOT / "prezentacja" / "fonts").glob("IBM*.ttf"):
    fm.fontManager.addfont(p)
plt.rcParams.update({"font.family": "IBM Plex Mono", "font.size": 18, "axes.edgecolor": "#6E6E6E", "text.color": INK})


def czysto(ax):
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_axisbelow(True)


# 1. podział losowy a po zdjęciach
fig, ax = plt.subplots(figsize=(9.6, 8.2), dpi=130)
et = ["losowo 70/30\n(prowadzący)", "losowo 70/30\n200 razy", "losowo\n10 foldów", "losowo 3 foldy\n(tyle danych\nco po zdjęciach)", "po zdjęciach\n3 foldy"]
for j, (m, kol, zn) in enumerate((("LDA", AMBER, "s"), ("kNN", NAVY, "o"))):
    d = pod[pod.model == m].reset_index(drop=True)
    y = np.arange(len(d))[::-1] + (.17 if j == 0 else -.17)
    ax.hlines(y, 100 * d.acc_min, 100 * d.acc_max, color=kol, lw=3, alpha=.45)
    ax.scatter(100 * d.accuracy, y, s=230, color=kol, marker=zn, zorder=3, label=m)
    for a, b in zip(d.accuracy, y):
        ax.text(100 * a, b + .09, f"{100 * a:.1f}%".replace(".", ","), ha="center", va="bottom", weight="bold")
ax.set_yticks(range(len(et))[::-1], et)
ax.set_ylim(-.6, len(et) - .4)
ax.set_xlim(96.4, 100.45)
ax.set_xlabel("accuracy [%]; kreska: od najgorszego do najlepszego", fontsize=15)
ax.xaxis.set_major_formatter(lambda x, _: f"{x:.1f}".replace(".", ","))
ax.grid(axis="x", color="#DFDFDF")
ax.legend(loc="upper left", frameon=False)
czysto(ax)
fig.tight_layout()
fig.savefig(RYS / "podzial.png")

# 2. wspólne cechy w top-10
fig, ax = plt.subplots(figsize=(9.6, 8.2), dpi=130)
mapa = LinearSegmentedColormap.from_list("navy", ["#FFFFFF", NAVY])
ax.imshow(wsp.to_numpy(), cmap=mapa, vmin=0, vmax=10)
for i in range(len(METODY)):
    for j in range(len(METODY)):
        v = wsp.iloc[i, j]
        ax.text(j, i, v, ha="center", va="center", color="white" if v >= 5 else INK, weight="bold" if i != j else "normal")
ax.set_xticks(range(len(METODY)), NAZWY.values(), rotation=45, ha="right")
ax.set_yticks(range(len(METODY)), NAZWY.values())
ax.set_xticks(np.arange(-.5, len(METODY)), minor=True)
ax.set_yticks(np.arange(-.5, len(METODY)), minor=True)
ax.grid(which="minor", color="white", lw=2)
ax.tick_params(which="both", length=0)
ax.spines[:].set_visible(False)
fig.tight_layout()
fig.savefig(RYS / "wspolne.png")

# 3. stabilność: 12 cech najczęściej w top-10 (9 metod × 3 foldy)
d = stab.head(12)[::-1].reset_index(drop=True)
fig, ax = plt.subplots(figsize=(9.6, 8.2), dpi=130)
ax.barh(d.index, d.razem, color=NAVY, height=.62)
for i, r in d.iterrows():
    ax.text(r.razem + .3, i, f"{r.razem}", va="center", weight="bold")
ax.set_yticks(d.index, [f"{r.cecha} ({r.grupa})" for r in d.itertuples()], fontsize=16)
ax.set_xlim(0, 27)
ax.set_xlabel("ile razy w top-10 (maks. 27 = 9 metod × 3 foldy)", fontsize=16)
ax.grid(axis="x", color="#DFDFDF")
czysto(ax)
fig.tight_layout()
fig.savefig(RYS / "stabilnosc.png")

# 4. krzywe accuracy(N): wyróżnione konsensus i najlepsza metoda, reszta w tle
fig, ax = plt.subplots(figsize=(9.6, 8.0), dpi=130)
for m in METODY:
    k = konf[konf.metoda == m]
    if m in ("KONSENSUS", najl):
        continue
    ax.plot(k.N, 100 * k.accuracy, color=SZARY, lw=1.8, label="pozostałe metody" if m == ("ANOVA" if najl == "FISHER" else "FISHER") else None)
for m, kol, zn in ((najl, AMBER, "s"), ("KONSENSUS", NAVY, "o")):
    k = konf[konf.metoda == m]
    ax.plot(k.N, 100 * k.accuracy, color=kol, lw=4, marker=zn, ms=9, label=NAZWY[m], zorder=4)
ax.set_xlabel("N – liczba najlepszych cech z rankingu")
ax.set_ylabel("accuracy [%]")
ax.set_xticks([1, 5, 10, 15, 20])
ax.grid(color="#DFDFDF")
ax.legend(loc="lower right", frameon=False)
czysto(ax)
fig.tight_layout()
fig.savefig(RYS / "krzywe.png")
for n in ("podzial", "wspolne", "stabilnosc", "krzywe"):
    shutil.copy2(RYS / f"{n}.png", RAP / "rysunki" / f"lab11_{n}.png")
print(t)
