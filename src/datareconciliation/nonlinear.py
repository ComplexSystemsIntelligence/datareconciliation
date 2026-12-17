"""Nonlinear (including bilinear) steady-state reconciliation.

Component and energy balances multiply flows by compositions or enthalpies, so
the constraints are nonlinear. :func:`reconcile_nonlinear` solves

.. math::

    \\min_x (y - x_m)^T \\Sigma^{-1} (y - x_m) \\quad \\text{s.t.}\\quad f(x) = 0,\\; l \\le x \\le u

with SciPy (SLSQP by default, or successive linearisation), and returns a
:class:`~datareconciliation.linear.ReconciliationResult` whose statistics are
those of the problem linearised at the solution. This is the usual practice in
industrial software and in the VDI 2048 guideline.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
from scipy import optimize

from .linear import ReconciliationResult, reconcile_linear

__all__ = ["numerical_jacobian", "reconcile_nonlinear", "successive_linearization"]


def numerical_jacobian(f: Callable, x: np.ndarray, h: float = 1e-6) -> np.ndarray:
    x = np.asarray(x, float)
    f0 = np.atleast_1d(f(x))
    J = np.zeros((f0.size, x.size))
    for j in range(x.size):
        step = h * max(1.0, abs(x[j]))
        xp = x.copy()
        xp[j] += step
        xm = x.copy()
        xm[j] -= step
        J[:, j] = (np.atleast_1d(f(xp)) - np.atleast_1d(f(xm))) / (2 * step)
    return J


def _linearised_result(f, jac, x, y_full, S, measured, names, info) -> ReconciliationResult:
    """Statistics of the problem linearised at ``x``: f(x) + J (z - x) = 0."""
    J = jac(x) if jac is not None else numerical_jacobian(f, x)
    b = np.atleast_1d(f(x)) - J @ x
    res = reconcile_linear(J, y_full, S, measured, b=b, names=names)
    # keep the nonlinear solution itself, the linear statistics around it
    res.x_hat = np.where(res.observable, x, np.nan)
    res.info.update(info)
    return res


def reconcile_nonlinear(f: Callable, y, sigma, x0, measured=None, bounds=None, jac=None,
                        names=None, method: str = "SLSQP", options: dict | None = None
                        ) -> ReconciliationResult:
    """Reconcile measurements against nonlinear equality constraints ``f(x) = 0``.

    Parameters
    ----------
    f : callable returning the vector of constraint residuals.
    y : measured values over all variables (``nan`` for unmeasured ones).
    sigma : standard deviations over all variables or covariance of measured ones.
    x0 : starting point over all variables (unmeasured ones need sensible guesses).
    bounds : sequence of ``(low, high)`` pairs, e.g. non-negative flows and
        mass fractions between 0 and 1.
    """
    y = np.asarray(y, float)
    n = y.size
    measured = np.isfinite(y) if measured is None else np.asarray(measured, bool)
    s = np.asarray(sigma, float)
    if s.ndim == 1 and s.size == n:
        s = s[measured]
    S = np.diag(s ** 2) if s.ndim == 1 else s
    Si = np.linalg.inv(S)
    ym = y[measured]
    scale = np.sqrt(np.diag(S))

    def obj(x):
        d = ym - x[measured]
        return float(d @ Si @ d)

    def grad(x):
        g = np.zeros(n)
        g[measured] = -2 * Si @ (ym - x[measured])
        return g

    H = np.zeros((n, n))
    H[np.ix_(measured, measured)] = 2 * Si

    def _hess(x):
        return H

    cons = {"type": "eq", "fun": f}
    if jac is not None:
        cons["jac"] = jac
    history = []

    def cb(xk, *args):
        history.append((float(obj(xk)), float(np.max(np.abs(f(xk))))))

    opts = {"maxiter": 500, **(options or {})}
    if method == "SLSQP":
        opts.setdefault("ftol", 1e-12)
    if method == "trust-constr":
        cons = optimize.NonlinearConstraint(f, 0.0, 0.0, jac=jac if jac is not None else "2-point")
        opts.setdefault("gtol", 1e-10)
        opts.setdefault("xtol", 1e-12)
        sol = optimize.minimize(obj, np.asarray(x0, float), jac=grad, hess=lambda x: _hess(x), constraints=[cons],
                                bounds=bounds, method=method, options=opts,
                                callback=lambda xk, state=None: cb(xk))
    else:
        sol = optimize.minimize(obj, np.asarray(x0, float), jac=grad, constraints=[cons], bounds=bounds,
                                method=method, options=opts, callback=cb)
    info = {"success": bool(sol.success), "message": str(sol.message), "nit": int(getattr(sol, "nit", 0)),
            "objective": float(sol.fun), "max_constraint_violation": float(np.max(np.abs(f(sol.x)))),
            "history": history, "method": method}
    del scale
    return _linearised_result(f, jac, sol.x, y, S, measured, names, info)


def successive_linearization(f: Callable, y, sigma, x0, measured=None, jac=None, names=None,
                             max_iter: int = 50, tol: float = 1e-10) -> ReconciliationResult:
    """Successive linearisation (Knepper and Gorman, 1980).

    Each iteration linearises ``f`` at the current estimate and solves the
    linear problem in closed form (Crowe projection). Simple and fast, but
    without bounds.
    """
    y = np.asarray(y, float)
    n = y.size
    measured = np.isfinite(y) if measured is None else np.asarray(measured, bool)
    s = np.asarray(sigma, float)
    if s.ndim == 1 and s.size == n:
        s = s[measured]
    S = np.diag(s ** 2) if s.ndim == 1 else s
    x = np.asarray(x0, float).copy()
    Si = np.linalg.inv(S)
    history = []
    for it in range(max_iter):
        J = jac(x) if jac is not None else numerical_jacobian(f, x)
        b = np.atleast_1d(f(x)) - J @ x
        lin = reconcile_linear(J, y, S, measured, b=b)
        x_new = np.where(np.isfinite(lin.x_hat), lin.x_hat, x)
        step = np.max(np.abs(x_new - x))
        x = x_new
        d = y[measured] - x[measured]
        history.append((float(d @ Si @ d), float(np.max(np.abs(f(x))))))
        if step < tol * max(1.0, np.max(np.abs(x))):
            break
    info = {"success": True, "nit": it + 1, "history": history, "method": "successive linearisation",
            "max_constraint_violation": float(np.max(np.abs(f(x))))}
    return _linearised_result(f, jac, x, y, S, measured, names, info)
