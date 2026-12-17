"""Dynamic data reconciliation: filtering, constrained estimation, input estimation.

* :class:`KalmanFilter` -- linear Kalman filter with optional equality
  constraints enforced by projection (Simon and Chia, 2002) and optional
  inequality constraints (bounds) enforced by clipping the projected estimate.
* :func:`augment_input_model` -- turns unknown inputs into random-walk states,
  the standard way to estimate feed flows or compositions recursively (used in
  the blending example of the book).
* :func:`moving_window_reconciliation` -- steady-state reconciliation applied
  to window averages, the industrial "pseudo steady-state" practice.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd

from .linear import reconcile_linear

__all__ = ["KalmanFilter", "ExtendedKalmanFilter", "MovingHorizonEstimator", "augment_input_model", "moving_window_reconciliation", "exponential_filter"]


@dataclass
class KalmanFilter:
    """Discrete linear Kalman filter ``x+ = F x + B u + w``, ``y = H x + v``.

    Optional equality constraints ``D x = d`` are imposed on every estimate by
    the minimum-variance projection
    ``x_c = x - P D^T (D P D^T)^-1 (D x - d)``; optional ``lower`` and ``upper``
    bounds are applied afterwards.
    """

    F: np.ndarray
    H: np.ndarray
    Q: np.ndarray
    R: np.ndarray
    B: np.ndarray | None = None
    D: np.ndarray | None = None
    d: np.ndarray | None = None
    lower: np.ndarray | None = None
    upper: np.ndarray | None = None
    x: np.ndarray | None = None
    P: np.ndarray | None = None
    history: list = field(default_factory=list, repr=False)

    def __post_init__(self):
        n = self.F.shape[0]
        self.x = np.zeros(n) if self.x is None else np.asarray(self.x, float)
        self.P = np.eye(n) if self.P is None else np.asarray(self.P, float)

    def _constrain(self, x, P):
        if self.D is not None:
            D = np.atleast_2d(self.D)
            d = np.zeros(D.shape[0]) if self.d is None else np.asarray(self.d, float)
            K = P @ D.T @ np.linalg.pinv(D @ P @ D.T)
            x = x - K @ (D @ x - d)
            P = P - K @ D @ P
        if self.lower is not None or self.upper is not None:
            x = np.clip(x, self.lower if self.lower is not None else -np.inf,
                        self.upper if self.upper is not None else np.inf)
        return x, 0.5 * (P + P.T)

    def predict(self, u=None):
        self.x = self.F @ self.x + (self.B @ np.atleast_1d(u) if self.B is not None and u is not None else 0)
        self.P = self.F @ self.P @ self.F.T + self.Q
        return self.x

    def update(self, y):
        y = np.asarray(y, float)
        ok = np.isfinite(y)  # missing measurements are skipped
        if ok.any():
            H, R = self.H[ok], self.R[np.ix_(ok, ok)]
            innov = y[ok] - H @ self.x
            Sinn = H @ self.P @ H.T + R
            K = self.P @ H.T @ np.linalg.inv(Sinn)
            self.x = self.x + K @ innov
            self.P = (np.eye(len(self.x)) - K @ H) @ self.P
            nis = float(innov @ np.linalg.solve(Sinn, innov))
        else:
            nis = np.nan
        self.x, self.P = self._constrain(self.x, self.P)
        self.history.append((self.x.copy(), np.diag(self.P).copy(), nis))
        return self.x

    def run(self, Y, U=None) -> pd.DataFrame:
        """Filter a whole sequence; returns estimates, their standard deviations
        and the normalised innovation squared (NIS) of every step."""
        Y = np.asarray(Y, float)
        rows = []
        for k in range(Y.shape[0]):
            self.predict(None if U is None else U[k])
            self.update(Y[k])
            x, p, nis = self.history[-1]
            rows.append(np.concatenate([x, np.sqrt(np.clip(p, 0, None)), [nis]]))
        n = len(self.x)
        cols = [f"x{i + 1}" for i in range(n)] + [f"sd_x{i + 1}" for i in range(n)] + ["nis"]
        return pd.DataFrame(rows, columns=cols)


def augment_input_model(F, B, H, Q_state, R, input_variance, input_measured=None):
    """Augment a state-space model with random-walk input states.

    Returns the matrices ``(F_a, H_a, Q_a, R_a)`` of the model in which the
    unknown inputs ``u`` became states: ``[x; u]+ = [[F, B], [0, I]] [x; u]``.
    If some inputs are also measured, pass ``input_measured`` (boolean mask);
    the corresponding rows are appended to ``H_a`` (their noise variances must
    then be included in ``R``).
    """
    F, B, H = (np.atleast_2d(np.asarray(m, float)) for m in (F, B, H))
    n, m = F.shape[0], B.shape[1]
    Fa = np.block([[F, B], [np.zeros((m, n)), np.eye(m)]])
    Ha = np.hstack([H, np.zeros((H.shape[0], m))])
    if input_measured is not None:
        im = np.flatnonzero(np.asarray(input_measured, bool))
        Hu = np.zeros((len(im), n + m))
        Hu[np.arange(len(im)), n + im] = 1.0
        Ha = np.vstack([Ha, Hu])
    Qa = np.zeros((n + m, n + m))
    Qa[:n, :n] = Q_state
    Qa[n:, n:] = np.diag(np.broadcast_to(np.asarray(input_variance, float), (m,)))
    return Fa, Ha, Qa, np.asarray(R, float)


def exponential_filter(x, alpha: float = 0.2):
    """First-order exponential filter, column by column."""
    x = np.asarray(x, float)
    out = np.empty_like(x)
    out[0] = x[0]
    for k in range(1, len(x)):
        out[k] = alpha * x[k] + (1 - alpha) * out[k - 1]
    return out


def moving_window_reconciliation(A, data: pd.DataFrame, sigma, window: int = 30, step: int | None = None,
                                 measured=None) -> pd.DataFrame:
    """Reconcile window averages of a time series (pseudo steady state).

    The standard deviation of a window mean is ``sigma / sqrt(window)`` when the
    noise is white; serial correlation makes this optimistic, which is why the
    global test statistics are returned for inspection.
    """
    step = step or window
    names = list(data.columns)
    s = np.asarray(sigma, float) / np.sqrt(window)
    rows = []
    for start in range(0, len(data) - window + 1, step):
        seg = data.iloc[start:start + window]
        res = reconcile_linear(A, seg.mean().to_numpy(), s, measured, names=names)
        g, c, flag = res.global_test()
        row = dict(zip(names, res.x_hat))
        row.update({"start": seg.index[0], "end": seg.index[-1], "global_statistic": g, "critical": c,
                    "gross_error": flag})
        rows.append(row)
    return pd.DataFrame(rows)


@dataclass
class ExtendedKalmanFilter:
    """Discrete extended Kalman filter for ``x+ = f(x, u)`` and ``y = h(x)``.

    ``f`` and ``h`` are Python callables; their Jacobians are computed
    numerically unless ``F_jac`` and ``H_jac`` are given. Bounds (``lower``,
    ``upper``) are imposed on every estimate, which keeps concentrations and
    flows physical. Unknown inputs are estimated by including them as
    random-walk states in ``x`` (see :func:`augment_input_model` for the linear
    case).
    """

    f: object
    h: object
    Q: np.ndarray
    R: np.ndarray
    x: np.ndarray
    P: np.ndarray
    F_jac: object = None
    H_jac: object = None
    lower: np.ndarray | None = None
    upper: np.ndarray | None = None
    history: list = field(default_factory=list, repr=False)

    def _jac(self, fun, x, *args):
        from .nonlinear import numerical_jacobian

        return numerical_jacobian(lambda z: fun(z, *args), x)

    def step(self, y, u=None):
        u_args = () if u is None else (u,)
        F = self.F_jac(self.x, *u_args) if self.F_jac else self._jac(self.f, self.x, *u_args)
        self.x = np.asarray(self.f(self.x, *u_args), float)
        self.P = F @ self.P @ F.T + self.Q
        y = np.atleast_1d(np.asarray(y, float))
        ok = np.isfinite(y)
        nis = np.nan
        if ok.any():
            H = (self.H_jac(self.x) if self.H_jac else self._jac(self.h, self.x))[ok]
            innov = y[ok] - np.atleast_1d(self.h(self.x))[ok]
            S = H @ self.P @ H.T + self.R[np.ix_(ok, ok)]
            K = self.P @ H.T @ np.linalg.inv(S)
            self.x = self.x + K @ innov
            I_KH = np.eye(len(self.x)) - K @ H
            self.P = I_KH @ self.P @ I_KH.T + K @ self.R[np.ix_(ok, ok)] @ K.T  # Joseph form
            nis = float(innov @ np.linalg.solve(S, innov))
        if self.lower is not None or self.upper is not None:
            self.x = np.clip(self.x, self.lower if self.lower is not None else -np.inf,
                             self.upper if self.upper is not None else np.inf)
        self.history.append((self.x.copy(), np.sqrt(np.clip(np.diag(self.P), 0, None)), nis))
        return self.x

    def run(self, Y, U=None, names=None) -> pd.DataFrame:
        Y = np.atleast_2d(np.asarray(Y, float))
        if Y.shape[0] == 1 and Y.shape[1] > 1 and np.atleast_1d(self.h(self.x)).size == 1:
            Y = Y.T
        for k in range(Y.shape[0]):
            self.step(Y[k], None if U is None else U[k])
        n = len(self.x)
        names = names or [f"x{i + 1}" for i in range(n)]
        rows = [np.concatenate([x, s, [nis]]) for x, s, nis in self.history[-Y.shape[0]:]]
        return pd.DataFrame(rows, columns=list(names) + [f"sd_{c}" for c in names] + ["nis"])


class MovingHorizonEstimator:
    """Moving-horizon estimation (MHE) for ``x+ = f(x, u) + w``, ``y = h(x) + v``.

    At every time ``k`` the states of the last ``horizon + 1`` samples are
    estimated together by solving the bounded nonlinear least-squares problem

    ``min  |x_{k-N} - xbar|^2_{P^-1} + sum |x_{i+1} - f(x_i, u_i)|^2_{Q^-1} + sum |y_i - h(x_i)|^2_{R^-1}``

    subject to ``lower <= x_i <= upper``: dynamic data reconciliation with the
    model as a soft constraint (Rao, Rawlings and Mayne 2003). The first term,
    the arrival cost, summarises the data before the window; its mean is the
    previous estimate of the first state of the window and its covariance is
    propagated by an extended Kalman filter running alongside. Missing
    measurements (``nan``) are skipped, so slow analysers fit naturally.
    """

    def __init__(self, f, h, Q, R, x0, P0, horizon: int = 15, lower=None, upper=None):
        self.f, self.h = f, h
        self.Q, self.R = np.atleast_2d(Q), np.atleast_2d(R)
        self.N = int(horizon)
        self.x0 = np.asarray(x0, float)
        self.P0 = np.atleast_2d(P0)
        n = self.x0.size
        self.lower = np.full(n, -np.inf) if lower is None else np.asarray(lower, float)
        self.upper = np.full(n, np.inf) if upper is None else np.asarray(upper, float)
        self.LQ = np.linalg.cholesky(np.linalg.inv(self.Q)).T
        self.LR = np.linalg.cholesky(np.linalg.inv(self.R)).T

    def run(self, Y, U=None, names=None) -> pd.DataFrame:
        from scipy.optimize import least_squares

        Y = np.atleast_2d(np.asarray(Y, float))
        T, n = Y.shape[0], self.x0.size
        ekf = ExtendedKalmanFilter(self.f, self.h, self.Q, self.R, self.x0.copy(), self.P0.copy(),
                                   lower=self.lower, upper=self.upper)
        est = np.zeros((T, n))
        Pf = {}                                  # filtered covariance of the EKF at every time
        prior = {0: self.x0.copy()}              # prior mean of the first state of a window
        X = None
        for k in range(T):
            ekf.step(Y[k], None if U is None else U[k])
            Pf[k] = ekf.P.copy()
            s = max(0, k - self.N)
            m = k - s + 1
            xbar = prior.get(s, est[s])
            Pbar = self.P0 if s == 0 else Pf[s - 1] + self.Q
            LP = np.linalg.cholesky(np.linalg.inv(Pbar)).T
            if X is None:
                z0 = np.tile(self.x0, m)
            elif len(X) == m:                    # full window: shift by one, append the EKF estimate
                z0 = np.vstack([X[1:], ekf.x]).ravel()
            else:                                # growing window
                z0 = np.vstack([X, ekf.x]).ravel()
            lo, hi = np.tile(self.lower, m), np.tile(self.upper, m)
            z0 = np.clip(z0, np.where(np.isfinite(lo), lo + 1e-9, lo), np.where(np.isfinite(hi), hi - 1e-9, hi))

            def resid(z, s=s, m=m, xbar=xbar, LP=LP):
                Xw = z.reshape(m, n)
                out = [LP @ (Xw[0] - xbar)]
                for i in range(m):
                    yi = Y[s + i]
                    ok = np.isfinite(yi)
                    if ok.any():
                        r = np.where(ok, yi - np.atleast_1d(self.h(Xw[i])), 0.0)
                        out.append(self.LR @ r)
                    if i < m - 1:
                        ui = () if U is None else (U[s + i + 1],)
                        out.append(self.LQ @ (Xw[i + 1] - np.asarray(self.f(Xw[i], *ui), float)))
                return np.concatenate(out)

            sol = least_squares(resid, z0, bounds=(lo, hi), method="trf", x_scale="jac", max_nfev=200)
            X = sol.x.reshape(m, n)
            est[k] = X[-1]
            if m == self.N + 1:
                prior[s + 1] = X[1].copy()
        names = names or [f"x{i + 1}" for i in range(n)]
        return pd.DataFrame(est, columns=names)
