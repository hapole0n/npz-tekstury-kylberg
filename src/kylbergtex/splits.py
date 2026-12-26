"""Ways of dividing the regions into training and test."""

from __future__ import annotations

from collections.abc import Iterator

import numpy as np

Split = tuple[np.ndarray, np.ndarray]


def photo_folds(y: np.ndarray, photo: np.ndarray, rows: np.ndarray | None = None) -> Iterator[Split]:
    """Every fold leaves out one whole photo of every class. ``rows`` limits the regions that take part."""
    rows = np.arange(len(y)) if rows is None else np.asarray(rows)
    fold = np.empty(len(rows), int)
    for c in np.unique(y[rows]):
        mine = y[rows] == c
        fold[mine] = np.unique(photo[rows][mine], return_inverse=True)[1]
    for f in range(fold.max() + 1):
        yield rows[fold != f], rows[fold == f]


def random_photos(y: np.ndarray, photo: np.ndarray, rng: np.random.Generator, train_photos: int = 3) -> Split:
    """Whole photos drawn at random: ``train_photos`` of every class for training, the others for the test."""
    train = np.zeros(len(y), bool)
    for c in np.unique(y):
        chosen = rng.choice(np.unique(photo[y == c]), train_photos, replace=False)
        train |= (y == c) & np.isin(photo, chosen)
    return np.flatnonzero(train), np.flatnonzero(~train)


def random_regions(y: np.ndarray, rng: np.random.Generator, per_class: int = 120) -> Split:
    """Regions drawn at random, so that parts of one photo land on both sides."""
    train = np.zeros(len(y), bool)
    for c in np.unique(y):
        train[rng.choice(np.flatnonzero(y == c), per_class, replace=False)] = True
    return np.flatnonzero(train), np.flatnonzero(~train)
