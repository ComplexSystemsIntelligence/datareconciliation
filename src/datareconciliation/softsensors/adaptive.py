"""Adaptive soft sensors: models that follow a changing process.

Three classical mechanisms (Kadlec, Grbić and Gabrys, 2011):

* :class:`MovingWindowRegressor` -- refit on the most recent ``window``
  labelled samples;
* :class:`RecursivePLS` -- exponentially weighted PLS, updated sample by sample
  from forgetting-factor covariance matrices (Qin, 1998; Dayal and MacGregor,
  1997);
* :class:`JustInTimeRegressor` -- a local model built for every query from the
  most similar past samples (Cheng and Chiu, 2004).

All three expose ``update(X, y)`` for new labelled data besides ``fit`` and
``predict``.
"""
from __future__ import annotations

import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.linear_model import Ridge

__all__ = ["MovingWindowRegressor", "RecursivePLS", "JustInTimeRegressor", "kernel_pls"]


class MovingWindowRegressor(BaseEstimator, RegressorMixin):
    """Refit ``estimator`` on the last ``window`` labelled samples after every
    ``refit_every`` new labels."""

    def __init__(self, estimator=None, window: int = 200, refit_every: int = 1):
        self.estimator = estimator
        self.window = window
        self.refit_every = refit_every

    def fit(self, X, y):
        self.X_ = np.asarray(X, float)[-self.window:]
        self.y_ = np.asarray(y, float).ravel()[-self.window:]
        self._new = 0
        self.estimator_ = clone(self.estimator) if self.estimator is not None else Ridge(1e-3)
        self.estimator_.fit(self.X_, self.y_)
        return self

    def update(self, X, y):
        X, y = np.atleast_2d(np.asarray(X, float)), np.atleast_1d(np.asarray(y, float)).ravel()
        self.X_ = np.vstack([self.X_, X])[-self.window:]
        self.y_ = np.concatenate([self.y_, y])[-self.window:]
        self._new += len(y)
        if self._new >= self.refit_every:
            self.estimator_ = clone(self.estimator_).fit(self.X_, self.y_)
            self._new = 0
        return self

    def predict(self, X):
        return np.ravel(self.estimator_.predict(np.asarray(X, float)))


def kernel_pls(XtX: np.ndarray, Xty: np.ndarray, n_components: int) -> np.ndarray:
    """PLS regression coefficients from the cross-product matrices of centred
    (and scaled) data, one output (improved kernel algorithm of Dayal and
    MacGregor, 1997). Returns ``b`` with ``y_hat = X b``."""
    p = XtX.shape[0]
    xy = Xty.astype(float).copy()
    R = np.zeros((p, n_components))
    Q = np.zeros(n_components)
    P = np.zeros((p, n_components))
    for a in range(n_components):
        nw = np.linalg.norm(xy)
        if nw < 1e-12:
            R, Q = R[:, :a], Q[:a]
            break
        w = xy / nw
        r = w - R[:, :a] @ (P[:, :a].T @ w)
        tt = float(r @ XtX @ r)
        if tt <= 1e-14:
            R, Q = R[:, :a], Q[:a]
            break
        P[:, a] = XtX @ r / tt
        Q[a] = float(r @ xy) / tt
        R[:, a] = r
        xy = xy - P[:, a] * Q[a] * tt
    return R @ Q


