"""Every measurement of the README. Each part returns plain numbers for results.json."""

from __future__ import annotations

import json
import time
import warnings
from collections.abc import Callable
from pathlib import Path

import numpy as np
from sklearn.exceptions import ConvergenceWarning
from sklearn.metrics import confusion_matrix
from sklearn.preprocessing import StandardScaler

from . import data
from .models import MODELS, SEED, SIZES, build, far_answer, support_distances, support_kernel
from .splits import photo_folds, random_photos, random_regions

N_CLASSES = len(data.CLASSES)
FAR = 0.05  # a region is far from the training data when no kernel value reaches this


def _hits(model, t: data.Table, train: np.ndarray, test: np.ndarray) -> float:
    fitted = model.fit(t.x.to_numpy()[train], t.y[train])
    return float((fitted.predict(t.x.to_numpy()[test]) == t.y[test]).mean())


def _spread(values) -> dict:
    v = np.asarray(values, float)
    return {
        "mean": float(v.mean()),
        "low": float(np.percentile(v, 2.5)),
        "high": float(np.percentile(v, 97.5)),
        "min": float(v.min()),
        "n": len(v),
    }


def describe(t: data.Table) -> dict:
    """Sizes of the tables."""
    _, y, rotation = data.load_external()
    fitted = build("LDA").fit(t.x.to_numpy()[~t.test], t.y[~t.test])
    return {
        "regions": len(t),
        "features": t.x.shape[1],
        "photos": len({(c, p) for c, p in zip(t.y, t.photo, strict=True)}),
        "training": int((~t.test).sum()),
        "test": int(t.test.sum()),
        "distinct_features": len(fitted["choose"].distinct_),
        "external": len(y),
        "external_classes": sorted(int(c) for c in np.unique(y)),
        "external_rotations": len(np.unique(rotation)),
    }


def choose(candidates: list[dict]) -> dict:
    """The rule: best mean of the three training folds, then fewer features. Test results are not used."""
    return max(candidates, key=lambda c: (round(c["cv"], 6), -(c["features"] or 10_000)))


def compare(t: data.Table) -> dict:
    """Five classifiers, four numbers of features. The choice uses only the training photos."""
    x, y = t.x.to_numpy(), t.y
    train, test = np.flatnonzero(~t.test), np.flatnonzero(t.test)
    ex, ey, _ = data.load_external()
    rows = []
    for name in MODELS:
        for k in SIZES:
            folds = [_hits(build(name, k), t, a, b) for a, b in photo_folds(y, t.photo, train)]
            model = build(name, k).fit(x[train], y[train])
            rows.append(
                {
                    "model": name,
                    "features": k,
                    "cv": float(np.mean(folds)),
                    "test": float((model.predict(x[test]) == y[test]).mean()),
                    "external": float((model.predict(ex.to_numpy()) == ey).mean()),
                }
            )
    return {"candidates": rows, "chosen": choose(rows)}


def final(t: data.Table, chosen: dict) -> dict:
    """The chosen classifier on the ten photos set aside and on KSRD."""
    x, y = t.x.to_numpy(), t.y
    train, test = np.flatnonzero(~t.test), np.flatnonzero(t.test)
    model = build(chosen["model"], chosen["features"]).fit(x[train], y[train])
    right = model.predict(x[test]) == y[test]
    per_photo = np.array([right[y[test] == c].mean() for c in range(N_CLASSES)])
    rng = np.random.default_rng(SEED)
    means = [per_photo[rng.integers(0, N_CLASSES, N_CLASSES)].mean() for _ in range(10_000)]
    ex, ey, rotation = data.load_external()
    ep = model.predict(ex.to_numpy())
    seen = sorted(int(c) for c in np.unique(ey))
    return {
        "kept": [str(t.x.columns[j]) for j in model["choose"].kept_],
        "test": {
            "hits": int(right.sum()),
            "accuracy": float(right.mean()),
            "ci95_photos": [float(v) for v in np.percentile(means, (2.5, 97.5))],
            "confusion": confusion_matrix(y[test], model.predict(x[test]), labels=range(N_CLASSES)).tolist(),
        },
        "external": {
            "hits": int((ep == ey).sum()),
            "accuracy": float((ep == ey).mean()),
            "classes": seen,
            "recall": {str(c): float((ep[ey == c] == c).mean()) for c in seen},
            "by_rotation": {str(int(r)): float((ep == ey)[rotation == r].mean()) for r in np.unique(rotation)},
            "confusion": confusion_matrix(ey, ep, labels=range(N_CLASSES)).tolist(),
        },
    }


