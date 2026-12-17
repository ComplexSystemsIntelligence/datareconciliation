"""Bayesian reconciliation: priors, posteriors and bounds.

Classical reconciliation returns the most probable true values given the
measurements and the constraints, under a flat prior. A Bayesian treatment
makes the prior explicit and returns the whole posterior distribution:

* :func:`gaussian_posterior` -- Gaussian prior on all variables, Gaussian
  measurement errors, exact linear constraints: the posterior is Gaussian and
  available in closed form. With an informative prior, variables that are
  unobservable from the measurements get a proper (wide) posterior instead of
  no estimate at all.
* :func:`sample_bounded_posterior` -- the same posterior truncated to bounds
  (non-negative flows, fractions between 0 and 1), sampled by a Gibbs sampler
  on the null space of the constraints. The samples give credible intervals and
  posterior means of variables near their bounds, where the bounded least-squares
  estimate piles up on the bound.
"""
from __future__ import annotations

import numpy as np
from scipy import linalg, stats

__all__ = ["gaussian_posterior", "sample_bounded_posterior"]


def gaussian_posterior(A, y, sigma, measured, prior_mean=None, prior_cov=None, c=None):
    """Posterior mean and covariance of all variables of ``A x = c``.

    Parameters
    ----------
    A : (m, n) constraint matrix; ``c`` its right-hand side (default zero).
    y : measurements over all variables (``nan`` where not measured).
    sigma : measurement standard deviations over all variables.
    measured : boolean mask of the measured variables.
    prior_mean, prior_cov : Gaussian prior of all variables; by default a very
        wide prior (classical reconciliation).

    Returns
    -------
    mean, cov : posterior mean (n,) and covariance (n, n).
    """
    A = np.atleast_2d(np.asarray(A, float))
    n = A.shape[1]
    measured = np.asarray(measured, bool)
    c = np.zeros(A.shape[0]) if c is None else np.asarray(c, float)
    y = np.asarray(y, float)
    s = np.asarray(sigma, float)
    m0 = np.zeros(n) if prior_mean is None else np.asarray(prior_mean, float)
    P0 = np.eye(n) * 1e8 if prior_cov is None else np.asarray(prior_cov, float)
    # 1. measurement update (Kalman form)
    H = np.eye(n)[measured]
    R = np.diag(s[measured] ** 2)
    S = H @ P0 @ H.T + R
    K = P0 @ H.T @ linalg.inv(S)
    m1 = m0 + K @ (y[measured] - H @ m0)
    P1 = P0 - K @ H @ P0
    # 2. condition on the exact constraints
    V = A @ P1 @ A.T
    G = P1 @ A.T @ linalg.pinv(V)
    m2 = m1 - G @ (A @ m1 - c)
    P2 = P1 - G @ A @ P1
    return m2, 0.5 * (P2 + P2.T)


def sample_bounded_posterior(mean, cov, A, lower=None, upper=None, c=None, n_samples: int = 4000,
                             burn: int = 500, seed: int | None = 0):
    """Gibbs samples of a Gaussian posterior on ``A x = c`` truncated to bounds.

    The Gaussian posterior (from :func:`gaussian_posterior`) lives on the affine
    subspace of the constraints. It is parametrised as ``x = mean + N z`` with an
    orthonormal basis ``N`` of the null space of ``A`` restricted to the support
    of ``cov``; ``z`` is Gaussian, and the bounds become linear inequalities on
    ``z``. Each Gibbs step samples one coordinate of ``z`` from its conditional,
    a truncated normal.
    """
    rng = np.random.default_rng(seed)
    mean = np.asarray(mean, float)
    cov = np.asarray(cov, float)
    n = mean.size
    lo = np.full(n, -np.inf) if lower is None else np.broadcast_to(np.asarray(lower, float), (n,))
    hi = np.full(n, np.inf) if upper is None else np.broadcast_to(np.asarray(upper, float), (n,))
    # basis of the directions in which the posterior varies
    w, U = linalg.eigh(cov)
    keep = w > 1e-10 * max(w.max(), 1e-300)
    L = U[:, keep] * np.sqrt(w[keep])          # x = mean + L e, e ~ N(0, I)
    d = L.shape[1]
    # start from a feasible point: the mean clipped into the box and pulled back along L
    e = np.zeros(d)
    x = mean.copy()
    if np.any(x < lo) or np.any(x > hi):
        from scipy.optimize import lsq_linear

        target = np.clip(mean, np.where(np.isfinite(lo), lo + 1e-9, -1e300), np.where(np.isfinite(hi), hi - 1e-9, 1e300))
        e = lsq_linear(L, target - mean).x
        x = mean + L @ e
    out = np.empty((n_samples, n))
    for it in range(burn + n_samples):
        for j in range(d):
            col = L[:, j]
            rest = mean + L @ e - col * e[j]
            # bounds: lo <= rest + col * t <= hi for every variable with col != 0
            with np.errstate(divide="ignore", invalid="ignore"):
                t1 = (lo - rest) / col
                t2 = (hi - rest) / col
            tlo = np.where(col > 0, t1, np.where(col < 0, t2, -np.inf))
            thi = np.where(col > 0, t2, np.where(col < 0, t1, np.inf))
            a, b = np.nanmax(tlo), np.nanmin(thi)
            if a >= b:
                continue
            e[j] = stats.truncnorm.rvs(a, b, random_state=rng)
        if it >= burn:
            out[it - burn] = mean + L @ e
    return out
