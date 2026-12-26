"""Classifiers. Scaling and the choice of features are steps of the pipeline, so they only ever see training rows."""

from __future__ import annotations

import numpy as np
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis
from sklearn.ensemble import RandomForestClassifier
from sklearn.feature_selection import f_classif
from sklearn.linear_model import LogisticRegression
from sklearn.neighbors import KNeighborsClassifier
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

SEED = 100
MAX_CORRELATION = 0.9
MODELS = ("LDA", "kNN", "SVM", "logistic regression", "random forest")
SIZES = (5, 10, 20, None)


class FeatureChoice(TransformerMixin, BaseEstimator):
    """Drops a feature that repeats an earlier one (|r| above the limit), then keeps the ``k`` best by the F test."""

    def __init__(self, k: int | None = None, limit: float = MAX_CORRELATION):
        self.k = k
        self.limit = limit

    def fit(self, x, y):
        x = np.asarray(x, float)
        varied = np.flatnonzero(x.std(axis=0) > 1e-12)
        r = np.abs(np.corrcoef(x[:, varied], rowvar=False))
        first = [j for j in range(len(varied)) if not (r[j, :j] > self.limit).any()]
        self.distinct_ = varied[first]
        score = f_classif(x[:, self.distinct_], y)[0]
        self.kept_ = self.distinct_[np.argsort(-score, kind="stable")[: self.k]]
        self.n_features_in_ = x.shape[1]
        return self

    def transform(self, x):
        return np.asarray(x, float)[:, self.kept_]


def classifier(name: str):
    """One of the five classifiers with fixed settings. Nothing is tuned."""
    return {
        "LDA": lambda: LinearDiscriminantAnalysis(solver="lsqr", shrinkage="auto"),
        "kNN": lambda: KNeighborsClassifier(5),
        "SVM": lambda: SVC(C=10),
        "logistic regression": lambda: LogisticRegression(max_iter=2000),
        "random forest": lambda: RandomForestClassifier(300, random_state=SEED),
    }[name]()


def build(name: str, k: int | None = None) -> Pipeline:
    """Scaling, choice of ``k`` features (all distinct ones when None), classifier."""
    return Pipeline([("scale", StandardScaler()), ("choose", FeatureChoice(k)), ("classify", classifier(name))])


def support_distances(model: Pipeline, x: np.ndarray) -> np.ndarray:
    """Distance of every row to every support vector, in the scaled features that the SVM works with."""
    z, vectors = model[:-1].transform(x), model[-1].support_vectors_
    return np.sqrt(((z[:, None, :] - vectors[None, :, :]) ** 2).sum(axis=2))


def support_kernel(model: Pipeline, x: np.ndarray) -> np.ndarray:
    """RBF kernel of every row with every support vector: 1 on top of it, about 0 far from it."""
    return np.exp(-model[-1]._gamma * support_distances(model, x) ** 2)  # scikit-learn keeps the fitted gamma there


def far_answer(model: Pipeline) -> int:
    """What the SVM says when every kernel value is 0: only its constants are left, so the answer is always the same."""
    return int(model[-1].predict(np.full((1, len(model["choose"].kept_)), 1e6))[0])