def every_photo(t: data.Table, chosen: dict) -> dict:
    """Each of the 40 photos is the unseen one once: an answer for all 1600 regions."""
    x, y = t.x.to_numpy(), t.y
    answer = np.empty(len(y), int)
    for a, b in photo_folds(y, t.photo):
        answer[b] = build(chosen["model"], chosen["features"]).fit(x[a], y[a]).predict(x[b])
    by_photo = {(c, p): (answer == y)[(y == c) & (t.photo == p)].mean() for c in range(N_CLASSES) for p in range(1, 5)}
    worst = min(by_photo, key=by_photo.get)
    return {
        "hits": int((answer == y).sum()),
        "accuracy": float((answer == y).mean()),
        "photos_without_error": int(sum(v == 1 for v in by_photo.values())),
        "worst_photo": {"class": int(worst[0]), "photo": int(worst[1]), "accuracy": float(by_photo[worst])},
        "confusion": confusion_matrix(y, answer, labels=range(N_CLASSES)).tolist(),
    }


def two_splits(t: data.Table, chosen: dict, repeats: int = 200) -> dict:
    """The same number of training regions, once drawn as whole photos and once drawn region by region."""
    out: dict = {}
    recipes = {"chosen": (chosen["model"], chosen["features"]), "kNN": ("kNN", None), "LDA": ("LDA", None)}
    for label, recipe in recipes.items():
        for photos in (3, 1):
            rng = np.random.default_rng(SEED)
            whole = [_hits(build(*recipe), t, *random_photos(t.y, t.photo, rng, photos)) for _ in range(repeats)]
            mixed = [_hits(build(*recipe), t, *random_regions(t.y, rng, 40 * photos)) for _ in range(repeats)]
            out[f"{label}, {photos} of 4 photos"] = {"by_photo": _spread(whole), "random": _spread(mixed)}
    return out


def fewer_features(t: data.Table, chosen: dict) -> list[dict]:
    """The chosen classifier with 1 to all distinct features."""
    x, y = t.x.to_numpy(), t.y
    train, test = np.flatnonzero(~t.test), np.flatnonzero(t.test)
    ex, ey, _ = data.load_external()
    rows = []
    for k in [*range(1, 21), 25, 30, 40, 50, None]:
        folds = [_hits(build(chosen["model"], k), t, a, b) for a, b in photo_folds(y, t.photo, train)]
        model = build(chosen["model"], k).fit(x[train], y[train])
        rows.append(
            {
                "features": len(model["choose"].kept_),
                "cv": float(np.mean(folds)),
                "test": float((model.predict(x[test]) == y[test]).mean()),
                "external": float((model.predict(ex.to_numpy()) == ey).mean()),
                "last_added": str(t.x.columns[model["choose"].kept_[-1]]),
            }
        )
    return rows


def kernel_reach(model, x: np.ndarray, y: np.ndarray) -> dict:
    """Largest kernel value of each region to any support vector, and what the SVM answers where it is near zero."""
    largest = support_kernel(model, x).max(axis=1)
    nearest = support_distances(model, x).min(axis=1)
    answer, far = model.predict(x), largest < FAR
    return {
        "regions": len(y),
        "far": int(far.sum()),
        "far_with_the_fixed_answer": int((answer[far] == far_answer(model)).sum()),
        "far_right": int((answer == y)[far].sum()),
        "right": int((answer == y).sum()),
        "smallest": float(largest.min()),
        "median_distance": float(np.median(nearest)),
        "by_class": {
            str(int(c)): {
                "far": int(far[y == c].sum()),
                "median_kernel": float(np.median(largest[y == c])),
                "median_distance": float(np.median(nearest[y == c])),
            }
            for c in np.unique(y)
        },
    }


def why_it_drops(t: data.Table, chosen: dict) -> dict:
    """How far KSRD lies from the training photos, and whether the features still separate its materials."""
    x, y = t.x.to_numpy(), t.y
    train, test = np.flatnonzero(~t.test), np.flatnonzero(t.test)
    ex, ey, rotation = data.load_external()
    ex = ex.to_numpy()
    recipe = (chosen["model"], chosen["features"])
    model = build(*recipe).fit(x[train], y[train])
    kept = model["choose"].kept_
    classes = np.unique(ey)

    def distance(rows: np.ndarray, labels: np.ndarray) -> dict:
        """Median over the classes of |mean - training mean| / spread inside the class in training."""
        d = []
        for c in classes:
            mine = x[train][y[train] == c][:, kept]
            d.append(np.abs(rows[labels == c][:, kept].mean(0) - mine.mean(0)) / mine.std(0))
        return {str(t.x.columns[j]): float(v) for j, v in zip(kept, np.median(d, axis=0), strict=True)}

    def direction() -> dict:
        """Signed shift of every material, in spreads inside the class. Shows what moves the same way in all six."""
        out = {}
        for j in kept:
            moves = []
            for c in classes:
                mine = x[train][y[train] == c][:, j]
                moves.append(float((ex[ey == c][:, j].mean() - mine.mean()) / mine.std()))
            out[str(t.x.columns[j])] = moves
        return out

    # KSRD scaled with its own mean and spread instead of those of the training photos (its labels are not used)
    own = build(*recipe)
    own.fit(x[train], y[train])
    moved = own["scale"].inverse_transform(StandardScaler().fit_transform(ex))
    # only the six shared classes on both sides
    six = train[np.isin(y[train], classes)]
    small = build(*recipe).fit(x[six], y[six])
    centred = StandardScaler().fit(x[six])
    moved_six = centred.inverse_transform(StandardScaler().fit_transform(ex))
    # KSRD against itself: other rotations of the same six samples
    inside = []
    for r in np.unique(rotation):
        inside.append((build(*recipe).fit(ex[rotation != r], ey[rotation != r]).predict(ex[rotation == r])
                       == ey[rotation == r]).mean())  # fmt: skip
    return {
        "distance_test": distance(x[test], y[test]),
        "distance_external": distance(ex, ey),
        "direction_external": direction(),
        "kernel": {
            "limit": FAR,
            "fixed_answer": far_answer(model),
            "test": kernel_reach(model, x[test], y[test]),
            "external": kernel_reach(model, ex, ey),
        }
        if chosen["model"] == "SVM"
        else None,
        "external_own_scale": float((own.predict(moved) == ey).mean()),
        "external_six_classes": float((small.predict(ex) == ey).mean()),
        "external_six_classes_own_scale": float((small.predict(moved_six) == ey).mean()),
        "inside_external_unseen_rotation": float(np.mean(inside)),
    }


