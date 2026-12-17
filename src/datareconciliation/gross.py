"""Gross error detection and identification.

All tests work on the projected balance residual ``r = G y + c`` of a linear
(or linearised) reconciliation problem, whose covariance is ``V = G Sigma G^T``.

* global test      -- one chi-square statistic for the whole network;
* nodal test       -- one standardised statistic per (projected) constraint;
* measurement test -- one standardised statistic per adjusted measurement;
* GLR test         -- likelihood ratio for a bias in a sensor or a leak in a unit;
* serial elimination -- the classical strategy that removes the most suspect
  measurement, reconciles again and repeats until the global test is passed.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import linalg, stats

from .linear import ReconciliationResult, reconcile_linear

__all__ = ["sidak", "global_test", "nodal_test", "measurement_test", "glr_test",
           "serial_elimination", "GrossErrorReport", "power_simulation"]


def sidak(alpha: float, m: int) -> float:
    """Sidak-corrected level for ``m`` simultaneous tests (overall level ``alpha``)."""
    return 1.0 - (1.0 - alpha) ** (1.0 / max(int(m), 1))


def global_test(res: ReconciliationResult, alpha: float = 0.05) -> dict:
    gamma, crit, flag = res.global_test(alpha)
    p = float(stats.chi2.sf(gamma, res.dof)) if res.dof else 1.0
    return {"statistic": gamma, "critical": crit, "dof": res.dof, "p_value": p, "gross_error": flag}


def nodal_test(res: ReconciliationResult, alpha: float = 0.05) -> pd.DataFrame:
    """Standardised projected constraint residuals ``r_i / sqrt(V_ii)``."""
    if res.residual.size == 0:
        return pd.DataFrame(columns=["residual", "z", "critical", "suspect"])
    z = res.residual / np.sqrt(np.diag(res.V))
    a = sidak(alpha, len(z))
    crit = stats.norm.ppf(1 - a / 2)
    return pd.DataFrame({"residual": res.residual, "z": z, "critical": crit, "suspect": np.abs(z) > crit},
                        index=pd.Index([f"r{i + 1}" for i in range(len(z))], name="constraint"))


def measurement_test(res: ReconciliationResult, alpha: float = 0.05) -> pd.DataFrame:
    """Measurement test of Mah and Tamhane: standardised adjustments.

    Only redundant measurements can be tested (the adjustment of a
    non-redundant measurement is always zero).
    """
    a = res.adjustment[res.measured]
    W = res.adjustment_cov
    d = np.sqrt(np.clip(np.diag(W), 0, None))
    with np.errstate(invalid="ignore", divide="ignore"):
        z = np.where(d > 1e-12, a / d, 0.0)
    m = int(res.redundant.sum())
    crit = stats.norm.ppf(1 - sidak(alpha, m) / 2)
    names = [n for n, f in zip(res.names, res.measured) if f]
    return pd.DataFrame({"adjustment": a, "sd_adjustment": d, "z": z, "critical": crit,
                         "suspect": (np.abs(z) > crit) & res.redundant},
                        index=pd.Index(names, name="variable"))


def glr_test(res: ReconciliationResult, A: np.ndarray | None = None, leaks: bool = False,
             alpha: float = 0.05) -> pd.DataFrame:
    """Generalised likelihood ratio test for biases (and optionally leaks).

    For a fault signature ``f`` (in the projected residual space) the statistic
    is ``T = (f^T V^-1 r)^2 / (f^T V^-1 f)`` and the estimated magnitude is
    ``(f^T V^-1 r) / (f^T V^-1 f)``. A bias in measurement ``j`` has signature
    ``G e_j``. A leak from unit ``k`` needs the original constraint matrix ``A``
    and the projection; here a leak is modelled as an additional unmeasured
    outflow of unit ``k``, so its signature is ``-Q2^T e_k``, which we recover
    as the change of the residual when ``A`` gets that extra column.
    """
    Vi = linalg.pinv(res.V)
    rows, sigs = [], []
    mnames = [n for n, f in zip(res.names, res.measured) if f]
    for j, name in enumerate(mnames):
        f = res.G[:, j]
        if np.linalg.norm(f) > 1e-12:
            rows.append(("bias", name))
            sigs.append(f)
    if leaks:
        if A is None:
            raise ValueError("leak hypotheses need the constraint matrix A")
        from .linear import project

        A = np.asarray(A, float)
        for k in range(A.shape[0]):
            e = np.zeros(A.shape[0])
            e[k] = -1.0
            Ap = np.column_stack([A, e])
            mp = np.append(res.measured, True)  # treat the leak as a measured zero flow
            P = project(Ap, mp)
            f = P.G[:, -1] if P.G.shape[0] == res.G.shape[0] else None
            if f is not None and np.linalg.norm(f) > 1e-12:
                rows.append(("leak", f"unit {k + 1}"))
                sigs.append(f)
    out = []
    for (kind, name), f in zip(rows, sigs):
        num = float(f @ Vi @ res.residual)
        den = float(f @ Vi @ f)
        out.append((kind, name, num ** 2 / den, num / den))
    df = pd.DataFrame(out, columns=["type", "location", "statistic", "magnitude"])
    crit = stats.chi2.ppf(1 - sidak(alpha, max(len(df), 1)), 1)
    df["critical"] = crit
    df["suspect"] = df["statistic"] > crit
    return df.sort_values("statistic", ascending=False).reset_index(drop=True)


@dataclass
class GrossErrorReport:
    suspects: list[str]
    result: ReconciliationResult
    history: pd.DataFrame

    def __repr__(self) -> str:  # pragma: no cover
        return f"GrossErrorReport(suspects={self.suspects})"


def serial_elimination(A, y, sigma, measured=None, names=None, alpha: float = 0.05,
                       max_removals: int | None = None) -> GrossErrorReport:
    """Serial elimination with the global test as stopping rule.

    While the global test fails, the measurement with the largest measurement
    test statistic is declared suspect, treated as unmeasured, and the problem
    is reconciled again. Measurements whose removal would make the network
    unobservable are never removed.
    """
    res = reconcile_linear(A, y, sigma, measured, names=names)
    measured = res.measured.copy()
    S_full = np.full(len(res.names), np.nan)
    S_full[measured] = np.sqrt(np.diag(res.sigma))
    y_full = res.y.copy()
    suspects, hist = [], []
    limit = max_removals if max_removals is not None else int(measured.sum())
    while True:
        g = global_test(res, alpha)
        hist.append({"step": len(suspects), "removed": suspects[-1] if suspects else "",
                     "global_statistic": g["statistic"], "critical": g["critical"], "dof": g["dof"]})
        if not g["gross_error"] or len(suspects) >= limit:
            break
        mt = measurement_test(res, alpha)
        mt = mt[res.redundant]
        order = mt["z"].abs().sort_values(ascending=False).index
        removed = False
        for cand in order:
            j = res.names.index(cand)
            trial = measured.copy()
            trial[j] = False
            r2 = reconcile_linear(A, y_full, S_full, trial, names=res.names)
            if r2.observable[j]:
                suspects.append(cand)
                measured, res = trial, r2
                removed = True
                break
        if not removed:
            break
    return GrossErrorReport(suspects=suspects, result=res, history=pd.DataFrame(hist))


def power_simulation(A, x_true, sigma, measured, bias_index: int, bias: float, n: int = 500,
                     alpha: float = 0.05, seed: int | None = 0) -> dict:
    """Monte Carlo estimate of the detection power and of the correct
    identification rate of the measurement test for one bias."""
    rng = np.random.default_rng(seed)
    x_true = np.asarray(x_true, float)
    s = np.asarray(sigma, float)
    measured = np.asarray(measured, bool)
    names = [f"x{j + 1}" for j in range(len(x_true))]
    det = ident = 0
    for _ in range(n):
        y = x_true + rng.normal(0, s)
        y[bias_index] += bias
        res = reconcile_linear(A, y, s, measured, names=names)
        if res.global_test(alpha)[2]:
            det += 1
        mt = measurement_test(res, alpha)
        if mt["suspect"].any() and mt["z"].abs().idxmax() == names[bias_index]:
            ident += 1
    return {"power_global": det / n, "correct_identification": ident / n}
