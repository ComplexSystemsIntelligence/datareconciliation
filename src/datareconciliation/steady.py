"""Steady-state detection.

Steady-state reconciliation is only meaningful on data that come from a steady
operating point. :func:`r_statistic` implements the filtered variance ratio test
of Cao and Rhinehart (1995): the ratio of two variance estimates, one from
deviations around an exponentially filtered mean and one from successive
differences, stays close to one at steady state and grows during transients.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

__all__ = ["r_statistic", "steady_state_mask", "steady_segments"]


def r_statistic(x, l1: float = 0.2, l2: float = 0.1, l3: float = 0.1) -> np.ndarray:
    """Cao--Rhinehart R statistic of a single series (same length as ``x``)."""
    x = np.asarray(x, float)
    n = len(x)
    R = np.full(n, np.nan)
    if n < 3:
        return R
    xf = x[0]
    v2 = 0.0
    d2 = 0.0
    for i in range(1, n):
        v2 = l2 * (x[i] - xf) ** 2 + (1 - l2) * v2
        xf_new = l1 * x[i] + (1 - l1) * xf
        d2 = l3 * (x[i] - x[i - 1]) ** 2 + (1 - l3) * d2
        xf = xf_new
        if i > 10 and d2 > 0:
            R[i] = (2 - l1) * v2 / d2
    return R


def steady_state_mask(data, r_crit: float = 2.0, min_len: int = 1, **kw) -> np.ndarray:
    """True where *all* columns have an R statistic below ``r_crit``.

    ``r_crit`` of about 2 is a common practical choice; with ``l1=0.2,
    l2=l3=0.1`` Cao and Rhinehart report a critical value close to 2 at a
    roughly 5 % level for white noise.
    """
    X = np.atleast_2d(np.asarray(data, float))
    if X.shape[0] == 1:
        X = X.T
    R = np.column_stack([r_statistic(X[:, j], **kw) for j in range(X.shape[1])])
    ok = np.all(R < r_crit, axis=1)
    if min_len > 1:
        out = np.zeros_like(ok)
        run = 0
        for i, v in enumerate(ok):
            run = run + 1 if v else 0
            if run >= min_len:
                out[i - min_len + 1:i + 1] = True
        ok = out
    return ok


def steady_segments(mask) -> pd.DataFrame:
    """Start and end indices of the runs of ``True`` in a boolean mask."""
    mask = np.asarray(mask, bool)
    edges = np.diff(np.concatenate([[0], mask.astype(int), [0]]))
    starts = np.flatnonzero(edges == 1)
    ends = np.flatnonzero(edges == -1) - 1
    return pd.DataFrame({"start": starts, "end": ends, "length": ends - starts + 1})