def stretch(kylberg: np.ndarray, ksrd: np.ndarray) -> float:
    """Factor s for which contrast at distance d in KSRD is closest to contrast at d / s in Kylberg, d = 1 to 5.

    Above 1 the grains look larger in KSRD. Compared as logarithms, straight lines between the measured distances.
    """
    d = np.arange(1, len(kylberg) + 1)

    def error(s: float) -> float:
        inside = d / s <= d[-1]
        there = np.interp(d[inside] / s, np.r_[0, d], np.r_[0, kylberg])
        return float(np.mean(np.log(there / ksrd[inside]) ** 2))

    return float(min(np.arange(0.6, 1.6, 0.005), key=error))


def grain_size(t: data.Table) -> dict:
    """Is KSRD only magnified? Then a feature at distance 2d in KSRD should look like the one at d in Kylberg."""
    train = ~t.test
    ex, ey, _ = data.load_external()
    kinds = [c.split(")")[1] for c in t.x.columns if c.startswith("S(1,0)")]

    def columns(distances: tuple[int, ...]) -> list[str]:
        steps = ((1, 0), (0, 1), (1, 1), (1, -1))
        return [f"S({a * d},{b * d}){k}" for d in distances for a, b in steps for k in kinds]

    def contrast(frame, d: int = 1) -> np.ndarray:
        return (frame[f"S({d},0)Contrast"] + frame[f"S(0,{d})Contrast"]).to_numpy() / 2

    def curve(frame, rows: np.ndarray) -> np.ndarray:
        return np.array([contrast(frame, d)[rows].mean() for d in range(1, 6)])

    ratio = {
        str(int(c)): float(contrast(ex)[ey == c].mean() / contrast(t.x)[train & (t.y == c)].mean())
        for c in np.unique(ey)
    }
    best = {str(int(c)): stretch(curve(t.x, train & (t.y == c)), curve(ex, ey == c)) for c in np.unique(ey)}
    out: dict = {"contrast_ksrd_to_kylberg": ratio, "best_stretch": best}
    for name in ("LDA", "SVM"):
        model = build(name).fit(t.x[columns((1, 2))].to_numpy()[train], t.y[train])
        for label, distances in (("same distances", (1, 2)), ("doubled in KSRD", (2, 4))):
            right = model.predict(ex[columns(distances)].to_numpy()) == ey
            out[f"{name}, {label}"] = float(right.mean())
    return out


def run(target: Path, only: list[str] | None = None, say: Callable[[str], None] = print) -> dict:
    """Measure everything (or the named parts) and write results.json."""
    warnings.filterwarnings("ignore", category=ConvergenceWarning)
    out = json.loads(target.read_text(encoding="utf-8")) if target.exists() else {}
    t = data.load()
    parts: dict[str, Callable[[], object]] = {
        "data": lambda: describe(t),
        "comparison": lambda: compare(t),
        "final": lambda: final(t, out["comparison"]["chosen"]),
        "every_photo": lambda: every_photo(t, out["comparison"]["chosen"]),
        "splits": lambda: two_splits(t, out["comparison"]["chosen"]),
        "curve": lambda: fewer_features(t, out["comparison"]["chosen"]),
        "shift": lambda: why_it_drops(t, out["comparison"]["chosen"]),
        "grain_size": lambda: grain_size(t),
    }
    for name in only or parts:
        start = time.perf_counter()
        out[name] = parts[name]()
        say(f"{name}: {time.perf_counter() - start:.0f} s")
        target.write_text(json.dumps(out, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return out
