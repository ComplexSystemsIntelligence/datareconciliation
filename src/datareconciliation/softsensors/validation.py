"""Validation of soft sensors on time-ordered data.

Process data are autocorrelated: neighbouring samples are almost copies of
each other. Random K-fold cross-validation then puts near-copies of a test
sample into the training set and reports an error the model will never reach
in operation. Validation must respect time: train on the past, test on the
future, and leave a gap between the two that is longer than the memory of the
process and of the lagged inputs.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.base import clone

__all__ = ["BlockedSplit", "ForwardSplit", "chronological_split", "regression_metrics", "evaluate"]


def chronological_split(n: int, train: float = 0.6, validation: float = 0.0, gap: int = 0):
    """Index arrays for a train / (validation) / test split in time order,
    with ``gap`` samples discarded between consecutive parts."""
    i1 = int(round(train * n))
    i2 = i1 + int(round(validation * n))
    tr = np.arange(0, i1)
    va = np.arange(min(i1 + gap, n), i2) if validation else np.array([], int)
    te = np.arange(min((i2 if validation else i1) + gap, n), n)
    return (tr, va, te) if validation else (tr, te)


@dataclass
class BlockedSplit:
    """K contiguous folds; the samples within ``gap`` of the test block are
    removed from the training set on both sides."""

    n_splits: int = 5
    gap: int = 0

    def split(self, X, y=None, groups=None):
        n = len(X)
        edges = np.linspace(0, n, self.n_splits + 1).astype(int)
        idx = np.arange(n)
        for a, b in zip(edges[:-1], edges[1:]):
            test = idx[a:b]
            train = idx[(idx < a - self.gap) | (idx >= b + self.gap)]
            yield train, test

    def get_n_splits(self, X=None, y=None, groups=None):
        return self.n_splits


@dataclass
class ForwardSplit:
    """Expanding-window (forward-chaining) validation: train on everything
    before a block, test on the block, with a ``gap`` in between."""

    n_splits: int = 5
    gap: int = 0
    min_train: float = 0.3

    def split(self, X, y=None, groups=None):
        n = len(X)
        start = int(self.min_train * n)
        edges = np.linspace(start, n, self.n_splits + 1).astype(int)
        for a, b in zip(edges[:-1], edges[1:]):
            yield np.arange(0, max(0, a - self.gap)), np.arange(a, b)

    def get_n_splits(self, X=None, y=None, groups=None):
        return self.n_splits


def regression_metrics(y_true, y_pred) -> dict:
    """RMSE, MAE, coefficient of determination and maximum absolute error."""
    y, p = np.asarray(y_true, float).ravel(), np.asarray(y_pred, float).ravel()
    e = p - y
    ss = np.sum((y - y.mean()) ** 2)
    return {"RMSE": float(np.sqrt(np.mean(e ** 2))), "MAE": float(np.mean(np.abs(e))),
            "R2": float(1 - np.sum(e ** 2) / ss) if ss > 0 else np.nan, "max": float(np.max(np.abs(e)))}


def evaluate(models: dict, X, y, train_idx, test_idx) -> pd.DataFrame:
    """Fit every model on the training indices and score it on the test indices."""
    X, y = np.asarray(X, float), np.asarray(y, float)
    rows, preds = {}, {}
    for name, m in models.items():
        f = clone(m).fit(X[train_idx], y[train_idx])
        p = np.ravel(f.predict(X[test_idx]))
        preds[name] = p
        rows[name] = regression_metrics(y[test_idx], p)
    out = pd.DataFrame(rows).T
    out.attrs["predictions"] = preds
    return out
