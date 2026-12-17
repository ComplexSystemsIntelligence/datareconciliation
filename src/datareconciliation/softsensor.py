"""Soft sensor building blocks, compatible with scikit-learn.

* :class:`ReconcilingTransformer` -- reconciles each row of the input matrix
  against linear balances before it reaches the model; optionally appends the
  global test statistic and the standardised adjustments as extra features.
* :class:`HybridRegressor` -- a first-principles (or empirical) model plus a
  data-driven learner, in series (residual learning) or in parallel (the
  physical prediction as an extra feature).
* :class:`ConformalRegressor` -- distribution-free prediction intervals by split
  conformal prediction.
* :func:`lagged_features`, :func:`estimate_delays` -- dynamics for
  data-driven soft sensors.
"""
from __future__ import annotations

from typing import Callable, Sequence

import numpy as np
import pandas as pd
from scipy import linalg
from sklearn.base import BaseEstimator, RegressorMixin, TransformerMixin, clone
from sklearn.linear_model import Ridge

from .linear import project

__all__ = ["LogRatioFeatures", "pca_constraints", "ReconcilingTransformer", "HybridRegressor", "ConformalRegressor", "lagged_features",
           "estimate_delays", "regression_report"]


class LogRatioFeatures(BaseEstimator, TransformerMixin):
    """Feature map ``[ln(x_num / x_den), x_keep...]`` on column indices.

    A small, picklable transformer for the typical physically motivated input
    of polymer soft sensors (the logarithm of a concentration or flow ratio),
    which keeps a pipeline storable in a model registry.
    """

    def __init__(self, num: int, den: int, keep=()):
        self.num = num
        self.den = den
        self.keep = keep

    def fit(self, X, y=None):
        return self

    def transform(self, X):
        Z = np.asarray(X, float)
        cols = [np.log(Z[:, self.num] / Z[:, self.den])] + [Z[:, k] for k in self.keep]
        return np.column_stack(cols)


def pca_constraints(X, n_components: int):
    """Linear constraints learned from data with principal component analysis.

    When no balance model is available, the directions of smallest variance of
    autoscaled normal operating data play the role of balances: the true values
    approximately satisfy ``P_res^T z = 0`` in the scaled space ``z``. Returned
    in original units as ``(A, b)`` with ``A x + b = 0``, ready for
    :func:`~datareconciliation.linear.reconcile_linear` or
    :class:`ReconcilingTransformer`. This is the PCA-based reconciliation used
    for melt index soft sensor development by Farsang et al. (2015).
    """
    X = np.asarray(X, float)
    mu, sd = X.mean(0), X.std(0, ddof=1)
    Z = (X - mu) / sd
    _, _, Vt = np.linalg.svd(Z, full_matrices=False)
    P_res = Vt[n_components:]
    A = P_res / sd
    b = -A @ mu
    return A, b


class ReconcilingTransformer(BaseEstimator, TransformerMixin):
    """Reconcile the measured columns of ``X`` against ``A x + b = 0``.

    Parameters
    ----------
    A : constraint matrix over the reconciled variables.
    sigma : measurement standard deviations of those variables.
    columns : indices (or names, for DataFrames) of the columns of ``X`` that
        are the variables of ``A``, in the same order. Other columns pass
        through unchanged.
    add_statistics : append the global test statistic and the standardised
        adjustments as extra features.
    """

    def __init__(self, A, sigma, columns=None, b=None, add_statistics: bool = False):
        self.A = A
        self.sigma = sigma
        self.columns = columns
        self.b = b
        self.add_statistics = add_statistics

    def fit(self, X, y=None):
        A = np.asarray(self.A, float)
        n = A.shape[1]
        P = project(A, np.ones(n, bool), self.b)
        S = np.diag(np.asarray(self.sigma, float) ** 2)
        G, c = P.G, P.c
        V = G @ S @ G.T
        self.Vi_ = linalg.pinv(V)
        self.K_ = S @ G.T @ self.Vi_
        self.G_, self.c_ = G, c
        W = self.K_ @ G @ S
        self.sd_adj_ = np.sqrt(np.clip(np.diag(W), 1e-300, None))
        if isinstance(X, pd.DataFrame):
            cols = self.columns if self.columns is not None else list(X.columns[:n])
            self.col_idx_ = [X.columns.get_loc(c) for c in cols]
            self.feature_names_in_ = np.asarray(X.columns)
        else:
            self.col_idx_ = list(range(n)) if self.columns is None else list(self.columns)
        return self

    def transform(self, X):
        is_df = isinstance(X, pd.DataFrame)
        Xa = np.asarray(X, float).copy()
        Z = Xa[:, self.col_idx_]
        r = Z @ self.G_.T + self.c_
        adj = r @ self.K_.T
        Xa[:, self.col_idx_] = Z - adj
        if self.add_statistics:
            gamma = np.einsum("ij,jk,ik->i", r, self.Vi_, r)
            z = adj / self.sd_adj_
            Xa = np.column_stack([Xa, gamma, z])
        if is_df and not self.add_statistics:
            return pd.DataFrame(Xa, index=X.index, columns=X.columns)
        return Xa