class RecursivePLS(BaseEstimator, RegressorMixin):
    """Exponentially weighted PLS with forgetting factor ``forgetting``.

    The weighted means, variances and cross-products of the data are updated
    with every labelled sample; the regression is recomputed from them by
    :func:`kernel_pls`. The effective memory is ``1 / (1 - forgetting)``
    samples (``forgetting=1`` gives ordinary, growing-window PLS).
    """

    def __init__(self, n_components: int = 3, forgetting: float = 0.99):
        self.n_components = n_components
        self.forgetting = forgetting

    def _refresh(self):
        m = self.sx_ / self.n_
        my = self.sy_ / self.n_
        C = self.sxx_ / self.n_ - np.outer(m, m)
        cy = self.sxy_ / self.n_ - m * my
        d = np.diag(C)
        keep = d > 1e-12 * max(d.max(), 1e-300)          # constant inputs carry no information
        s = np.sqrt(d[keep])
        b = kernel_pls(C[np.ix_(keep, keep)] / np.outer(s, s), cy[keep] / s, min(self.n_components, int(keep.sum())))
        self.coef_ = np.zeros(len(m))
        self.coef_[keep] = b / s
        self.intercept_ = my - m @ self.coef_

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y, float).ravel()
        n = len(y)
        w = self.forgetting ** np.arange(n - 1, -1, -1)
        self.n_ = w.sum()
        self.sx_ = w @ X
        self.sy_ = float(w @ y)
        self.sxx_ = (X * w[:, None]).T @ X
        self.sxy_ = (X * w[:, None]).T @ y
        self._refresh()
        return self

    def update(self, X, y):
        lam = self.forgetting
        for x, v in zip(np.atleast_2d(np.asarray(X, float)), np.atleast_1d(np.asarray(y, float)).ravel()):
            self.n_ = lam * self.n_ + 1
            self.sx_ = lam * self.sx_ + x
            self.sy_ = lam * self.sy_ + v
            self.sxx_ = lam * self.sxx_ + np.outer(x, x)
            self.sxy_ = lam * self.sxy_ + x * v
        self._refresh()
        return self

    def predict(self, X):
        return np.asarray(X, float) @ self.coef_ + self.intercept_


class JustInTimeRegressor(BaseEstimator, RegressorMixin):
    """Local regression on the ``k`` nearest stored samples of every query.

    Distances are Euclidean in inputs scaled by the standard deviations of the
    initial training data; ``bandwidth`` (in units of the median neighbour
    distance) sets Gaussian sample weights, ``None`` gives equal weights. New
    labelled samples are added to the database by :meth:`update`.
    """

    def __init__(self, estimator=None, k: int = 60, bandwidth: float | None = 1.0, max_size: int | None = None):
        self.estimator = estimator
        self.k = k
        self.bandwidth = bandwidth
        self.max_size = max_size

    def fit(self, X, y):
        X = np.asarray(X, float)
        self.X_, self.y_ = X, np.asarray(y, float).ravel()
        self.scale_ = X.std(0)
        self.scale_[self.scale_ == 0] = 1.0
        self._trim()
        return self

    def _trim(self):
        if self.max_size and len(self.y_) > self.max_size:
            self.X_, self.y_ = self.X_[-self.max_size:], self.y_[-self.max_size:]

    def update(self, X, y):
        self.X_ = np.vstack([self.X_, np.atleast_2d(np.asarray(X, float))])
        self.y_ = np.concatenate([self.y_, np.atleast_1d(np.asarray(y, float)).ravel()])
        self._trim()
        return self

    def predict(self, X):
        X = np.atleast_2d(np.asarray(X, float))
        Zd = self.X_ / self.scale_
        out = np.empty(len(X))
        base = clone(self.estimator) if self.estimator is not None else Ridge(1e-2)
        k = min(self.k, len(self.y_))
        for i, x in enumerate(X / self.scale_):
            d = np.sqrt(np.sum((Zd - x) ** 2, axis=1))
            nn = np.argpartition(d, k - 1)[:k]
            if self.bandwidth:
                h = self.bandwidth * np.median(d[nn]) + 1e-12
                w = np.exp(-0.5 * (d[nn] / h) ** 2)
            else:
                w = np.ones(k)
            m = clone(base)
            try:
                m.fit(self.X_[nn], self.y_[nn], sample_weight=w)
            except TypeError:
                m.fit(self.X_[nn], self.y_[nn])
            out[i] = np.ravel(m.predict(X[i:i + 1]))[0]
        return out
