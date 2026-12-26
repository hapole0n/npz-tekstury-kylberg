"""Why the second dataset gets one answer: far from the training data the kernel is zero and the SVM has no choice."""

import numpy as np
import pytest

from kylbergtex import data
from kylbergtex.experiments import kernel_reach, stretch
from kylbergtex.models import build, far_answer, support_kernel


@pytest.fixture(scope="module")
def model(table, results):
    chosen = results["comparison"]["chosen"]
    return build(chosen["model"], chosen["features"]).fit(table.x.to_numpy()[~table.test], table.y[~table.test])


def test_kernel_is_the_one_of_the_classifier(model, table):
    """Votes counted from our kernel values, the weights and the constants are the values of scikit-learn."""
    svm, x = model[-1], table.x.to_numpy()[table.test][::20]
    k = support_kernel(model, x)
    end = np.cumsum(svm.n_support_)
    part = [slice(b - n, b) for n, b in zip(svm.n_support_, end, strict=True)]
    pairs = [(i, j) for i in range(10) for j in range(i + 1, 10)]
    ours = [
        k[:, part[i]] @ svm.dual_coef_[j - 1, part[i]] + k[:, part[j]] @ svm.dual_coef_[i, part[j]] for i, j in pairs
    ]
    svm.decision_function_shape = "ovo"
    theirs = svm.decision_function(model[:-1].transform(x))
    svm.decision_function_shape = "ovr"
    assert np.allclose(np.array(ours).T + svm.intercept_, theirs)


def test_far_away_there_is_one_answer(model):
    """A hundred directions, all far from the training data: always white rice."""
    way = np.random.default_rng(3).normal(size=(100, 10))
    far = 1000 * way / np.linalg.norm(way, axis=1, keepdims=True)
    assert set(model[-1].predict(far)) == {far_answer(model)}
    assert data.CLASSES[far_answer(model)] == "white rice"


def test_right_answers_on_ksrd_are_the_fixed_answer(model, results):
    x, y, _ = data.load_external()
    now, stored = kernel_reach(model, x.to_numpy(), y), results["shift"]["kernel"]["external"]
    assert abs(now["far"] - stored["far"]) <= 2
    assert now["far_with_the_fixed_answer"] == now["far"]
    assert now["far_right"] == now["right"] == stored["right"]


def test_photos_set_aside_are_near(model, table):
    assert kernel_reach(model, table.x.to_numpy()[table.test], table.y[table.test])["far"] == 0


@pytest.mark.parametrize("factor", [0.8, 1.0, 1.25])
def test_stretch_finds_a_known_magnification(factor):
    """Two samples of one curve, the second magnified."""
    d = np.arange(1, 6)
    found = stretch(100 * d / 6, 100 * d / factor / 6)
    assert found == pytest.approx(factor, abs=0.01)