class HybridRegressor(BaseEstimator, RegressorMixin):
    """Physics plus machine learning.

    Parameters
    ----------
    physics : callable ``f(X) -> y_phys``. It receives the raw input matrix
        (DataFrame if one was given).
    learner : scikit-learn regressor (default ridge regression).
    mode : ``"residual"`` (serial: the learner predicts ``y - f(X)``) or
        ``"feature"`` (parallel: ``f(X)`` is appended to the inputs).
    """

    def __init__(self, physics: Callable, learner=None, mode: str = "residual"):
        self.physics = physics
        self.learner = learner
        self.mode = mode

    def _inputs(self, X, yp):
        Xa = np.asarray(X, float)
        return np.column_stack([Xa, yp]) if self.mode == "feature" else Xa

    def fit(self, X, y):
        yp = np.asarray(self.physics(X), float).ravel()
        self.learner_ = clone(self.learner) if self.learner is not None else Ridge(alpha=1.0)
        target = np.asarray(y, float) - yp if self.mode == "residual" else np.asarray(y, float)
        self.learner_.fit(self._inputs(X, yp), target)
        return self

    def predict(self, X):
        yp = np.asarray(self.physics(X), float).ravel()
        out = self.learner_.predict(self._inputs(X, yp))
        return yp + out if self.mode == "residual" else out


class ConformalRegressor(BaseEstimator, RegressorMixin):
    """Split conformal prediction intervals around any regressor.

    A fraction of the training data is held out for calibration; the interval
    half-width is the ``ceil((n+1)(1-alpha))/n`` quantile of the absolute
    calibration residuals. Under exchangeability the coverage is at least
    ``1 - alpha``; drift breaks exchangeability, so falling coverage is itself
    a useful alarm.
    """

    def __init__(self, estimator=None, alpha: float = 0.1, calibration_size: float = 0.25,
                 random_state: int | None = 0, shuffle: bool = False):
        self.estimator = estimator
        self.alpha = alpha
        self.calibration_size = calibration_size
        self.random_state = random_state
        self.shuffle = shuffle

    def fit(self, X, y):
        Xa, ya = np.asarray(X, float), np.asarray(y, float)
        n = len(ya)
        idx = np.arange(n)
        if self.shuffle:
            np.random.default_rng(self.random_state).shuffle(idx)
        ncal = max(1, int(round(self.calibration_size * n)))
        tr, cal = idx[: n - ncal], idx[n - ncal:]
        self.estimator_ = clone(self.estimator) if self.estimator is not None else Ridge()
        self.estimator_.fit(Xa[tr], ya[tr])
        res = np.abs(ya[cal] - self.estimator_.predict(Xa[cal]))
        q = min(1.0, np.ceil((ncal + 1) * (1 - self.alpha)) / ncal)
        self.q_ = float(np.quantile(res, q, method="higher"))
        return self

    def predict(self, X):
        return self.estimator_.predict(np.asarray(X, float))

    def predict_interval(self, X):
        p = self.predict(X)
        return p, p - self.q_, p + self.q_


def lagged_features(df: pd.DataFrame, lags: dict | Sequence[int] | int, dropna: bool = True) -> pd.DataFrame:
    """Lagged copies of the columns. ``lags`` is a list of lags for every column
    or a dictionary ``{column: [lags]}``."""
    if isinstance(lags, int):
        lags = list(range(lags + 1))
    spec = lags if isinstance(lags, dict) else {c: list(lags) for c in df.columns}
    out = {}
    for c, ls in spec.items():
        for l in ls:
            out[f"{c}" if l == 0 else f"{c}_lag{l}"] = df[c].shift(l)
    res = pd.DataFrame(out, index=df.index)
    return res.dropna() if dropna else res


def estimate_delays(X: pd.DataFrame, y: pd.Series, max_lag: int = 50) -> pd.Series:
    """Delay of each input that maximises the absolute cross-correlation with ``y``."""
    yv = (y - y.mean()) / y.std()
    best = {}
    for c in X.columns:
        xv = (X[c] - X[c].mean()) / X[c].std()
        cc = [abs(np.nanmean(xv.shift(l) * yv)) for l in range(max_lag + 1)]
        best[c] = int(np.nanargmax(cc))
    return pd.Series(best, name="delay")


def regression_report(y_true, y_pred, lo=None, hi=None) -> dict:
    """RMSE, MAE, R^2, bias and, if intervals are given, empirical coverage and width."""
    y_true, y_pred = np.asarray(y_true, float), np.asarray(y_pred, float)
    e = y_true - y_pred
    out = {"RMSE": float(np.sqrt(np.mean(e ** 2))), "MAE": float(np.mean(np.abs(e))),
           "R2": float(1 - np.sum(e ** 2) / np.sum((y_true - y_true.mean()) ** 2)),
           "bias": float(np.mean(e))}
    if lo is not None and hi is not None:
        lo, hi = np.asarray(lo), np.asarray(hi)
        out["coverage"] = float(np.mean((y_true >= lo) & (y_true <= hi)))
        out["mean_width"] = float(np.mean(hi - lo))
    return out
