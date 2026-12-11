"""Rysunki do slajdów z qc\\klasy.csv: liczebność 64 klas wg bazy (prezentacja\\rysunki\\liczebnosc.png)."""
from pathlib import Path

import matplotlib
import pandas as pd

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "prezentacja" / "rysunki"
OUT.mkdir(parents=True, exist_ok=True)
for f in ["IBMPlexMono-Regular.ttf", "IBMPlexMono-Bold.ttf"]:
    font_manager.fontManager.addfont(str(ROOT / "prezentacja" / "fonts" / f))
plt.rcParams.update({"font.family": "IBM Plex Mono", "font.size": 15})

k = pd.read_csv(ROOT / "qc" / "klasy.csv", sep=";")
kol = {"KTH-TIPS": "#E8A317", "Kylberg": "#1C2F7A", "UIUC": "#6E6E6E"}
k = k.sort_values(["zrodlo", "liczba_obrazow"], ascending=[True, False])
fig, ax = plt.subplots(figsize=(9.6, 7.4), dpi=200)
ax.bar(range(len(k)), k.liczba_obrazow, color=[kol[z] for z in k.zrodlo], width=0.85)
for z, g in k.groupby("zrodlo", sort=False):
    x = [list(k.klasa).index(c) for c in g.klasa]
    opis = f"{z}\n{len(g)} klas, {g.liczba_obrazow.sum()} obr."
    ax.text(min(x) - 0.4 if z == "KTH-TIPS" else (min(x) + max(x)) / 2, g.liczba_obrazow.max() + (70 if z == "UIUC" else 18), opis, ha="left" if z == "KTH-TIPS" else "center", va="bottom", fontsize=15,
            fontweight="bold", color=kol[z] if z != "KTH-TIPS" else "#8A5E00")
ax.set_ylim(0, 640)
ax.set_xticks([])
ax.set_xlabel("64 klasy (każdy słupek = jedna klasa)")
ax.set_ylabel("liczba obrazów w klasie")
ax.axhline(80, color="#8A2B0E", lw=1.5, ls="--")
ax.text(len(k) - 0.5, 74, "≈80: minimum na klasę", ha="right", va="top", color="#8A2B0E", fontsize=13)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(OUT / "liczebnosc.png", facecolor="white")
print("ok")
