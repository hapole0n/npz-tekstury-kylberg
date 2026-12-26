"""Shared data. The tables are read once per session."""

import json

import numpy as np
import pytest

from kylbergtex import data


@pytest.fixture(scope="session")
def root():
    return data.find_root()


@pytest.fixture(scope="session")
def table(root):
    return data.load(root)


@pytest.fixture(scope="session")
def results(root):
    return json.loads((root / "results.json").read_text(encoding="utf-8"))


@pytest.fixture(scope="session")
def noise():
    """A smooth random picture, 8 bits."""
    rng = np.random.default_rng(7)
    a = rng.normal(size=(96, 96))
    for axis in (0, 1):
        a = sum(np.roll(a, k, axis) for k in range(4))
    a = (a - a.min()) / (a.max() - a.min())
    return (a * 255).astype(np.uint8)
