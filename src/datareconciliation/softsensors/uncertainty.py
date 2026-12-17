"""How the uncertainty of the inputs reaches the prediction of a soft sensor.

A prediction ``y = f(x)`` made from measured inputs inherits their errors. To
first order (the law of propagation of uncertainty of the GUM),

    var(y) ~ J Sigma_x J^T,   J = df/dx,

where ``Sigma_x`` is the covariance of the input errors: the raw measurement
covariance for raw inputs, or the much smaller posterior covariance of
reconciliation (:attr:`ReconciliationResult.cov_x`) for reconciled inputs.
:func:`propagate` evaluates the linearised formula and a Monte Carlo check.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

__all__ = ["model_jacobian", "propagate"]


def model_jacobian(predict, x, rel_step: float = 1e-5) -> np.ndarray:
    """Central-difference gradient of a scalar prediction with respect to the inputs."""
    x = np.asarray(x, float)
    J = np.zeros(len(x))
    for j in range(len(x)):
        h = rel_step * max(1.0, abs(x[j]))
        xp, xm = x.copy(), x.copy()
        xp[j] += h
        xm[j] -= h
        J[j] = (np.ravel(predict(xp[None, :]))[0] - np.ravel(predict(xm[None, :]))[0]) / (2 * h)
    return J


def propagate(predict, x, cov, n_mc: int = 0, seed: int | None = 0) -> pd.Series:
    """Standard uncertainty of ``predict(x)`` caused by input errors with covariance ``cov``.

    Returns the prediction, the linearised standard uncertainty ``u_lin`` and,
    with ``n_mc > 0``, the Monte Carlo standard deviation ``u_mc`` and the
    contribution of every input to the linearised variance (``share_*``).
    """
    x = np.asarray(x, float)
    cov = np.atleast_2d(np.asarray(cov, float))
    if cov.shape == (1, len(x)) or cov.ndim == 1:
        cov = np.diag(np.ravel(cov))
    J = model_jacobian(predict, x)
    var = float(J @ cov @ J)
    out = {"prediction": float(np.ravel(predict(x[None, :]))[0]), "u_lin": np.sqrt(var)}
    contrib = J * (cov @ J)
    for j, c in enumerate(contrib):
        out[f"share_{j}"] = float(c / var) if var > 0 else np.nan
    if n_mc:
        rng = np.random.default_rng(seed)
        S = rng.multivariate_normal(x, cov, size=n_mc)
        out["u_mc"] = float(np.std(np.ravel(predict(S)), ddof=1))
    return pd.Series(out)
