"""Dynamic inputs for soft sensors: lags, delays and variable importance.

A process quality responds to its inputs with delays and dynamics, so a static
regression on the current inputs misses most of the information. The usual
remedy is a finite-impulse-response structure: each input enters with a few
past values. The functions here build such regressors, estimate delays and
rank inputs.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin

__all__ = ["lagged", "LagFeatures", "cross_correlation_delay", "vip_scores"]


def _lags_of(columns, lags) -> dict:
    if isinstance(lags, int):
        return {c: list(range(lags + 1)) for c in columns}
    if isinstance(lags, (list, tuple, range)):
        return {c: list(lags) for c in columns}
    return {c: list(lags.get(c, [0])) for c in columns}


def lagged(X: pd.DataFrame, lags=3, dropna: bool = True) -> pd.DataFrame:
    """Columns ``name[t-k]`` for every input and lag.

    ``lags`` is a maximum lag (``3`` gives lags 0, 1, 2, 3), a list of lags
    used for every input, or a dict ``{column: [lags]}``. Rows without a full
    history are dropped unless ``dropna=False``.
    """
    X = pd.DataFrame(X)
    cols = {}
    for c, ks in _lags_of(X.columns, lags).items():
        for k in ks:
            cols[f"{c}[t-{k}]" if k else f"{c}[t]"] = X[c].shift(k)
    out = pd.DataFrame(cols, index=X.index)
    return out.dropna() if dropna else out


class LagFeatures(BaseEstimator, TransformerMixin):
    """scikit-learn transformer producing lagged inputs.

    Rows are kept: the first ``max lag`` rows are filled with the earliest
    available value (an online sensor starts with a flat history). Use it in a
    pipeline on data in time order.
    """

    def __init__(self, lags=3):
        self.lags = lags

    def fit(self, X, y=None):
        X = pd.DataFrame(X)
        self.columns_ = list(X.columns)
        self.n_features_in_ = X.shape[1]
        return self

    def transform(self, X):
        X = pd.DataFrame(np.asarray(X, float), columns=self.columns_)
        return lagged(X, self.lags, dropna=False).bfill().to_numpy()

    def get_feature_names_out(self, input_features=None):
        X = pd.DataFrame(np.zeros((1, len(self.columns_))), columns=self.columns_)
        return np.array(lagged(X, self.lags, dropna=False).columns)


def cross_correlation_delay(x, y, max_lag: int = 30) -> tuple[int, np.ndarray]:
    """Delay (in samples) at which ``x`` best explains ``y``.

    Returns the lag ``k`` maximising ``|corr(x[t-k], y[t])|`` and the
    correlations for ``k = 0 ... max_lag``. Differencing both series first
    reduces the effect of slow common trends.
    """
    x = np.asarray(x, float)
    y = np.asarray(y, float)
    r = np.array([np.corrcoef(x[: len(x) - k], y[k:])[0, 1] for k in range(max_lag + 1)])
    return int(np.nanargmax(np.abs(r))), r


def vip_scores(pls) -> np.ndarray:
    """Variable importance in projection of a fitted
    :class:`sklearn.cross_decomposition.PLSRegression` (one output).

    VIP_j^2 = p * sum_a (w_ja / |w_a|)^2 SS_a / sum_a SS_a, with SS_a the
    variance of y explained by component a. Inputs with VIP > 1 are usually
    considered important (Wold, Sjöström and Eriksson, 2001).
    """
    t, w, q = pls.x_scores_, pls.x_weights_, pls.y_loadings_
    p = w.shape[0]
    ss = np.sum(t ** 2, axis=0) * np.sum(q ** 2, axis=0)
    wn = w / np.linalg.norm(w, axis=0)
    return np.sqrt(p * (wn ** 2 @ ss) / ss.sum())
