"""Linear steady-state data reconciliation.

The problem solved here is the classical weighted least-squares adjustment

.. math::

    \\min_{x_m, x_u} (y - x_m)^T \\Sigma^{-1} (y - x_m)
    \\quad \\text{s.t.} \\quad A_m x_m + A_u x_u + b = 0,

where ``y`` holds the measured values with covariance ``Sigma``, ``x_m`` the
measured and ``x_u`` the unmeasured variables. Unmeasured variables are
eliminated with the QR projection of Crowe, Garcia Campos and Hrymak (1983):
the columns of ``Q2`` span the left null space of ``A_u``, so ``Q2^T A_m x_m +
Q2^T b = 0`` contains only measured variables. The same decomposition tells
which measurements are *redundant* (they appear in the projected constraints)
and which unmeasured variables are *observable* (their value is fixed by the
measurements).
"""
from __future__ import annotations

from dataclasses import dataclass, field

import numpy as np
import pandas as pd
from scipy import linalg, stats

__all__ = ["ReconciliationResult", "ReconciliationError", "Projection", "project", "reconcile_linear", "reconcile",
           "estimate_variances", "check_covariance", "check_consistency"]

_TOL = 1e-9


class ReconciliationError(ValueError):
    """The reconciliation problem has no valid solution (inconsistent constraints,
    an invalid covariance, or a failed bounded solve). The message says why."""


def _pinv_rank(M: np.ndarray, rtol: float | None = None):
    """Pseudo-inverse and rank of a symmetric matrix with one shared tolerance,
    relative to its largest singular value (scale-invariant)."""
    if M.size == 0:
        return np.zeros_like(M), 0
    rtol = max(M.shape) * np.finfo(float).eps * 10 if rtol is None else rtol
    U, sv, Vt = np.linalg.svd(M)
    keep = sv > rtol * (sv[0] if sv.size else 0.0)
    Mi = (Vt[keep].T / sv[keep]) @ U[:, keep].T
    return Mi, int(keep.sum())


def check_covariance(S, name: str = "sigma") -> np.ndarray:
    """Validate a covariance matrix: finite, square, symmetric, positive semidefinite.

    Zero variances are allowed (a value known exactly); negative variances and
    negative eigenvalues are not. Returns the symmetrised matrix.
    """
    S = np.asarray(S, float)
    if S.ndim != 2 or S.shape[0] != S.shape[1]:
        raise ReconciliationError(f"{name}: a covariance must be a square matrix, got shape {S.shape}")
    if not np.all(np.isfinite(S)):
        raise ReconciliationError(f"{name}: covariance contains non-finite values")
    scale = max(float(np.max(np.abs(S))), 1e-300)
    if np.max(np.abs(S - S.T)) > 1e-10 * scale:
        raise ReconciliationError(f"{name}: covariance is not symmetric")
    S = 0.5 * (S + S.T)
    if np.any(np.diag(S) < 0):
        raise ReconciliationError(f"{name}: negative variance on the diagonal")
    if S.size and np.min(np.linalg.eigvalsh(S)) < -1e-10 * scale:
        raise ReconciliationError(f"{name}: covariance is not positive semidefinite "
                                  f"(smallest eigenvalue {np.min(np.linalg.eigvalsh(S)):.3g})")
    return S


def check_consistency(A, b, tol: float = 1e-8) -> float:
    """Largest violation of ``A x + b = 0`` at its least-squares solution, relative
    to the scale of ``b``; raises :class:`ReconciliationError` when the constraints
    contradict each other (no ``x`` satisfies them all). Repeated consistent
    equations are allowed."""
    A, b = np.asarray(A, float), np.asarray(b, float)
    if A.size == 0 or not np.any(b):
        return 0.0
    x = np.linalg.lstsq(A, -b, rcond=None)[0]
    viol = float(np.max(np.abs(A @ x + b)))
    scale = max(float(np.max(np.abs(b))), float(np.max(np.abs(A))) * max(float(np.max(np.abs(x))), 1.0), 1e-300)
    if viol > tol * scale:
        raise ReconciliationError(f"the constraints are inconsistent: no x satisfies A x + b = 0 "
                                  f"(least violation {viol:.3g})")
    return viol


@dataclass
class Projection:
    """Result of eliminating the unmeasured variables from ``A_m x_m + A_u x_u + b = 0``."""

    G: np.ndarray            # projected constraint matrix over the measured variables
    c: np.ndarray            # projected constant term
    Au_pinv: np.ndarray      # pseudo-inverse used to recover the unmeasured variables
    observable_u: np.ndarray  # boolean mask over the unmeasured variables
    redundant_m: np.ndarray   # boolean mask over the measured variables
    P: np.ndarray = None      # projection matrix: rows span the left null space of A_u (G = P A_m)


