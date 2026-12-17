"""Parameter estimation with reconciled data (errors-in-variables).

When the measurements that feed a model fit are noisy, ordinary regression,
which treats the inputs as exact, gives biased parameters. The
errors-in-variables (EIV) formulation treats every measured variable of every
sample as uncertain and estimates the true values and the parameters together:

    min_{theta, x_1..x_N}  sum_k (y_k - x_k)^T Sigma^-1 (y_k - x_k)
    subject to  f(x_k, theta) = 0  for every sample k,

which is data reconciliation of all samples at once with the parameters as
shared unmeasured variables (Kim, Liebman and Edgar 1990). The package solves it
by profiling: for a given ``theta`` every sample is reconciled on its own, and
the sum of the reconciliation objectives is minimised over ``theta``.
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
from scipy import optimize

from .nonlinear import reconcile_nonlinear, successive_linearization

__all__ = ["EIVResult", "errors_in_variables", "profile_objective"]


@dataclass
class EIVResult:
    theta: np.ndarray
    theta_sd: np.ndarray
    X: np.ndarray                      # reconciled values of all samples
    objective: float
    info: dict = field(default_factory=dict)


def _reconcile_all(f, Y, sigma, theta, measured, solver):
    X, obj = np.empty_like(Y), 0.0
    for k, y in enumerate(Y):
        g = lambda x, th=theta: np.atleast_1d(f(x, th))
        if solver == "linearisation":
            r = successive_linearization(g, y, sigma, np.where(np.isfinite(y), y, 0.0), measured=measured)
        else:
            r = reconcile_nonlinear(g, y, sigma, np.where(np.isfinite(y), y, 0.0), measured=measured)
        X[k] = r.x_hat
        d = (y[measured] - r.x_hat[measured]) / np.asarray(sigma)[measured]
        obj += float(d @ d)
    return X, obj


def profile_objective(f, Y, sigma, theta, measured=None, solver: str = "linearisation") -> float:
    """Sum of the reconciliation objectives of all samples for fixed parameters."""
    Y = np.atleast_2d(np.asarray(Y, float))
    measured = np.isfinite(Y[0]) if measured is None else np.asarray(measured, bool)
    return _reconcile_all(f, Y, sigma, np.atleast_1d(theta), measured, solver)[1]


def errors_in_variables(f, Y, sigma, theta0, measured=None, solver: str = "linearisation",
                        bounds=None) -> EIVResult:
    """Errors-in-variables estimation of ``theta`` in ``f(x, theta) = 0``.

    Parameters
    ----------
    f : callable ``f(x, theta)`` returning the constraint residuals of one sample.
    Y : array (N, n) of measurements (``nan`` for unmeasured variables).
    sigma : standard deviations of the measurements (vector over the variables).
    theta0 : starting values of the parameters.

    The standard deviations of the parameters come from the curvature of the
    profile objective (twice the inverse Hessian, since the objective is a sum
    of squared standardised residuals).
    """
    Y = np.atleast_2d(np.asarray(Y, float))
    measured = np.isfinite(Y[0]) if measured is None else np.asarray(measured, bool)
    sigma = np.asarray(sigma, float)
    fun = lambda th: _reconcile_all(f, Y, sigma, np.atleast_1d(th), measured, solver)[1]
    sol = optimize.minimize(fun, np.atleast_1d(np.asarray(theta0, float)), method="Nelder-Mead" if bounds is None
                            else "L-BFGS-B", bounds=bounds,
                            options={"xatol": 1e-7, "fatol": 1e-9, "maxiter": 2000} if bounds is None else None)
    th = np.atleast_1d(sol.x)
    # numerical Hessian of the profile objective
    p = th.size
    Hs = np.zeros((p, p))
    h = 1e-3 * np.maximum(np.abs(th), 1e-3)
    f0 = fun(th)
    for i in range(p):
        for j in range(i, p):
            ei, ej = np.eye(p)[i] * h[i], np.eye(p)[j] * h[j]
            fpp, fpm = fun(th + ei + ej), fun(th + ei - ej)
            fmp, fmm = fun(th - ei + ej), fun(th - ei - ej)
            Hs[i, j] = Hs[j, i] = (fpp - fpm - fmp + fmm) / (4 * h[i] * h[j])
    try:
        cov = 2.0 * np.linalg.inv(Hs)
        sd = np.sqrt(np.clip(np.diag(cov), 0, None))
    except np.linalg.LinAlgError:
        sd = np.full(p, np.nan)
    X, obj = _reconcile_all(f, Y, sigma, th, measured, solver)
    return EIVResult(theta=th, theta_sd=sd, X=X, objective=obj, info={"success": bool(sol.success), "nit": sol.nit})
