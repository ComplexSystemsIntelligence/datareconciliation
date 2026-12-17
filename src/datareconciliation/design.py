"""Measurement network design.

Which streams should be measured, and with which instruments? A candidate
sensor set is judged by

* observability -- can every variable of interest be estimated?
* redundancy    -- how many measurements can be checked against the balances
  (only redundant measurements can be corrected and tested for gross errors)?
* precision     -- the standard deviation of the reconciled key variables;
* cost.

Several operating regimes can be handled at once by evaluating the precision
with the constraint matrix (or linearised model) of each regime, following the
idea of operating-regime-based sensor placement (Dorgo, Haragovics and Abonyi,
2019).
"""
from __future__ import annotations

from itertools import combinations
from typing import Sequence

import numpy as np
import pandas as pd

from .linear import project

__all__ = ["evaluate_sensor_set", "enumerate_sensor_sets", "pareto_front", "greedy_placement", "backward_elimination"]


def _posterior_sd(A, measured, s_all, b=None):
    """Standard deviation of every estimated variable (inf if not observable)."""
    n = A.shape[1]
    P = project(A, measured, b)
    S = np.diag(s_all[measured] ** 2)
    if P.G.size:
        V = P.G @ S @ P.G.T
        K = S @ P.G.T @ np.linalg.pinv(V)
        Cm = S - K @ P.G @ S
    else:
        Cm = S
    sd = np.full(n, np.inf)
    sd[measured] = np.sqrt(np.clip(np.diag(Cm), 0, None))
    if (~measured).any():
        iu = np.flatnonzero(~measured)
        M = -P.Au_pinv @ A[:, measured]
        Cu = M @ Cm @ M.T
        sdu = np.sqrt(np.clip(np.diag(Cu), 0, None))
        sd[iu] = np.where(P.observable_u, sdu, np.inf)
    return sd, P


def evaluate_sensor_set(A, sensors: Sequence[int], sigma, key: Sequence[int] | None = None,
                        regimes: Sequence[np.ndarray] | None = None, cost=None) -> dict:
    """Score one sensor set.

    Parameters
    ----------
    A : constraint matrix (or a list of matrices, one per operating regime, via ``regimes``).
    sensors : indices of measured variables.
    sigma : standard deviation of a measurement of each variable (vector over all variables).
    key : variables whose precision matters (default: all).
    cost : cost of measuring each variable (default 1 each).
    """
    mats = list(regimes) if regimes is not None else [np.asarray(A, float)]
    n = mats[0].shape[1]
    measured = np.zeros(n, bool)
    measured[list(sensors)] = True
    s_all = np.asarray(sigma, float)
    key = np.arange(n) if key is None else np.asarray(key)
    sds = []
    for M in mats:
        sd, P = _posterior_sd(np.asarray(M, float), measured, s_all)
        sds.append(sd)
    sd = np.max(np.vstack(sds), axis=0)  # worst case over regimes
    cost_v = np.ones(n) if cost is None else np.asarray(cost, float)
    obs_key = np.isfinite(sd[key]).all()
    return {
        "sensors": tuple(int(i) for i in sensors),
        "n_sensors": int(measured.sum()),
        "cost": float(cost_v[measured].sum()),
        "observable": bool(obs_key),
        "n_redundant": int(P.redundant_m.sum()),
        "mean_sd_key": float(np.mean(sd[key])) if obs_key else np.inf,
        "max_sd_key": float(np.max(sd[key])) if obs_key else np.inf,
    }


def enumerate_sensor_sets(A, sigma, key=None, cost=None, min_size: int = 1, max_size: int | None = None,
                          regimes=None, max_sets: int = 200_000) -> pd.DataFrame:
    """Exhaustive evaluation of all sensor sets of the given sizes (small networks only)."""
    n = (regimes[0] if regimes is not None else np.asarray(A)).shape[1]
    max_size = n if max_size is None else max_size
    rows, count = [], 0
    for k in range(min_size, max_size + 1):
        for comb in combinations(range(n), k):
            rows.append(evaluate_sensor_set(A, comb, sigma, key, regimes, cost))
            count += 1
            if count >= max_sets:
                break
    df = pd.DataFrame(rows)
    return df[df["observable"]].reset_index(drop=True)