def _null_basis_rows_zero(M: np.ndarray, tol: float) -> np.ndarray:
    """True for every variable (column of ``M``) that has a zero component in all
    null-space vectors of ``M``, i.e. whose value is fixed by ``M z = rhs``."""
    if M.shape[1] == 0:
        return np.zeros(0, dtype=bool)
    N = linalg.null_space(M, rcond=tol) if M.size else np.eye(M.shape[1])
    if N.size == 0:
        return np.ones(M.shape[1], dtype=bool)
    return np.all(np.abs(N) < 1e-7, axis=1)


def project(A: np.ndarray, measured: np.ndarray, b: np.ndarray | None = None,
            tol: float = _TOL) -> Projection:
    """Crowe's projection: eliminate the unmeasured variables.

    Parameters
    ----------
    A : (n_constraints, n_variables) constraint matrix.
    measured : boolean mask over the variables.
    b : optional constant vector of the constraints ``A x + b = 0``.
    """
    A = np.asarray(A, dtype=float)
    measured = np.asarray(measured, dtype=bool)
    b = np.zeros(A.shape[0]) if b is None else np.asarray(b, dtype=float)
    Am, Au = A[:, measured], A[:, ~measured]
    if Au.shape[1] == 0:
        G, c = Am, b
        Pm = np.eye(A.shape[0])
        Au_pinv = np.zeros((0, A.shape[0]))
    else:
        Q, R, _ = linalg.qr(Au, pivoting=True)
        diag = np.abs(np.diag(R)) if R.size else np.zeros(0)
        rank = int(np.sum(diag > tol * max(1.0, diag.max() if diag.size else 1.0)))
        Q2 = Q[:, rank:]
        Pm = Q2.T
        G, c = Q2.T @ Am, Q2.T @ b
        Au_pinv = linalg.pinv(Au)
    # drop numerically empty rows
    keep = np.linalg.norm(G, axis=1) > 1e-10 if G.size else np.zeros(0, dtype=bool)
    G, c, Pm = G[keep], c[keep], Pm[keep]
    redundant = np.linalg.norm(G, axis=0) > 1e-10 if G.size else np.zeros(int(measured.sum()), dtype=bool)
    observable = _null_basis_rows_zero(Au, tol)
    return Projection(G=G, c=c, Au_pinv=Au_pinv, observable_u=observable, redundant_m=redundant, P=Pm)


@dataclass
class ReconciliationResult:
    """Everything a reconciliation run produces.

    All vectors are over the full variable list (``names``); entries of
    unmeasured variables in ``y`` are ``nan``.
    """

    names: list[str]
    measured: np.ndarray
    y: np.ndarray
    sigma: np.ndarray            # covariance of the measurements (measured x measured)
    x_hat: np.ndarray            # reconciled / estimated values
    cov_hat: np.ndarray          # covariance of x_hat (full size, nan where unobservable)
    observable: np.ndarray       # every variable: measured or observable unmeasured
    redundant: np.ndarray        # measured variables that the constraints can correct
    G: np.ndarray
    c: np.ndarray
    residual: np.ndarray         # projected constraint residual G y + c
    V: np.ndarray                # its covariance G Sigma G^T
    objective: float = field(default=np.nan)
    info: dict = field(default_factory=dict)

    # ---------------------------------------------------------------- derived
    @property
    def dof(self) -> int:
        """Degrees of freedom of the global test: the rank of the residual
        covariance ``V``, computed with the tolerance of its pseudo-inverse. With
        exact constraints and a regular measurement covariance this equals the
        rank of ``G``; with constraint errors (``model_cov``) it can be larger."""
        if self.G.size == 0:
            return 0
        return _pinv_rank(self.V)[1]

    @property
    def adjustment(self) -> np.ndarray:
        """Measurement adjustments ``y - x_hat`` (zero for unmeasured variables)."""
        a = np.zeros(len(self.names))
        a[self.measured] = self.y[self.measured] - self.x_hat[self.measured]
        return a

    @property
    def adjustment_cov(self) -> np.ndarray:
        """Covariance of the adjustments of the measured variables, ``W``."""
        if self.G.size == 0:
            return np.zeros_like(self.sigma)
        S, G = self.sigma, self.G
        Vi = _pinv_rank(self.V)[0]
        return S @ G.T @ Vi @ G @ S

    @property
    def std_hat(self) -> np.ndarray:
        return np.sqrt(np.clip(np.diag(self.cov_hat), 0, None))

    @property
    def std_meas(self) -> np.ndarray:
        s = np.full(len(self.names), np.nan)
        s[self.measured] = np.sqrt(np.diag(self.sigma))
        return s

    def global_test(self, alpha: float = 0.05):
        """Global (chi-square) test of the balance residuals.

        Returns ``(statistic, critical value, gross error suspected)``.
        """
        if self.dof == 0:
            return 0.0, np.nan, False
        gamma = float(self.residual @ _pinv_rank(self.V)[0] @ self.residual)
        crit = float(stats.chi2.ppf(1 - alpha, self.dof))
        return gamma, crit, gamma > crit

    def to_frame(self) -> pd.DataFrame:
        """Tabular summary: measured and reconciled values with their uncertainties."""
        sd_m = self.std_meas
        sd_h = self.std_hat
        with np.errstate(invalid="ignore", divide="ignore"):
            red = np.where(self.measured, 100 * (1 - sd_h / sd_m), np.nan)
        status = np.where(self.measured, np.where(self.redundant_full, "redundant", "nonredundant"),
                          np.where(self.observable, "observable", "unobservable"))
        return pd.DataFrame({
            "measured": self.y,
            "sigma": sd_m,
            "reconciled": np.where(self.observable, self.x_hat, np.nan),
            "sigma_hat": np.where(self.observable, sd_h, np.nan),
            "adjustment": np.where(self.measured, self.adjustment, np.nan),
            "uncertainty_reduction_%": red,
            "status": status,
        }, index=pd.Index(self.names, name="variable"))

    @property
    def redundant_full(self) -> np.ndarray:
        r = np.zeros(len(self.names), dtype=bool)
        r[self.measured] = self.redundant
        return r

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        g, c, flag = self.global_test()
        return (f"ReconciliationResult({len(self.names)} variables, {int(self.measured.sum())} measured, "
                f"global test {g:.2f} vs {c:.2f}{' -> gross error suspected' if flag else ''})")


