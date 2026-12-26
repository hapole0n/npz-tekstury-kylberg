"""Drawings of the ten materials.

The photos of Kylberg and KSRD come without a licence that allows copying, so the films show these drawings instead.
Nothing here was given to a classifier.
"""

from __future__ import annotations

from functools import lru_cache

import cv2
import numpy as np

UP = 3  # drawn larger, then reduced


def _noise(rng: np.random.Generator, h: int, w: int, size: float) -> np.ndarray:
    a = cv2.GaussianBlur(rng.normal(0, 1, (h, w)).astype(np.float32), (0, 0), size)
    return a / a.std()


def _blob(rng: np.random.Generator, kind: str, long: float, wide: float) -> np.ndarray:
    """Outline of one grain around the origin."""
    t = np.linspace(0, 2 * np.pi, 40, endpoint=False)
    x, y = np.cos(t) * long, np.sin(t) * wide
    if kind == "drop":
        y = y * (1 - 0.45 * np.cos(t))
    elif kind == "flake":
        r = 1 + sum(rng.normal(0, 0.09) * np.cos(k * t + rng.uniform(0, 6)) for k in range(2, 6))
        x, y = x * r, y * r
    elif kind == "lump":
        n = int(rng.integers(5, 8))
        a = np.sort(rng.uniform(0, 2 * np.pi, n))
        r = rng.uniform(0.75, 1.1, n)
        return np.column_stack([np.cos(a) * long * r, np.sin(a) * wide * r])
    return np.column_stack([x, y])


def _grains(rng, h, w, kind, long, wide, colours, back, cover=3.2, gloss=0.5):
    """Grains thrown on top of each other: shadow, body with light from the upper left, a bright spot."""
    im = np.full((h, w, 3), back, np.float32)
    n = int(cover * h * w / (np.pi * long * wide))
    colours = np.array(colours, float)
    for i in range(n):
        size = rng.uniform(0.88, 1.12)
        shape = _blob(rng, kind, long * size, wide * size)
        a = rng.uniform(0, 2 * np.pi)
        turn = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        centre = np.array([rng.uniform(-long, w + long), rng.uniform(-long, h + long)])
        depth = 0.55 + 0.45 * min(1.0, 1.6 * i / n)
        colour = (colours[rng.integers(len(colours))] + rng.normal(0, 7)) * depth
        body = shape @ turn.T
        for k, scale, move in ((0.42, 1.08, 0.13), (0.72, 1.0, 0.0), (0.95, 0.84, -0.07), (1.06, 0.6, -0.14)):
            points = np.round(body * scale + centre + move * wide).astype(np.int32)
            cv2.fillPoly(im, [points], tuple(float(v) for v in np.clip(colour * k, 0, 255)), cv2.LINE_AA)
        if gloss:
            spot = np.round(body * 0.2 + centre - 0.34 * wide).astype(np.int32)
            light = colour * (1 - gloss) + 255 * gloss * depth
            cv2.fillPoly(im, [spot], tuple(float(v) for v in np.clip(light, 0, 255)), cv2.LINE_AA)
    return im


