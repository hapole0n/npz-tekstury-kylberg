"""No photo on both sides, no test row in any decision."""

import numpy as np
import pytest

from kylbergtex import data
from kylbergtex.models import FeatureChoice, build
from kylbergtex.splits import photo_folds, random_photos, random_regions


def _photos(table, rows):
    return set(zip(table.y[rows], table.photo[rows], strict=True))


def test_table(table):
    assert len(table) == 1600
    assert table.x.shape[1] == 271
    assert len(_photos(table, np.arange(1600))) == 40
    assert not _photos(table, np.flatnonzero(table.test)) & _photos(table, np.flatnonzero(~table.test))
    assert np.bincount(table.y[table.test]).tolist() == [40] * 10


def test_external_table_has_the_same_columns(table):
    x, y, rotation = data.load_external()
    assert list(x.columns) == list(table.x.columns)
    assert np.bincount(y, minlength=10).tolist() == [90, 90, 90, 90, 90, 0, 90, 0, 0, 0]
    assert len(np.unique(rotation)) == 9


@pytest.mark.parametrize("only_training", [True, False])
def test_folds_keep_photos_together(table, only_training):
    rows = np.flatnonzero(~table.test) if only_training else np.arange(len(table))
    tested = []
    for a, b in photo_folds(table.y, table.photo, rows):
        assert not _photos(table, a) & _photos(table, b)
        assert set(table.y[b]) == set(range(10))
        assert set(a) | set(b) == set(rows)
        tested.extend(b)
    assert sorted(tested) == sorted(rows)
    assert not only_training or not table.test[tested].any()


@pytest.mark.parametrize("photos", [1, 3])
def test_both_ways_of_drawing_have_equal_sizes(table, photos):
    rng = np.random.default_rng(0)
    whole, rest = random_photos(table.y, table.photo, rng, photos)
    mixed, _ = random_regions(table.y, rng, 40 * photos)
    assert not _photos(table, whole) & _photos(table, rest)
    assert np.bincount(table.y[whole]).tolist() == np.bincount(table.y[mixed]).tolist() == [40 * photos] * 10
    assert len(_photos(table, mixed)) == 40  # the random draw takes something from every photo


def test_scaling_and_choice_see_only_training_rows(table):
    """Changing the rows of the test changes nothing in the fitted pipeline."""
    x = table.x.to_numpy().copy()
    train = np.flatnonzero(~table.test)
    first = build("SVM", 10).fit(x[train], table.y[train])
    x[table.test] = 1e6
    second = build("SVM", 10).fit(x[train], table.y[train])
    assert (first["choose"].kept_ == second["choose"].kept_).all()
    assert np.allclose(first["scale"].mean_, second["scale"].mean_)


def test_choice_drops_copies_and_constants():
    rng = np.random.default_rng(1)
    y = np.repeat([0, 1], 100)
    good, noise = y + rng.normal(0, 0.1, 200), rng.normal(0, 1, 200)
    x = np.column_stack([noise, good, -2 * good + 3, np.ones(200)])
    chosen = FeatureChoice(1).fit(x, y)
    assert chosen.distinct_.tolist() == [0, 1]  # column 2 repeats column 1, column 3 is constant
    assert chosen.kept_.tolist() == [1]


def test_same_64_features_as_the_coursework(table, root):
    """The filter written again keeps the features that the script of December kept."""
    import json

    text = (root / "lab11/wynik/parametry_przetwarzania.json").read_text(encoding="utf-8")
    published = json.loads(text)["cechy_koncowe"]
    fitted = build("LDA").fit(table.x.to_numpy()[~table.test], table.y[~table.test])
    assert [table.x.columns[j] for j in sorted(fitted["choose"].distinct_)] == published
