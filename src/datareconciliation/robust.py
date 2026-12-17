"""Robust reconciliation with M-estimators.

Weighted least squares gives every standardised adjustment ``u = (y - x)/s`` a
quadratic penalty, so a single gross error spreads over its neighbours. An
M-estimator replaces the square by a function that grows more slowly for large
``|u|``. The problem is solved by iteratively reweighted least squares (IRLS):
each iteration is an ordinary linear reconciliation with the measurement
variances inflated by ``1/w(u)``.
"""
from __future__ import annotations

import numpy as np

from .linear import ReconciliationResult, reconcile_linear

__all__ = ["WEIGHTS", "reconcile_robust"]


def _huber(u, c=1.345):
    a = np.abs(u)
    return np.where(a <= c, 1.0, c / np.maximum(a, 1e-12))


def _fair(u, c=1.3998):
    return 1.0 / (1.0 + np.abs(u) / c)


def _cauchy(u, c=2.3849):
    return 1.0 / (1.0 + (u / c) ** 2)


def _hampel(u, a=2.0, b=4.0, c=8.0):
    x = np.abs(u)
    w = np.ones_like(x)
    m2 = (x > a) & (x <= b)
    m3 = (x > b) & (x <= c)
    w[m2] = a / x[m2]
    w[m3] = a * (c - x[m3]) / ((c - b) * x[m3])
    w[x > c] = 1e-6
    return w


def _tukey(u, c=4.685):
    x = np.abs(u)
    return np.where(x < c, (1 - (x / c) ** 2) ** 2, 1e-6)


WEIGHTS = {"huber": _huber, "fair": _fair, "cauchy": _cauchy, "hampel": _hampel, "tukey": _tukey}


def reconcile_robust(A, y, sigma, measured=None, estimator: str = "huber", names=None, b=None,
                     max_iter: int = 100, tol: float = 1e-8, **params) -> ReconciliationResult:
    """Robust linear reconciliation by IRLS.

    The returned result carries the final weights in ``result.info["weights"]``;
    weights close to zero point at gross errors.
    """
    wfun = WEIGHTS[estimator]
    res = reconcile_linear(A, y, sigma, measured, b=b, names=names)
    s = np.sqrt(np.diag(res.sigma))
    ym = res.y[res.measured]
    w = np.ones_like(s)
    for it in range(max_iter):
        u = (ym - res.x_hat[res.measured]) / s
        w_new = np.clip(wfun(u, **params), 1e-6, 1.0)
        res = reconcile_linear(A, res.y, s / np.sqrt(w_new), res.measured, b=b, names=res.names)
        if np.max(np.abs(w_new - w)) < tol:
            w = w_new
            break
        w = w_new
    res.info.update({"weights": w, "iterations": it + 1, "estimator": estimator})
    return res