def _as_cov(sigma, n: int, name: str = "sigma") -> np.ndarray:
    s = np.asarray(sigma, dtype=float)
    if s.ndim <= 1:
        if not np.all(np.isfinite(s)):
            raise ReconciliationError(f"{name}: standard deviations must be finite")
        if np.any(s < 0):
            raise ReconciliationError(f"{name}: standard deviations must not be negative")
        return np.eye(n) * float(s) ** 2 if s.ndim == 0 else np.diag(s ** 2)
    return check_covariance(s, name)


def reconcile_linear(A, y, sigma, measured=None, b=None, names=None, c=None, bounds=None,
                     model_cov=None) -> ReconciliationResult:
    """Reconcile measurements against linear constraints ``A x = c`` (or ``A x + b = 0``).

    Parameters
    ----------
    A : (n_constraints, n_variables) array.
    y : measured values. Either a vector over *all* variables (entries of
        unmeasured variables are ignored, ``nan`` is fine) or over the measured
        ones only.
    sigma : standard deviations (vector) or covariance matrix of the measured
        variables. A vector over all variables is also accepted.
    measured : boolean mask (or index list) of measured variables; default all
        variables whose ``y`` is finite.
    b : constant term of the constraints ``A x + b = 0`` (default zero).
    names : variable names.
    c : right-hand side of the constraints ``A x = c``; the notation of the book.
          Give ``b`` or ``c``, not both.
    bounds : optional ``(lower, upper)`` arrays over all variables (use
          ``-inf``/``inf`` for no bound). When the closed-form solution violates
          a bound, the bounded problem is solved as a quadratic program; the
          reported covariance is that of the unbounded estimate and
          ``info["active"]`` lists the variables at a bound.
    model_cov : optional covariance (matrix) or standard deviations (vector) of
          errors of the constraints themselves, ``A x = c + delta``. The model is
          then not exact: the constraint errors compete with the measurement
          errors, the reconciled values satisfy the constraints only up to the
          estimated ``delta``, and the residual covariance becomes
          ``V = G Sigma G^T + P Sigma_delta P^T``. Supported only when all
          variables are measured and no bounds are given (version 0.3); the
          other combinations raise ``NotImplementedError``.

    Raises
    ------
    ReconciliationError
        For an invalid covariance (non-finite, asymmetric, negative variance,
        not positive semidefinite), for constraints that contradict each other,
        for measurements that the constraints cannot accommodate because some
        variances are zero, and when the bounded problem cannot be solved. A
        result is returned only when it is valid; ``info["max_violation"]``
        reports the largest constraint violation of the returned estimate.
    """
    A = np.asarray(A, dtype=float)
    n = A.shape[1]
    y = np.asarray(y, dtype=float).ravel()
    if measured is None:
        measured = np.isfinite(y) if y.size == n else np.ones(n, dtype=bool)
    measured = np.asarray(measured)
    if measured.dtype != bool:
        m = np.zeros(n, dtype=bool)
        m[measured] = True
        measured = m
    nm = int(measured.sum())
    y_full = np.full(n, np.nan)
    if y.size == n:
        y_full[measured] = y[measured]
    elif y.size == nm:
        y_full[measured] = y
    else:
        raise ValueError("y must have one entry per variable or per measured variable")
    s = np.asarray(sigma, dtype=float)
    if s.ndim == 1 and s.size == n:
        s = s[measured]
    S = _as_cov(s, nm)
    if S.shape != (nm, nm):
        raise ValueError("sigma does not match the number of measured variables")
    if c is not None:
        if b is not None:
            raise ValueError("give b or c, not both")
        b = -np.asarray(c, dtype=float)
    b = np.zeros(A.shape[0]) if b is None else np.asarray(b, dtype=float)
    names = list(names) if names is not None else [f"x{j + 1}" for j in range(n)]
    if not np.all(np.isfinite(y_full[measured])):
        raise ReconciliationError("measured values must be finite")
    if model_cov is not None and (~measured).any():
        raise NotImplementedError("model_cov with unmeasured variables is not supported yet: the uncertainty "
                                  "of the unmeasured variables would ignore the constraint errors")
    if model_cov is not None and bounds is not None:
        raise NotImplementedError("model_cov together with bounds is not supported yet: the bounded solver "
                                  "would enforce the uncertain constraints exactly")
    if model_cov is None:
        check_consistency(A, b)

    P = project(A, measured, b)
    ym = y_full[measured]
    G, c = P.G, P.c
    if G.size:
        r = G @ ym + c
        V = G @ S @ G.T
        if model_cov is not None:
            Sd = _as_cov(model_cov, A.shape[0], "model_cov")
            if Sd.shape != (A.shape[0], A.shape[0]):
                raise ReconciliationError("model_cov must have one entry per constraint")
            V = V + P.P @ Sd @ P.P.T
        Vi, _ = _pinv_rank(V)
        if np.linalg.norm(r - V @ Vi @ r) > 1e-8 * max(np.linalg.norm(r), 1e-300) and np.linalg.norm(r) > 1e-12:
            raise ReconciliationError("the measurements violate constraints that no measurement error can "
                                      "explain (zero variances or deterministic directions); check sigma")
        K = S @ G.T @ Vi
        xm = ym - K @ r
        cov_m = S - K @ G @ S
        obj = float(r @ Vi @ r)
    else:
        r = np.zeros(0)
        V = np.zeros((0, 0))
        xm = ym.copy()
        cov_m = S.copy()
        obj = 0.0

    x_hat = np.full(n, np.nan)
    x_hat[measured] = xm
    cov = np.full((n, n), np.nan)
    im = np.flatnonzero(measured)
    cov[np.ix_(im, im)] = cov_m
    observable = measured.copy()
    if (~measured).any():
        iu = np.flatnonzero(~measured)
        Am = A[:, measured]
        xu = -P.Au_pinv @ (Am @ xm + b)
        M = -P.Au_pinv @ Am
        cov_u = M @ cov_m @ M.T
        cov_um = M @ cov_m
        obs = P.observable_u
        x_hat[iu] = np.where(obs, xu, np.nan)
        observable[iu] = obs
        for a, ia in enumerate(iu):
            if not obs[a]:
                continue
            for bb, ib in enumerate(iu):
                if obs[bb]:
                    cov[ia, ib] = cov_u[a, bb]
            cov[ia, im] = cov_um[a]
            cov[im, ia] = cov_um[a]

    info = {}
    if bounds is not None:
        lo, hi = (np.broadcast_to(np.asarray(v, float), (n,)) for v in bounds)
        xt = np.where(np.isfinite(x_hat), x_hat, 0.0)
        if np.any(xt < lo - 1e-9) or np.any(xt > hi + 1e-9):
            from scipy.optimize import minimize
            Si = linalg.pinv(S)

            def obj_fn(z):
                d = ym - z[measured]
                return float(d @ Si @ d)

            def grad_fn(z):
                g = np.zeros(n)
                g[measured] = -2 * Si @ (ym - z[measured])
                return g

            z0 = np.clip(xt, np.where(np.isfinite(lo), lo, -1e300), np.where(np.isfinite(hi), hi, 1e300))
            cons = [{"type": "eq", "fun": lambda z: A @ z + b, "jac": lambda z: A}]
            bnds = [(None if not np.isfinite(a) else a, None if not np.isfinite(bb_) else bb_) for a, bb_ in zip(lo, hi)]
            sol = minimize(obj_fn, z0, jac=grad_fn, constraints=cons, bounds=bnds, method="SLSQP",
                           options={"maxiter": 500, "ftol": 1e-12})
            z = sol.x
            viol = max(float(np.max(np.abs(A @ z + b))) if A.size else 0.0,
                       float(np.max(np.clip(lo - z, 0, None))), float(np.max(np.clip(z - hi, 0, None))))
            if not sol.success or viol > 1e-6 * max(1.0, float(np.max(np.abs(z)))):
                raise ReconciliationError(f"the bounded reconciliation failed: {sol.message} "
                                          f"(largest violation of constraints or bounds {viol:.3g})")
            x_hat = np.where(observable, z, np.nan)
            obj = float(sol.fun)
            info["active"] = [names[j] for j in range(n) if (np.isfinite(lo[j]) and abs(z[j] - lo[j]) < 1e-6)
                              or (np.isfinite(hi[j]) and abs(z[j] - hi[j]) < 1e-6)]
            info["qp_success"] = bool(sol.success)
        else:
            info["active"] = []
    xv = np.where(np.isfinite(x_hat), x_hat, 0.0)
    info["max_violation"] = float(np.max(np.abs(A @ xv + b))) if (A.size and observable.all()
                                                                  and model_cov is None) else np.nan
    return ReconciliationResult(names=names, measured=measured, y=y_full, sigma=S, x_hat=x_hat,
                                cov_hat=cov, observable=observable, redundant=P.redundant_m,
                                G=G, c=c, residual=r, V=V, objective=obj, info=info)