def pareto_front(df: pd.DataFrame, cost: str = "cost", quality: str = "mean_sd_key") -> pd.DataFrame:
    """Non-dominated sensor sets: no other set is both cheaper and more precise."""
    d = df.sort_values([cost, quality]).reset_index(drop=True)
    keep, best = [], np.inf
    for i, row in d.iterrows():
        if row[quality] < best - 1e-12:
            keep.append(i)
            best = row[quality]
    return d.loc[keep].reset_index(drop=True)


def greedy_placement(A, sigma, key=None, cost=None, budget: float | None = None,
                     target_sd: float | None = None, start: Sequence[int] = (), regimes=None) -> pd.DataFrame:
    """Add sensors one by one, each time the one with the best precision gain per cost.

    Stops when the budget is exhausted, the target precision is met, or no
    sensor improves the design. Returns the sequence of designs.
    """
    n = (regimes[0] if regimes is not None else np.asarray(A)).shape[1]
    cost_v = np.ones(n) if cost is None else np.asarray(cost, float)
    chosen = list(start)
    steps = []
    current = evaluate_sensor_set(A, chosen, sigma, key, regimes, cost) if chosen else None
    while True:
        best, best_score = None, -np.inf
        for j in range(n):
            if j in chosen:
                continue
            if budget is not None and cost_v[chosen].sum() + cost_v[j] > budget + 1e-12:
                continue
            ev = evaluate_sensor_set(A, chosen + [j], sigma, key, regimes, cost)
            base = current["mean_sd_key"] if current and np.isfinite(current["mean_sd_key"]) else 1e6
            # unobservable designs are ranked by how many variables become estimable
            if np.isfinite(ev["mean_sd_key"]):
                score = (base - ev["mean_sd_key"]) / cost_v[j]
            else:
                sd, _ = _posterior_sd(np.asarray(regimes[0] if regimes is not None else A, float),
                                      np.isin(np.arange(n), chosen + [j]), np.asarray(sigma, float))
                score = -1e3 + np.isfinite(sd).sum() / cost_v[j]
            if score > best_score:
                best, best_score, best_ev = j, score, ev
        if best is None or (current is not None and np.isfinite(current["mean_sd_key"]) and best_score <= 0):
            break
        chosen.append(best)
        current = best_ev
        steps.append({**current, "added": best})
        if target_sd is not None and current["max_sd_key"] <= target_sd:
            break
    return pd.DataFrame(steps)


def backward_elimination(A, sigma, key=None, cost=None, min_sensors: int | None = None, regimes=None,
                         keep: Sequence[int] = ()) -> pd.DataFrame:
    """Start from all meters and remove, one at a time, the one whose removal hurts least.

    At every step the meter whose removal increases the mean standard deviation
    of the key variables least (per unit of cost saved) is removed, as long as the
    key variables stay observable. For precision objectives this often finds
    better designs than forward selection, which has to choose meters before the
    network is observable. Returns the sequence of designs from the full set down.
    """
    n = (regimes[0] if regimes is not None else np.asarray(A)).shape[1]
    cost_v = np.ones(n) if cost is None else np.asarray(cost, float)
    current = list(range(n))
    steps = [evaluate_sensor_set(A, current, sigma, key, regimes, cost)]
    while True:
        best, best_score = None, np.inf
        for j in current:
            if j in keep:
                continue
            cand = [i for i in current if i != j]
            if not cand:
                continue
            ev = evaluate_sensor_set(A, cand, sigma, key, regimes, cost)
            if not np.isfinite(ev["mean_sd_key"]):
                continue
            score = (ev["mean_sd_key"] - steps[-1]["mean_sd_key"]) / cost_v[j]
            if score < best_score:
                best, best_score, best_ev = j, score, ev
        if best is None or (min_sensors is not None and len(current) <= min_sensors):
            break
        current.remove(best)
        best_ev["removed"] = int(best)
        steps.append(best_ev)
    return pd.DataFrame(steps)
