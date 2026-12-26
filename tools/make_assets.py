"""Builds every picture of the README from the tables and results.json.

    pip install -e ".[notebook]"
    python tools/make_assets.py              # everything
    python tools/make_assets.py banner       # one picture
    python tools/make_assets.py --films out  # the moving pictures also as mp4 (needs ffmpeg)

The drawing kit in tools/style draws windows of a 1995 desktop without antialiasing.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from subprocess import PIPE

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools" / "style")]

import cv2  # noqa: E402
import numpy as np  # noqa: E402
from materials import material  # noqa: E402
from okna import BLACK, NAVY, RED, Box, Screen, font  # noqa: E402
from ostre import Ostry  # noqa: E402
from PIL import Image  # noqa: E402
from wykres import GOLD, GRAY, TEAL, okno, plt  # noqa: E402
from wykres import NAVY as NAVY_HEX  # noqa: E402
from wykres import RED as RED_HEX  # noqa: E402

from kylbergtex import data  # noqa: E402
from kylbergtex.models import build, support_kernel  # noqa: E402

OUT = ROOT / "docs" / "assets"
NAMES = data.CLASSES
SHORT = ("lentils", "linseed", "oatmeal", "sugar", "rice", "arborio", "sesame", "sand", "grass", "granite")
COLOURS = ("#c8502a", "#7a4a22", "#d9a441", "#5b8fd6", "#8a8a8a", "#3f3f8f", "#b07a10", "#e0b070", "#3c9a3c", "#7a3b96")
DARK_GREEN = (0, 112, 56)
FILMS: list[Path] = []  # folder for full films in mp4, set by --films


def results() -> dict:
    """Numbers measured by ``kylbergtex experiments``."""
    return json.loads((ROOT / "results.json").read_text(encoding="utf-8"))


def percent(v: float, digits: int = 1) -> str:
    return f"{100 * v + 1e-9:.{digits}f}%"


def smooth(t: float) -> float:
    """Slow start and slow end."""
    t = min(max(t, 0.0), 1.0)
    return t * t * (3 - 2 * t)


# films ---------------------------------------------------------------------------------------------------------------
def mp4(shots: list[Image.Image], ms: list[int], path: Path, fps: int = 25) -> None:
    """The same film as H.264."""
    w, h = (v // 2 * 2 for v in shots[0].size)
    size = ["-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}", "-r", str(fps), "-i", "-"]
    how = ["-an", "-c:v", "libx264", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart"]
    run = subprocess.Popen(["ffmpeg", "-v", "error", "-y", *size, *how, "-map_metadata", "-1", path], stdin=PIPE)
    end = sent = 0
    for im, d in zip(shots, ms, strict=True):
        end += d
        raw = im.crop((0, 0, w, h)).tobytes()
        while sent * 1000 / fps < end:
            run.stdin.write(raw)
            sent += 1
    run.stdin.close()
    if run.wait():
        raise RuntimeError(f"ffmpeg could not write {path}")


def save_webp(shots: list[np.ndarray], name: str, ms: list[int], quality: int = 82) -> None:
    """Animated WebP in full colour, and mp4 when --films was given."""
    ims = [Image.fromarray(s) for s in shots]
    path = OUT / f"{name}.webp"
    more = {"quality": quality, "method": 4, "kmax": 40, "sharp_yuv": True}
    ims[0].save(path, save_all=True, append_images=ims[1:], duration=ms, loop=0, **more)
    for folder in FILMS:
        mp4(ims, ms, folder / f"{name}.mp4")
    print(name, len(ims), "frames,", round(sum(ms) / 1000, 1), "s,", round(path.stat().st_size / 1e6, 2), "MB")


# banner --------------------------------------------------------------------------------------------------------------
def turned(front: np.ndarray, back: np.ndarray, t: float) -> np.ndarray:
    """A tile that turns around its vertical axis: front at t = 0, back at t = 1."""
    h, w = front.shape[:2]
    c = np.cos(np.pi * t)
    side = front if c >= 0 else back
    wide = max(2, round(w * abs(c)))
    out = np.full_like(front, 0)
    out[:] = (192, 192, 192)
    x = (w - wide) // 2
    small = cv2.resize(side, (wide, h), interpolation=cv2.INTER_AREA).astype(float)
    out[:, x : x + wide] = np.clip(small * (0.55 + 0.45 * abs(c)), 0, 255).astype(np.uint8)
    return out


def framed(im: np.ndarray, colour: tuple[int, int, int], width: int = 6) -> np.ndarray:
    a = im.copy()
    a[:width], a[-width:], a[:, :width], a[:, -width:] = colour, colour, colour, colour
    return a


def name_window(s: Screen, lines: list[str], facts, status) -> None:
    """The window with the name, the same layout in all my repositories."""
    c = s.window(10, 10, 274, 236, "npz-tekstury-kylberg", "texture", menu=["File", "View", "Help"], status=status)
    s.text(c.x + 10, c.y + 4, "Ten textures", "h1s", NAVY)
    s.lines(c.x + 11, c.y + 4 + int(font("h1s").size) + 12, lines, "lead", step=19)
    y = c.b - 20 * len(facts) - 2
    for i, (icon, text) in enumerate(facts):
        s.icon(icon, c.x + 11, y + i * 20, 16)
        s.text(c.x + 34, y + 2 + i * 20, text, "ui")


def _scenes(r: dict) -> list[dict]:
    """Two scenes with the measured answers: photos set aside, then the second dataset."""
    scenes = []
    for part, title, note in (
        ("test", "Kylberg, photos not used in training", "same dataset"),
        ("external", "KSRD, the same kinds of material", "another dataset"),
    ):
        block = r["final"][part]
        tiles = []
        for c, row in enumerate(block["confusion"]):
            if sum(row):
                best = int(np.argmax(row))
                tiles.append({"c": c, "best": best, "n": row[best], "right": row[c], "all": sum(row)})
        total = sum(t["all"] for t in tiles)
        status = [f"{block['hits']} of {total} right", percent(block["accuracy"]), note]
        scenes.append({"title": title, "tiles": tiles, "status": status})
    return scenes


def banner() -> None:
    """Drawn tiles turn over and show the answer that the classifier gave most often."""
    r = results()
    test, ext = r["final"]["test"], r["final"]["external"]
    base = Ostry(840, 280)
    lines = ["A classifier that names them", "on new photos, and fails on", "another dataset."]
    facts = [
        ("camera_photo", f"new photos: {percent(test['accuracy'])} right"),
        ("warning", f"second dataset: {percent(ext['accuracy'])} right"),
        ("info", "drawings, the photos have no licence"),
    ]
    name_window(base, lines, facts, ["Scientific Team Project", "2026"])
    shots, ms = [], []

    def frame(scene: dict, turn: list[float]) -> np.ndarray:
        s = base.copy()
        done = all(t >= 1 for t in turn)
        status = scene["status"] if done else ["frame: the most frequent answer", scene["status"][2]]
        c = s.window(292, 10, 538, 236, scene["title"], "texture", status=status)
        tiles = scene["tiles"]
        cols = 5 if len(tiles) == 10 else 3
        tw, th = 92, 70
        cell = (c.w - 6) // cols
        for i, (tile, t) in enumerate(zip(tiles, turn, strict=True)):
            x, y = c.x + 4 + i % cols * cell, c.y + 4 + i // cols * 95
            if cols == 5:
                x += (cell - tw) // 2 - 1
            ok = tile["best"] == tile["c"]
            colour = DARK_GREEN if ok else RED
            front = material(tile["c"], 2 * tw, 2 * th, 0)
            back = framed(material(tile["best"], 2 * tw, 2 * th, 0 if ok else 1), colour)
            b = Box(x, y, tw, th)
            s.rect(Box(b.x - 1, b.y - 1, b.w + 2, b.h + 2), BLACK)
            s.foto(b, Image.fromarray(turned(front, back, smooth(t))))
            shown = t >= 0.5
            if cols == 5:
                text = f"{SHORT[tile['c']]} {tile['right']}/{tile['all']}" if shown else SHORT[tile["c"]]
                s.text(x + tw // 2, y + th + 3, text, "uib" if shown else "ui", colour if shown else BLACK, anchor="ma")
            else:
                s.text(x, y + th + 3, NAMES[tile["c"]], "uib")
                if shown:
                    s.text(x + tw + 5, y + 6, "answer:", "small")
                    s.text(x + tw + 5, y + 20, SHORT[tile["best"]], "uib", colour)
                    s.text(x + tw + 5, y + 38, f"{tile['n']} of {tile['all']}", "ui")
        s.taskbar([("texture", "npz-tekstury"), ("camera_photo", "answers")], "26.12.2026", active=1)
        return s.gotowa()

    for scene in _scenes(r):
        n = len(scene["tiles"])
        shots.append(frame(scene, [0.0] * n))
        ms.append(1300)
        slow = 0.32 if n == 10 else 0.75  # share of a turn between two neighbours
        steps = 7
        last = round((1 + slow * (n - 1)) * steps)
        for k in range(1, last + 1):
            shots.append(frame(scene, [min(max(k / steps - slow * i, 0.0), 1.0) for i in range(n)]))
            ms.append(70)
        shots.append(frame(scene, [1.0] * n))
        ms.append(3200 if n == 10 else 4500)
    save_webp(shots, "banner", ms)


# the map -------------------------------------------------------------------------------------------------------------
def map_film() -> None:
    """Two axes that separate the training photos best, then the test photos, then KSRD."""
    from sklearn.discriminant_analysis import LinearDiscriminantAnalysis

    r = results()
    t = data.load()
    ex, ey, _ = data.load_external()
    x, train = t.x.to_numpy(), ~t.test
    chosen = r["comparison"]["chosen"]
    model = build(chosen["model"], chosen["features"]).fit(x[train], t.y[train])
    inner = model[:-1]
    axes = LinearDiscriminantAnalysis(n_components=2).fit(inner.transform(x[train]), t.y[train])
    a, b = axes.transform(inner.transform(x[train])), axes.transform(inner.transform(x[t.test]))
    e = axes.transform(inner.transform(ex.to_numpy()))
    seen = np.unique(ey)
    centre = np.array([a[t.y[train] == c].mean(0) for c in range(10)])
    both = np.vstack([a, b, e])
    low, high = both.min(0) - 1, both.max(0) + 1
    right_b, right_e = model.predict(x[t.test]) == t.y[t.test], model.predict(ex.to_numpy()) == ey
    status = ["circle: right answer, cross: wrong answer", f"{chosen['model']}, {len(r['final']['kept'])} features"]
    shots, ms = [], []

    def frame(title: str, points=None, labels=None, right=None, share: float = 1.0, arrows: float = 0.0) -> None:
        fig, ax = plt.subplots(figsize=(8.2, 4.5))
        ax.set_xlim(low[0], high[0])
        ax.set_ylim(low[1], high[1])
        for c in range(10):
            mine = a[t.y[train] == c]
            ax.scatter(*mine.T, s=14, color=COLOURS[c], alpha=0.22 if points is not None else 0.8, lw=0)
        if points is not None:
            start = centre[labels]
            now = start + (points - start) * share
            for ok in (True, False):
                m = right == ok
                ax.scatter(*now[m].T, s=20, c=[COLOURS[i] for i in labels[m]], marker="o" if ok else "X",
                           edgecolors="black" if ok else RED_HEX, linewidths=0.4 if ok else 0.7)  # fmt: skip
        for c in range(10):
            ax.annotate(NAMES[c], centre[c], fontsize=9.5, weight="bold", ha="center", va="center",
                        bbox={"boxstyle": "square,pad=0.15", "fc": "white", "ec": COLOURS[c]})  # fmt: skip
        if arrows:
            for c in seen:
                end = centre[c] + (points[labels == c].mean(0) - centre[c]) * share
                if np.linalg.norm(end - centre[c]) > 1:
                    ax.annotate("", end, centre[c], arrowprops={"arrowstyle": "->", "color": "black", "lw": 1.6})
        ax.set_title(title)
        ax.set_xlabel("first axis of the discriminant analysis")
        ax.set_ylabel("second axis")
        shots.append(_in_window(fig, "map.plt", "scope", status, 1240))

    test, ext = r["final"]["test"], r["final"]["external"]
    frame("1200 training regions, 30 photos")
    ms.append(2200)
    for k in range(1, 9):
        frame("400 regions from the 10 photos set aside", b, t.y[t.test], right_b, smooth(k / 8))
        ms.append(80)
    frame(f"400 regions from the 10 photos set aside: {percent(test['accuracy'])} right", b, t.y[t.test], right_b)
    ms.append(2600)
    for k in range(1, 15):
        frame("540 regions of KSRD, six of the materials", e, ey, right_e, smooth(k / 14), 1)
        ms.append(80)
    frame(f"540 regions of KSRD, six of the materials: {percent(ext['accuracy'])} right", e, ey, right_e, 1, 1)
    ms.append(4200)
    save_webp(shots, "map", ms, 80)


def _in_window(fig, title: str, icon: str, status: list[str], width: int) -> np.ndarray:
    path = OUT / "_frame.png"
    okno(fig, path, title, icon, status=status, szer=width)
    with Image.open(path) as im:
        a = np.asarray(im.convert("RGB"))
    path.unlink()
    return a


# features drop out ---------------------------------------------------------------------------------------------------
def selection_film() -> None:
    """From all distinct features to one: what the training folds see and what the two tests say."""
    r = results()
    rows = sorted(r["curve"], key=lambda v: -v["features"])
    at = [v["features"] for v in rows]
    lines = (
        ("cv", "training photos, one left out", NAVY_HEX),
        ("test", "photos set aside", TEAL),
        ("external", "KSRD", RED_HEX),
    )
    shots, ms = [], []
    for i in range(1, len(rows) + 1):
        fig, ax = plt.subplots(figsize=(8.2, 3.9))
        for key, label, colour in lines:
            ax.plot(at[:i], [100 * v[key] for v in rows[:i]], color=colour, marker="o", ms=4, label=label)
            now = rows[i - 1][key]
            ax.annotate(percent(now), (at[i - 1], 100 * now), xytext=(7, -3 if key != "cv" else 8),
                        textcoords="offset points", color=colour, weight="bold")  # fmt: skip
        ax.axhline(10, color=GRAY, lw=1, ls=":")
        ax.set_xscale("log")
        ax.set_xlim(75, 0.75)
        ax.set_ylim(0, 108)
        ax.set_xticks([64, 40, 20, 10, 5, 3, 2, 1], ["64", "40", "20", "10", "5", "3", "2", "1"])
        ax.minorticks_off()
        ax.set_xlabel("features left (logarithmic scale)")
        ax.set_ylabel("right answers, %")
        n = at[i - 1]
        ax.set_title(
            f"{n} feature{'s' if n > 1 else ''} left"
            + (f", weakest: {rows[i - 1]['last_added']}" if n > 1 else f": {rows[i - 1]['last_added']}")
        )
        ax.legend(loc="center left", bbox_to_anchor=(0.01, 0.62))
        shots.append(_in_window(fig, "features.xls", "chart", ["dotted line: ten classes named at random"], 1240))
        ms.append(1500 if i == 1 else 420)
    ms[-1] = 3500
    save_webp(shots, "selection", ms, 80)


# still pictures ------------------------------------------------------------------------------------------------------
def confusion() -> None:
    r = results()
    fig, axes = plt.subplots(1, 2, figsize=(10.4, 4.9), gridspec_kw={"width_ratios": [10, 10]})
    for ax, part, title in zip(
        axes, ("test", "external"), ("Photos set aside, 400 regions", "KSRD, 540 regions of six materials"), strict=True
    ):
        m = np.array(r["final"][part]["confusion"], float)
        share = m / np.maximum(m.sum(1, keepdims=True), 1)
        for i in range(10):
            for j in range(10):
                ok = i == j
                rgb = np.array((0, 112, 56) if ok else (208, 32, 32)) / 255
                empty = not m[i].sum()
                face = (0.93, 0.93, 0.93) if empty else tuple(1 - share[i, j] * (1 - rgb))
                ax.add_patch(plt.Rectangle((j - 0.5, i - 0.5), 1, 1, fc=face, ec="#c8c8c8", lw=0.6))
                if m[i, j]:
                    colour = "white" if share[i, j] > 0.45 else "black"
                    ax.text(j, i, f"{m[i, j]:.0f}", ha="center", va="center", fontsize=9.5, color=colour)
        ax.set_xlim(-0.5, 9.5)
        ax.set_ylim(9.5, -0.5)
        ax.set_xticks(range(10), SHORT, rotation=45, ha="right")
        ax.set_yticks(range(10), SHORT)
        ax.grid(False)
        ax.set_title(title)
        ax.set_xlabel("answer")
    axes[0].set_ylabel("material")
    test, ext = r["final"]["test"], r["final"]["external"]
    status = [f"left: {test['hits']} of 400", f"right: {ext['hits']} of 540", "grey rows: not in KSRD"]
    okno(fig, OUT / "confusion.png", "answers.xls", "chart", status=status)


def splits() -> None:
    r = results()["splits"]
    rows = [(k, v) for k, v in r.items()]
    fig, ax = plt.subplots(figsize=(8.2, 3.9))
    for i, (_, v) in enumerate(rows):
        for kind, dy, colour in (("random", -0.16, GOLD), ("by_photo", 0.16, NAVY_HEX)):
            s = v[kind]
            ax.plot(
                [100 * s["low"], 100 * s["high"]], [i + dy] * 2, color=colour, lw=7, alpha=0.45, solid_capstyle="butt"
            )
            ax.plot(100 * s["mean"], i + dy, "o", color=colour, ms=8, mec="black", mew=0.6)
            ax.text(100 * s["low"] - 0.25, i + dy, percent(s["mean"]), ha="right", va="center", fontsize=9)
    labels = [
        k.replace("chosen", results()["comparison"]["chosen"]["model"] + " (chosen)").replace(" of 4", "")
        for k, _ in rows
    ]
    labels = [s.replace("1 photos", "training: 1 photo").replace("3 photos", "training: 3 photos") for s in labels]
    ax.set_yticks(range(len(rows)), labels)
    ax.invert_yaxis()
    ax.set_xlabel("right answers on Kylberg regions not used in training, %")
    ax.plot([], [], color=GOLD, lw=7, label="regions drawn at random")
    ax.plot([], [], color=NAVY_HEX, lw=7, label="whole photos drawn")
    ax.legend(loc="upper center", bbox_to_anchor=(0.4, 1.16), ncols=2, frameon=False)
    ax.set_xlim(92, 100.6)
    status = ["dot: mean of 200 draws, bar: 95% of the draws", "equal numbers of training regions in each pair"]
    okno(fig, OUT / "splits.png", "splits.xls", "chart", status=status)


def shift() -> None:
    r = results()["shift"]
    names = sorted(r["distance_external"], key=lambda n: r["distance_external"][n])
    fig, ax = plt.subplots(figsize=(8.2, 0.34 * len(names) + 1.5))
    y = np.arange(len(names))
    ax.barh(y + 0.2, [r["distance_external"][n] for n in names], 0.38, color=RED_HEX, label="KSRD")
    ax.barh(y - 0.2, [r["distance_test"][n] for n in names], 0.38, color=TEAL, label="photos set aside")
    ax.set_yticks(y, names)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel(
        "distance of the class mean from the training photos, in spreads inside the class (median of six classes)"
    )
    ax.legend(loc="lower right")
    okno(fig, OUT / "shift.png", "shift.xls", "chart", status=["the features of the chosen classifier"])


def kernel() -> None:
    """How close each region is to the training data, and what the SVM answers there."""
    r = results()
    reach, chosen = r["shift"]["kernel"], r["comparison"]["chosen"]
    t = data.load()
    ex, ey, _ = data.load_external()
    x, ex = t.x.to_numpy(), ex.to_numpy()
    model = build(chosen["model"], chosen["features"]).fit(x[~t.test], t.y[~t.test])
    fixed = reach["fixed_answer"]
    order = sorted(np.unique(ey), key=lambda c: -reach["external"]["by_class"][str(c)]["median_kernel"])
    rows = [("photos set aside", x[t.test], t.y[t.test])]
    rows += [(f"KSRD {NAMES[c]}", ex[ey == c], ey[ey == c]) for c in order]
    rng = np.random.default_rng(0)
    fig, ax = plt.subplots(figsize=(8.2, 4.3))
    ax.axvspan(1e-18, reach["limit"], color="#fbe3e3", lw=0)
    for i, (_, rows_x, y) in enumerate(rows):
        value, answer = support_kernel(model, rows_x).max(1), model.predict(rows_x)
        dy = i + rng.uniform(-0.27, 0.27, len(y))
        for says in (False, True):
            for ok in (True, False):
                m = ((answer == fixed) == says) & ((answer == y) == ok)
                ax.scatter(value[m], dy[m], s=22 if ok else 26, marker="o" if ok else "X", lw=0.3, ec="white",
                           color=RED_HEX if says else TEAL)  # fmt: skip
        ax.text(3, i, f"{(answer == fixed).sum()} of {len(y)}", va="center", fontsize=11, color=RED_HEX, weight="bold")
    ax.axhline(0.5, color="black", lw=0.8)
    ax.text(3, -0.72, f'"{NAMES[fixed]}"', va="center", fontsize=11, color=RED_HEX, weight="bold")
    far = reach["external"]
    ax.text(
        3e-18, -0.72, f'no training data near: {far["far"]} regions, all "{NAMES[fixed]}"', va="center", fontsize=11
    )
    ax.set_xscale("log")
    ax.set_xlim(1e-18, 1.5)
    ax.set_ylim(len(rows) - 0.5, -1.1)
    ax.set_xticks([1e-16, 1e-12, 1e-8, 1e-4, 1])
    ax.set_yticks(range(len(rows)), [name for name, _, _ in rows], fontsize=11)
    ax.grid(axis="y", visible=False)
    ax.set_xlabel("largest kernel value to any support vector (1: the same as a training region, 0: nothing like it)")
    status = [f"red: the answer is {NAMES[fixed]}", "circle: right, cross: wrong", f"pink: below {reach['limit']}"]
    okno(fig, OUT / "kernel.png", "kernel.xls", "chart", status=status)


def maps() -> None:
    """Local contrast on three photos in the public domain (CC0), shipped with scikit-image."""
    from skimage import data as photos

    from kylbergtex.features import extract
    from kylbergtex.texture_map import contrast_map

    fig, axes = plt.subplots(2, 3, figsize=(8.2, 5.9))
    for column, name in enumerate(("grass", "gravel", "brick")):
        gray = getattr(photos, name)()
        axes[0, column].imshow(gray, cmap="gray", vmin=0, vmax=255)
        axes[0, column].set_title(name)
        axes[1, column].imshow(np.log(contrast_map(gray, 15) + 0.5), cmap="viridis")
        axes[1, column].set_title(f"S(1,0)Contrast = {extract(gray)['S(1,0)Contrast']:.1f}", fontsize=10)
        for ax in axes[:, column]:
            ax.set_xticks([])
            ax.set_yticks([])
            ax.grid(False)
    axes[0, 0].set_ylabel("photo")
    axes[1, 0].set_ylabel("local contrast")
    status = ["photos: CC0, from scikit-image", "bright: rough, dark: smooth"]
    shot = _in_window(fig, "maps.bmp", "texture", status, 1640)
    Image.fromarray(shot).save(OUT / "feature_maps.webp", quality=85)


PICTURES = {
    "banner": banner,
    "map": map_film,
    "selection": selection_film,
    "confusion": confusion,
    "splits": splits,
    "shift": shift,
    "kernel": kernel,
    "maps": maps,
}


def main(argv: list[str]) -> None:
    if "--films" in argv:
        i = argv.index("--films")
        FILMS.append(Path(argv[i + 1]).resolve())
        FILMS[0].mkdir(parents=True, exist_ok=True)
        del argv[i : i + 2]
    OUT.mkdir(parents=True, exist_ok=True)
    for name in argv or PICTURES:
        PICTURES[name]()


if __name__ == "__main__":
    main(sys.argv[1:])
