"""Process and model monitoring.

* :class:`PCAMonitor` -- multivariate statistical process control with
  Hotelling's T^2 and the squared prediction error Q (SPE), including
  contribution plots.
* :func:`ewma`, :func:`cusum`, :class:`PageHinkley` -- univariate change
  detectors used on residuals (balance residuals, laboratory minus prediction).
* :func:`population_stability_index` -- input drift between a reference and a
  current sample.
* :class:`BalanceMonitor` -- runs a reconciliation on every sample and keeps the
  global test statistic and the suspect measurements as a time series.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import stats

from .gross import measurement_test
from .linear import reconcile_linear

__all__ = ["PCAMonitor", "ewma", "cusum", "PageHinkley", "population_stability_index", "BalanceMonitor", "signal_quality"]


class PCAMonitor:
    """PCA-based monitoring with T^2 and Q statistics.

    Parameters
    ----------
    n_components : number of principal components, or a fraction of variance
        to retain (e.g. ``0.9``).
    alpha : significance level of the control limits.
    """

    def __init__(self, n_components: int | float = 0.9, alpha: float = 0.01):
        self.n_components = n_components
        self.alpha = alpha

    def fit(self, X):
        X = np.asarray(X, float)
        self.mean_ = X.mean(0)
        self.std_ = X.std(0, ddof=1)
        self.std_[self.std_ == 0] = 1.0
        Z = (X - self.mean_) / self.std_
        U, s, Vt = np.linalg.svd(Z, full_matrices=False)
        lam = s ** 2 / (len(Z) - 1)
        if isinstance(self.n_components, float) and self.n_components < 1:
            k = int(np.searchsorted(np.cumsum(lam) / lam.sum(), self.n_components) + 1)
        else:
            k = int(self.n_components)
        self.k_ = k
        self.P_ = Vt[:k].T
        self.lambda_ = lam
        n = len(Z)
        self.t2_limit_ = k * (n - 1) * (n + 1) / (n * (n - k)) * stats.f.ppf(1 - self.alpha, k, n - k)
        # Jackson--Mudholkar limit of Q
        rest = lam[k:]
        if rest.size and rest.sum() > 0:
            th1, th2, th3 = rest.sum(), (rest ** 2).sum(), (rest ** 3).sum()
            h0 = 1 - 2 * th1 * th3 / (3 * th2 ** 2)
            ca = stats.norm.ppf(1 - self.alpha)
            self.q_limit_ = th1 * (ca * np.sqrt(2 * th2 * h0 ** 2) / th1 + 1
                                   + th2 * h0 * (h0 - 1) / th1 ** 2) ** (1 / h0)
        else:
            self.q_limit_ = 0.0
        return self

    def _z(self, X):
        return (np.asarray(X, float) - self.mean_) / self.std_

    def statistics(self, X) -> pd.DataFrame:
        Z = self._z(X)
        T = Z @ self.P_
        t2 = np.sum(T ** 2 / self.lambda_[: self.k_], axis=1)
        E = Z - T @ self.P_.T
        q = np.sum(E ** 2, axis=1)
        return pd.DataFrame({"T2": t2, "Q": q, "T2_limit": self.t2_limit_, "Q_limit": self.q_limit_,
                             "alarm": (t2 > self.t2_limit_) | (q > self.q_limit_ + 1e-10)})

    def q_contributions(self, X) -> np.ndarray:
        Z = self._z(X)
        E = Z - Z @ self.P_ @ self.P_.T
        return E ** 2

    def t2_contributions(self, X) -> np.ndarray:
        Z = self._z(X)
        T = Z @ self.P_
        return (T / self.lambda_[: self.k_]) @ self.P_.T * Z


def ewma(x, lam: float = 0.2, mu0: float | None = None, sigma: float | None = None, L: float = 3.0) -> pd.DataFrame:
    """EWMA chart with time-varying limits."""
    x = np.asarray(x, float)
    mu0 = np.nanmean(x[: max(10, len(x) // 5)]) if mu0 is None else mu0
    sigma = np.nanstd(x[: max(10, len(x) // 5)], ddof=1) if sigma is None else sigma
    z = np.empty_like(x)
    prev = mu0
    for i, v in enumerate(x):
        prev = lam * v + (1 - lam) * prev if np.isfinite(v) else prev
        z[i] = prev
    k = np.arange(1, len(x) + 1)
    w = L * sigma * np.sqrt(lam / (2 - lam) * (1 - (1 - lam) ** (2 * k)))
    return pd.DataFrame({"ewma": z, "lcl": mu0 - w, "ucl": mu0 + w, "alarm": (z < mu0 - w) | (z > mu0 + w)})


def cusum(x, mu0: float = 0.0, sigma: float = 1.0, k: float = 0.5, h: float = 5.0) -> pd.DataFrame:
    """Tabular two-sided CUSUM (``k`` and ``h`` in units of sigma)."""
    x = (np.asarray(x, float) - mu0) / sigma
    hi = np.zeros_like(x)
    lo = np.zeros_like(x)
    for i, v in enumerate(x):
        a, b = (hi[i - 1], lo[i - 1]) if i else (0.0, 0.0)
        hi[i] = max(0.0, a + v - k)
        lo[i] = max(0.0, b - v - k)
    return pd.DataFrame({"c_plus": hi, "c_minus": lo, "alarm": (hi > h) | (lo > h)})


@dataclass
class PageHinkley:
    """Page--Hinkley test for an increase of the mean (concept drift detector)."""

    delta: float = 0.005
    threshold: float = 50.0
    alpha: float = 0.9999
    mean_: float = 0.0
    n_: int = 0
    cum_: float = 0.0
    min_: float = 0.0

    def update(self, x: float) -> bool:
        self.n_ += 1
        self.mean_ += (x - self.mean_) / self.n_
        self.cum_ = self.alpha * self.cum_ + (x - self.mean_ - self.delta)
        self.min_ = min(self.min_, self.cum_)
        return (self.cum_ - self.min_) > self.threshold


def population_stability_index(reference, current, bins: int = 10) -> float:
    """PSI between two samples of one variable (quantile bins of the reference).

    Common rule of thumb: below 0.1 stable, 0.1-0.25 moderate shift, above 0.25
    substantial shift.
    """
    ref = np.asarray(reference, float)
    cur = np.asarray(current, float)
    edges = np.unique(np.quantile(ref, np.linspace(0, 1, bins + 1)))
    edges[0], edges[-1] = -np.inf, np.inf
    p = np.histogram(ref, edges)[0] / len(ref)
    q = np.histogram(cur, edges)[0] / len(cur)
    p, q = np.clip(p, 1e-6, None), np.clip(q, 1e-6, None)
    return float(np.sum((q - p) * np.log(q / p)))


@dataclass
class BalanceMonitor:
    """Reconcile every incoming sample and keep the balance statistics."""

    A: np.ndarray
    sigma: np.ndarray
    names: list[str]
    alpha: float = 0.05
    records: list = field(default_factory=list, repr=False)

    def update(self, y) -> dict:
        res = reconcile_linear(self.A, y, self.sigma, names=self.names)
        g, c, flag = res.global_test(self.alpha)
        mt = measurement_test(res, self.alpha)
        rec = {"global_statistic": g, "critical": c, "violation": flag,
               "suspects": list(mt.index[mt["suspect"]]), "x_hat": res.x_hat}
        self.records.append(rec)
        return rec

    def run(self, Y) -> pd.DataFrame:
        for y in np.asarray(Y, float):
            self.update(y)
        return self.frame()

    def frame(self) -> pd.DataFrame:
        return pd.DataFrame([{k: v for k, v in r.items() if k != "x_hat"} for r in self.records])

    def violation_rate(self, last: int = 50) -> float:
        recent = self.records[-last:]
        return float(np.mean([r["violation"] for r in recent])) if recent else 0.0


def signal_quality(x, low=None, high=None, frozen_window: int = 12, spike_z: float = 6.0,
                   max_gap: int | None = None) -> pd.DataFrame:
    """Basic validity checks of one raw signal before it reaches reconciliation.

    Flags per sample: ``missing``; ``out_of_range`` outside ``[low, high]``;
    ``frozen`` when the value has not changed over ``frozen_window`` samples
    (a typical symptom of a failed transmitter or a stuck interface);
    ``spike`` when the jump from the previous sample exceeds ``spike_z``
    robust standard deviations (median absolute deviation of the differences);
    ``stale`` when more than ``max_gap`` samples passed since the last valid value.
    """
    s = pd.Series(np.asarray(x, float))
    out = pd.DataFrame(index=s.index)
    out["missing"] = s.isna()
    out["out_of_range"] = False
    if low is not None:
        out["out_of_range"] |= s < low
    if high is not None:
        out["out_of_range"] |= s > high
    out["frozen"] = s.rolling(frozen_window, min_periods=frozen_window).apply(lambda w: np.ptp(w) == 0, raw=True).fillna(0).astype(bool)
    d = s.diff()
    mad = np.nanmedian(np.abs(d - np.nanmedian(d))) * 1.4826
    out["spike"] = (np.abs(d) > spike_z * mad) if mad > 0 else False
    if max_gap is not None:
        valid = ~(out["missing"] | out["out_of_range"] | out["frozen"])
        last = valid.cumsum()
        run = last.groupby(last).cumcount()
        out["stale"] = (~valid) & (run >= max_gap)
    out["valid"] = ~out.any(axis=1)
    return out
