"""Relations that must hold between the columns written by MaZda, under my reading of its definitions."""

import numpy as np
import pandas as pd
import pytest

from kylbergtex import data


@pytest.fixture(scope="module", params=[data.FEATURES, data.EXTERNAL])
def raw(root, request):
    return pd.read_csv(root / request.param, sep=";")


def test_cooccurrence_identities(raw):
    """Symmetric matrices and one formula of the correlation, for every row and 20 matrices."""
    names = [c[: -len("Contrast")] for c in raw.columns if c.endswith("Contrast")]
    assert len(names) == 20
    for name in names:
        contrast, var = raw[name + "Contrast"], raw[name + "SumOfSqs"]
        assert np.allclose(raw[name + "SumVarnc"], 4 * var - contrast, rtol=1e-4)
        assert np.allclose(raw[name + "Correlat"], 1 - contrast / (2 * var), rtol=1e-4, atol=1e-5)


def test_regions_are_75_pixels_wide(raw):
    assert (raw["_Area"] == 75**2).all()
    assert (raw["_Area_S(1,0)"] == 2 * 75 * 74).all()


def test_brightness_was_levelled(raw):
    """Mean 127 and spread 40 were set for every region. Clipping at 0 and 255 makes the spread a little smaller."""
    assert raw["Mean"].between(126, 130).all()
    assert np.sqrt(raw["Variance"]).between(35.5, 40.1).all()