def reconcile(network, y, sigma, measured=None, bounds=None) -> ReconciliationResult:
    """Convenience wrapper: reconcile flow measurements on a :class:`FlowNetwork`.

    ``y`` and ``sigma`` may be dictionaries keyed by stream name; streams not
    present in ``y`` are treated as unmeasured.
    """
    names = network.stream_names
    if isinstance(y, dict):
        yy = np.array([y.get(s, np.nan) for s in names], dtype=float)
        if isinstance(sigma, dict):
            sg = np.array([sigma.get(s, np.nan) for s in names], dtype=float)
        else:
            sg = np.asarray(sigma, dtype=float)
            if sg.ndim == 0:
                sg = np.full(len(names), float(sg))
        measured = np.isfinite(yy) if measured is None else network.mask(measured)
        return reconcile_linear(network.incidence(), yy, sg, measured, names=names, bounds=bounds)
    if measured is not None and not isinstance(measured, np.ndarray):
        measured = network.mask(measured)
    return reconcile_linear(network.incidence(), y, sigma, measured, names=names, bounds=bounds)


def estimate_variances(A, Y, nonnegative: bool = True, return_rank: bool = False):
    """Indirect estimate of measurement error variances from balance residuals.

    For fully measured linear constraints the residuals ``r = A y`` of steady
    samples have covariance ``A Sigma A^T``. With a diagonal ``Sigma`` this is
    linear in the unknown variances, so they can be fitted by least squares to
    the sample covariance of the residuals (the indirect method of Almasy and
    Mah, 1984). Unlike the direct method (the variance of each signal), the
    result is not inflated by true process variations, because the true values
    satisfy the balances and cancel from ``r``.

    Only as many variances (or combinations of them) can be identified as the
    rank of the linear system that links them to the residual covariance; a
    single balance identifies only the sum of its variances. When the rank is
    smaller than the number of variances a ``UserWarning`` is issued, and with
    ``return_rank=True`` the rank is returned as well.
    """
    import warnings
    from scipy.optimize import nnls

    A = np.asarray(A, float)
    R = np.asarray(Y, float) @ A.T
    C = np.cov(R, rowvar=False)
    m, n = A.shape
    iu = np.triu_indices(m)
    # vec(C)_ij = sum_k A_ik A_jk s_k
    M = np.array([A[i] * A[j] for i, j in zip(*iu)])
    c = np.atleast_2d(C)[iu]
    rank = int(np.linalg.matrix_rank(M))
    if rank < n:
        warnings.warn(f"only {rank} of {n} variances are identifiable from these balances; "
                      "the estimates are one of many solutions", UserWarning, stacklevel=2)
    if nonnegative:
        s, _ = nnls(M, c)
    else:
        s = np.linalg.lstsq(M, c, rcond=None)[0]
    return (s, rank) if return_rank else s