def _sand(rng, h, w):
    im = np.full((h, w, 3), (206, 176, 128), np.float32)
    im += (_noise(rng, h, w, 2.2) * 26 + _noise(rng, h, w, 14) * 9)[..., None]
    for _ in range(h * w // 260):
        c = int(rng.uniform(0, w)), int(rng.uniform(0, h))
        tone = float(rng.choice([70, 110, 235, 250], p=[0.2, 0.25, 0.35, 0.2]))
        cv2.circle(im, c, int(rng.integers(1, 4)), (tone, tone * 0.9, tone * 0.72), -1, cv2.LINE_AA)
    return im


def _grass(rng, h, w):
    im = np.full((h, w, 3), (28, 48, 18), np.float32)
    n = h * w // 420
    for i in range(n):
        x, y = rng.uniform(0, w), rng.uniform(0, h * 1.2)
        a, length = rng.normal(-np.pi / 2, 0.55), rng.uniform(0.25, 0.6) * h
        bend = rng.normal(0, 0.5)
        t = np.linspace(0, 1, 14)
        line = np.column_stack([x + length * t * np.cos(a + bend * t), y + length * t * np.sin(a + bend * t)])
        k = 0.45 + 0.6 * i / n
        base = np.array([(96, 148, 44), (124, 170, 60), (74, 120, 36), (164, 176, 88)][rng.integers(4)], float) * k
        width = int(rng.integers(4, 9))
        points = np.round(line).astype(np.int32)
        cv2.polylines(im, [points + 2], False, tuple(base * 0.45), width, cv2.LINE_AA)
        cv2.polylines(im, [points], False, tuple(base), width, cv2.LINE_AA)
        cv2.polylines(im, [points - 1], False, tuple(np.clip(base * 1.3, 0, 255)), 1, cv2.LINE_AA)
    return im


def _granite(rng, h, w):
    im = np.full((h, w, 3), (172, 166, 162), np.float32)
    for size, limit, colour in (
        (9, 0.7, (208, 184, 172)),
        (7, 0.8, (226, 224, 220)),
        (6, 1.0, (112, 110, 112)),
        (4, 1.25, (38, 38, 42)),
    ):
        im[_noise(rng, h, w, size) > limit] = colour
    im = cv2.GaussianBlur(im, (0, 0), 1.2)
    return im + (_noise(rng, h, w, 1.5) * 9)[..., None]


@lru_cache(maxsize=64)
def material(number: int, w: int, h: int, seed: int = 0) -> np.ndarray:
    """Drawing number 0 to 9 (the order of the classes) as an RGB array of h x w pixels."""
    rng = np.random.default_rng(1000 * seed + number)
    hh, ww = h * UP, w * UP
    u = 140 * UP / 100  # a grain has the same size in every picture
    if number == 0:
        im = _grains(rng, hh, ww, "round", 13 * u, 12 * u, [(204, 92, 48), (216, 108, 58), (190, 78, 40)], (70, 26, 12))
    elif number == 1:
        im = _grains(
            rng, hh, ww, "drop", 12 * u, 6 * u, [(126, 74, 38), (146, 88, 46), (108, 60, 30)], (36, 18, 10), gloss=0.65
        )
    elif number == 2:
        im = _grains(
            rng,
            hh,
            ww,
            "flake",
            14 * u,
            11 * u,
            [(222, 200, 160), (232, 212, 176), (206, 182, 140)],
            (120, 96, 62),
            gloss=0,
        )
    elif number == 3:
        im = _grains(
            rng, hh, ww, "lump", 11 * u, 10 * u, [(244, 244, 246), (232, 234, 240)], (140, 146, 160), cover=5, gloss=0.9
        )
    elif number == 4:
        im = _grains(rng, hh, ww, "round", 19 * u, 5 * u, [(240, 236, 222), (230, 224, 206)], (120, 112, 92))
    elif number == 5:
        im = _grains(rng, hh, ww, "round", 15 * u, 8 * u, [(242, 234, 212), (228, 218, 190)], (118, 104, 78))
    elif number == 6:
        im = _grains(
            rng, hh, ww, "drop", 9 * u, 5.5 * u, [(238, 218, 172), (226, 202, 150), (244, 228, 190)], (112, 84, 46)
        )
    else:
        im = {7: _sand, 8: _grass, 9: _granite}[number](rng, hh, ww)
    return cv2.resize(np.clip(im, 0, 255).astype(np.uint8), (w, h), interpolation=cv2.INTER_AREA)


if __name__ == "__main__":
    import sys

    from PIL import Image

    rows = [np.hstack([material(i + k, 184, 140) for i in range(5)]) for k in (0, 5)]
    Image.fromarray(np.vstack(rows)).save(sys.argv[1])
