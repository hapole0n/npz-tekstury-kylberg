"""Rysunek qc/wzorce.png: okres wzoru i rozmiar ziarna w klasach (mediana, p10–p90)."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib import font_manager as fm

import wspolne as W

for p in (W.ROOT / "prezentacja" / "fonts").glob("IBM*.ttf"):
    fm.fontManager.addfont(p)
plt.rcParams.update({"font.family": "IBM Plex Mono", "font.size": 17, "axes.edgecolor": "#6E6E6E"})
d = pd.read_csv(W.QC / "wzorce.csv", sep=";").assign(nazwa=W.NAZWY_KLAS).sort_values("mediana")
fig, ax = plt.subplots(figsize=(9.6, 8.6), dpi=130)
y = range(len(d))
ax.hlines(y, d.p10, d.p90, color="#1C2F7A", lw=3, alpha=.45)
ax.scatter(d.mediana, y, s=170, color="#1C2F7A", zorder=3, label="okres wzoru (autokorelacja), od p10 do p90")
ax.scatter(d.rozmiar_px_granulometria, y, s=150, marker="s", color="#E8A317", edgecolor="#2A2A2A", zorder=3,
           label="rozmiar ziarna (granulometria)")
for i, (m, p9) in enumerate(zip(d.mediana, d.p90)):
    ax.text(p9 + 3, i, f"{m:.0f} px", va="center", color="#2A2A2A", weight="bold")
ax.set_yticks(list(y), d.nazwa)
ax.set_xlim(0, 215)
ax.set_xlabel("piksele na obrazie 331 × 331 px")
ax.xaxis.grid(True, color="#DFDFDF")
ax.set_axisbelow(True)
ax.spines[["top", "right", "left"]].set_visible(False)
ax.tick_params(axis="y", length=0)
ax.legend(loc="upper center", bbox_to_anchor=(0.32, 1.13), frameon=False, fontsize=16)
fig.tight_layout()
fig.savefig(W.QC / "wzorce.png")
