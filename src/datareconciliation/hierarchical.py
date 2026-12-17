"""Reconciliation of hierarchical predictions.

When a quantity is modelled on several aggregation levels (a plant, its units,
their products; a company, its sites, their waste streams), independent models
give predictions that do not add up. The aggregation rules are linear
constraints, so the predictions can be reconciled exactly like measurements:
the prediction errors play the role of measurement errors and their variances,
estimated on validation data, are the weights. This is the approach of
Hanzelik, Kummer and Abonyi (2024); in the forecasting literature the same
estimator is known as WLS or MinT reconciliation.

With the summing matrix ``S`` (every series as a sum of bottom-level series),
the reconciled predictions are ``S (S^T W^-1 S)^-1 S^T W^-1 y_hat``. Writing the
aggregation rules as ``A y = 0`` with ``A = [I, -S_upper]`` and calling
:func:`~datareconciliation.linear.reconcile_linear` gives the same result.
"""
from __future__ import annotations

from typing import Mapping

import numpy as np
import pandas as pd

from .linear import reconcile_linear

__all__ = ["Hierarchy", "reconcile_hierarchy", "error_weights"]


class Hierarchy:
    """A tree given as ``{parent: [children]}``; leaves are the bottom series.

    Series are ordered top-down, breadth first, which is also the order of the
    rows of the summing matrix.
    """

    def __init__(self, tree: Mapping[str, list[str]]):
        self.tree = {k: list(v) for k, v in tree.items()}
        children = {c for v in self.tree.values() for c in v}
        roots = [k for k in self.tree if k not in children]
        if len(roots) != 1:
            raise ValueError(f"the hierarchy needs exactly one root, found {roots}")
        order, queue = [], [roots[0]]
        while queue:
            n = queue.pop(0)
            order.append(n)
            queue.extend(self.tree.get(n, []))
        self.series = order
        self.bottom = [s for s in order if s not in self.tree]
        self.upper = [s for s in order if s in self.tree]

    def leaves_of(self, node: str) -> list[str]:
        if node not in self.tree:
            return [node]
        return [l for c in self.tree[node] for l in self.leaves_of(c)]

    def summing_matrix(self) -> np.ndarray:
        S = np.zeros((len(self.series), len(self.bottom)))
        for i, s in enumerate(self.series):
            for leaf in self.leaves_of(s):
                S[i, self.bottom.index(leaf)] = 1.0
        return S

    def constraint_matrix(self) -> np.ndarray:
        """One row per parent: parent minus the sum of its children = 0."""
        rows = []
        for p, ch in self.tree.items():
            r = np.zeros(len(self.series))
            r[self.series.index(p)] = 1.0
            for c in ch:
                r[self.series.index(c)] -= 1.0
            rows.append(r)
        return np.array(rows)

    def coherence_error(self, Y) -> np.ndarray:
        """Largest absolute violation of the aggregation rules, per row of ``Y``."""
        Y = np.atleast_2d(np.asarray(Y, float))
        return np.max(np.abs(Y @ self.constraint_matrix().T), axis=1)


def error_weights(errors: pd.DataFrame | np.ndarray, kind: str = "variance", shrink: float = 0.0) -> np.ndarray:
    """Weight (covariance) matrix from validation errors, one column per series.

    ``kind="variance"`` gives a diagonal matrix (WLS); ``kind="covariance"``
    the full sample covariance, optionally shrunk towards its diagonal (MinT-shrink).
    ``kind="identity"`` gives OLS reconciliation.
    """
    E = np.asarray(errors, float)
    if kind == "identity":
        return np.eye(E.shape[1])
    C = np.cov(E, rowvar=False)
    if kind == "variance":
        return np.diag(np.diag(C))
    if kind == "covariance":
        return (1 - shrink) * C + shrink * np.diag(np.diag(C))
    raise ValueError(kind)


def reconcile_hierarchy(h: Hierarchy, Y_hat, W) -> np.ndarray:
    """Reconcile one or many rows of base predictions ``Y_hat`` (series in ``h.series`` order).

    ``W`` is the covariance of the base prediction errors.
    """
    Y = np.atleast_2d(np.asarray(Y_hat, float))
    W = np.asarray(W, float)
    if W.ndim == 1:
        W = np.diag(W)
    A = h.constraint_matrix()
    out = np.empty_like(Y)
    for i, y in enumerate(Y):
        out[i] = reconcile_linear(A, y, W).x_hat
    return out if np.ndim(Y_hat) > 1 else out[0]
