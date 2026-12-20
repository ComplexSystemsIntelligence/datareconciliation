"""Multi-objective sensor placement for data reconciliation.

The functions of this module formalise the reconciliation-based sensor
placement problem in the spirit of Dörgő and Abonyi (multi-objective optimal
sensor placement for data reconciliation) and Dörgő, Haragovics and Abonyi
(2019):

* the balances, or their local linear models in several operating regimes,
  are the constraints ``A x = 0``;
* a QR decomposition of the constraints gives the structural properties of a
  sensor set -- observability, the degree of redundancy (the number of
  independent checks) and the degree of estimability of each variable (how
  many sensors must fail before it can no longer be computed);
* the *information matrix* of the independent flows integrates the precision
  of the sensors and the structure of the model; its eigenvalues measure the
  precision of the reconciled estimates (A-, D- and E-optimality);
* the *power of the measurement test* measures how well a bias in each
  sensor can be detected;
* the objectives are optimised together by multi-objective metaheuristics:
  NSGA-II (Deb et al., 2002), MOGA (Fonseca and Fleming, 1993) and a
  Pareto-archived simulated annealing (after Kirkpatrick et al., 1983, and
  Suppapitnarm et al., 2000).

A sensor set is a binary vector ``q`` over the variables (1: measured).
Every objective is to be minimised.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from itertools import combinations
from typing import Callable, Sequence

import numpy as np
import pandas as pd
from scipy import linalg, stats

__all__ = ["null_basis", "information_matrix", "placement_criteria", "degree_of_estimability",
           "detection_power", "SensorPlacementProblem", "nondominated", "hypervolume_2d",
           "nsga2", "moga", "mosa", "PlacementResult"]


# ---------------------------------------------------------------- structure
def null_basis(A, tol: float = 1e-10) -> np.ndarray:
    """Orthonormal basis ``N`` of the null space of ``A`` (``A N = 0``).

    Every consistent flow vector is ``x = N z`` for a vector ``z`` of
    ``n - rank(A)`` independent coordinates. Computed from a complete QR
    decomposition of ``A^T`` with column pivoting.
    """
    A = np.atleast_2d(np.asarray(A, float))
    Q, R, _ = linalg.qr(A.T, pivoting=True)
    d = np.abs(np.diag(R)) if R.size else np.zeros(0)
    r = int(np.sum(d > tol * max(1.0, d.max() if d.size else 1.0)))
    return Q[:, r:]


def information_matrix(A, q, sigma, N: np.ndarray | None = None) -> np.ndarray:
    """Fisher information of the independent coordinates ``z`` of the flows.

    With ``x = N z`` and ``y = E_q x + e``, ``cov(e) = diag(sigma_q^2)``, the
    information is ``F = N^T E_q^T Sigma^-1 E_q N``. The covariance of the
    reconciled (and estimated) values of *all* variables is ``N F^-1 N^T``;
    ``F`` is singular exactly when some variable is unobservable.
    """
    A = np.asarray(A, float)
    N = null_basis(A) if N is None else N
    q = np.asarray(q, bool)
    w = 1.0 / np.asarray(sigma, float)[q] ** 2
    Nq = N[q]
    return Nq.T @ (w[:, None] * Nq)


def degree_of_estimability(A, q, j: int, max_order: int = 3) -> int:
    """Smallest number of measured variables whose loss makes variable ``j`` unobservable.

    0: ``j`` is not observable now; 1: observable, but one sensor failure can
    make it unobservable; and so on (the *degree of estimability* of
    Bagajewicz and Sánchez, 1999). Searched exhaustively up to ``max_order``;
    ``max_order + 1`` means "at least that many".
    """
    A = np.asarray(A, float)
    N = null_basis(A)
    q = np.asarray(q, bool)

    def observable(mask):
        # x_j is estimable iff e_j^T N lies in the row space of N[mask]
        Nm = N[mask]
        if Nm.shape[0] == 0:
            return np.allclose(N[j], 0)
        coef, *_ = linalg.lstsq(Nm.T, N[j])
        return np.allclose(Nm.T @ coef, N[j], atol=1e-8)

    if not observable(q):
        return 0
    idx = np.flatnonzero(q)
    for k in range(1, max_order + 1):
        for comb in combinations(idx, k):
            m = q.copy()
            m[list(comb)] = False
            if not observable(m):
                return k
    return max_order + 1


def _projected(A, q, N):
    """G (projected constraints of the measured variables) via the null space."""
    q = np.asarray(q, bool)
    # measured values are consistent iff y_q lies in range(N_q): G = left null space of N_q
    Nq = N[q]
    if Nq.shape[0] == 0:
        return np.zeros((0, 0))
    U = null_basis(Nq.T)              # columns span the left null space of N_q
    return U.T                        # rows: independent checks, G N_q = 0


def detection_power(A, q, sigma, bias: float = 3.0, alpha: float = 0.05,
                    N: np.ndarray | None = None, absolute: bool = False) -> np.ndarray:
    """Power of the measurement test for a bias of ``bias`` standard deviations
    (or of ``bias`` in the units of the variables if ``absolute``).

    For each measured variable ``j`` the standardised adjustment has mean
    ``delta_j = b sqrt(W_jj) / sigma_j^2`` under a bias ``b = bias * sigma_j``,
    where ``W`` is the covariance of the adjustments; the power is
    ``P(|z| > z_c)`` with the Šidák-corrected critical value. A nonredundant
    measurement has power 0. Returns a vector over all variables (nan where not
    measured).
    """
    A = np.asarray(A, float)
    N = null_basis(A) if N is None else N
    q = np.asarray(q, bool)
    s = np.asarray(sigma, float)
    out = np.full(A.shape[1], np.nan)
    if not q.any():
        return out
    G = _projected(A, q, N)
    sq = s[q]
    S = np.diag(sq ** 2)
    if G.shape[0] == 0:
        out[q] = 0.0
        return out
    V = G @ S @ G.T
    W = S @ G.T @ linalg.pinv(V) @ G @ S
    wjj = np.clip(np.diag(W), 0, None)
    m = int(q.sum())
    level = 1.0 - (1.0 - alpha) ** (1.0 / m)
    zc = stats.norm.ppf(1 - level / 2)
    b = np.full(sq.size, float(bias)) if absolute else bias * sq
    delta = b * np.sqrt(wjj) / sq ** 2
    pw = stats.norm.sf(zc - delta) + stats.norm.cdf(-zc - delta)
    pw[wjj < 1e-10 * sq ** 2] = 0.0
    out[q] = pw
    return out


def placement_criteria(A, q, sigma, key: Sequence[int] | None = None, cost=None,
                       bias: float = 3.0, alpha: float = 0.05, N: np.ndarray | None = None,
                       absolute: bool = False) -> dict:
    """All criteria of one sensor set.

    Returns a dict with ``cost``, ``n_sensors``, ``observable`` (all key
    variables estimable), ``redundancy`` (degree of redundancy: rank of the
    projected constraints, the degrees of freedom of the global test),
    ``trace`` (sum of the variances of the key estimates: A-optimality, the
    measure ``J`` of Narasimhan and Jordache), ``logdet`` (``-log det F``:
    D-optimality), ``lambda_min`` (smallest eigenvalue of ``F``:
    E-optimality, the information in the worst-determined direction),
    ``max_sd`` (worst standard deviation of a key variable), ``min_power`` and
    ``mean_power`` (measurement test power over the measured variables, 0 for
    a nonredundant one).
    """
    A = np.asarray(A, float)
    n = A.shape[1]
    N = null_basis(A) if N is None else N
    q = np.asarray(q, bool)
    key = np.arange(n) if key is None else np.asarray(key)
    cost_v = np.ones(n) if cost is None else np.asarray(cost, float)
    F = information_matrix(A, q, sigma, N)
    ev = np.linalg.eigvalsh(F) if F.size else np.zeros(0)
    lam_min = float(ev.min()) if ev.size else 0.0
    out = {"cost": float(cost_v[q].sum()), "n_sensors": int(q.sum())}
    tol = 1e-9 * max(1.0, float(ev.max()) if ev.size else 1.0)
    if lam_min > tol:
        C = N @ np.linalg.solve(F, N.T)
        var = np.clip(np.diag(C), 0, None)
        out.update(observable=True, trace=float(var[key].sum()), max_sd=float(np.sqrt(var[key].max())),
                   logdet=float(-np.sum(np.log(ev))), lambda_min=lam_min)
    else:
        # some direction is not determined; key variables may still be estimable
        Nk = N[key]
        Fp = linalg.pinv(F)
        resid = Nk - Nk @ (Fp @ F) if F.size else Nk
        ok = np.allclose(resid, 0, atol=1e-8)
        if ok:
            var = np.clip(np.einsum("ij,jk,ik->i", Nk, Fp, Nk), 0, None)
            out.update(observable=True, trace=float(var.sum()), max_sd=float(np.sqrt(var.max())))
        else:
            out.update(observable=False, trace=np.inf, max_sd=np.inf)
        out.update(logdet=np.inf, lambda_min=lam_min)
    G = _projected(A, q, N)
    out["redundancy"] = int(G.shape[0])
    pw = detection_power(A, q, sigma, bias, alpha, N, absolute)[q]
    out["min_power"] = float(pw.min()) if pw.size else 0.0
    out["mean_power"] = float(pw.mean()) if pw.size else 0.0
    return out


# ---------------------------------------------------------------- problem
@dataclass
class SensorPlacementProblem:
    """The objectives of a sensor placement problem.

    Parameters
    ----------
    A : constraint matrix, or ``regimes``: a list of matrices (local linear
        models of several operating regimes); a design is then judged by its
        worst regime.
    sigma : standard deviation of a sensor on each variable.
    cost : cost of a sensor on each variable.
    key : variables that must be observable and whose precision counts.
    objectives : names of criteria (see :func:`placement_criteria`); a leading
        ``-`` maximises (e.g. ``"-min_power"``).
    fixed : variables that are always measured (existing meters).
    bias, alpha, absolute : size of the bias for the detection power (in
        standard deviations of each sensor, or in the units of the variables
        if ``absolute``) and level of the measurement test.
    """

    A: np.ndarray | None = None
    sigma: Sequence[float] | None = None
    cost: Sequence[float] | None = None
    key: Sequence[int] | None = None
    objectives: tuple = ("cost", "trace", "-min_power")
    regimes: Sequence[np.ndarray] | None = None
    fixed: Sequence[int] = ()
    bias: float = 3.0
    alpha: float = 0.05
    absolute: bool = False
    _cache: dict = field(default_factory=dict, repr=False)

    def __post_init__(self):
        mats = list(self.regimes) if self.regimes is not None else [np.asarray(self.A, float)]
        self._mats = [np.asarray(M, float) for M in mats]
        self._N = [null_basis(M) for M in self._mats]
        self.n = self._mats[0].shape[1]
        self.sigma = np.ones(self.n) if self.sigma is None else np.asarray(self.sigma, float)
        self.cost = np.ones(self.n) if self.cost is None else np.asarray(self.cost, float)
        self.n_evaluations = 0

    def criteria(self, q) -> dict:
        q = np.asarray(q, bool).copy()
        q[list(self.fixed)] = True
        k = q.tobytes()
        if k not in self._cache:
            self.n_evaluations += 1
            rows = [placement_criteria(M, q, self.sigma, self.key, self.cost, self.bias, self.alpha, N,
                                       self.absolute)
                    for M, N in zip(self._mats, self._N)]
            worst = dict(rows[0])
            for r in rows[1:]:
                for name in ("trace", "max_sd", "logdet"):
                    worst[name] = max(worst[name], r[name])
                for name in ("lambda_min", "min_power", "mean_power", "redundancy"):
                    worst[name] = min(worst[name], r[name])
                worst["observable"] = worst["observable"] and r["observable"]
            self._cache[k] = worst
        return self._cache[k]

    def evaluate(self, q) -> tuple[np.ndarray, bool]:
        """Objective vector (to minimise) and feasibility (key variables observable)."""
        c = self.criteria(q)
        f = []
        for name in self.objectives:
            sign, nm = (-1.0, name[1:]) if name.startswith("-") else (1.0, name)
            f.append(sign * c[nm])
        return np.array(f, float), bool(c["observable"])

    def enumerate(self, min_size: int = 1, max_size: int | None = None) -> pd.DataFrame:
        """Every sensor set of the given sizes (small problems only)."""
        free = [j for j in range(self.n) if j not in set(self.fixed)]
        max_size = len(free) if max_size is None else max_size
        rows = []
        for k in range(min_size, max_size + 1):
            for comb in combinations(free, k):
                q = np.zeros(self.n, bool)
                q[list(comb)] = True
                q[list(self.fixed)] = True
                c = self.criteria(q)
                rows.append({"sensors": tuple(int(i) for i in np.flatnonzero(q)), **c})
        return pd.DataFrame(rows)


# ---------------------------------------------------------------- Pareto tools
def nondominated(F: np.ndarray) -> np.ndarray:
    """Boolean mask of the non-dominated rows of ``F`` (all objectives minimised)."""
    F = np.round(np.asarray(F, float), 9)      # sums of costs differ in the last bit
    keep = np.ones(len(F), bool)
    for i in range(len(F)):
        if not keep[i]:
            continue
        dom = np.all(F <= F[i], axis=1) & np.any(F < F[i], axis=1)
        if dom.any():
            keep[i] = False
    # remove duplicates, keep the first
    _, first = np.unique(F, axis=0, return_index=True)
    dup = np.ones(len(F), bool)
    dup[first] = False
    return keep & ~dup


def hypervolume_2d(F: np.ndarray, ref: Sequence[float]) -> float:
    """Area dominated by the points ``F`` (two objectives, minimised) up to ``ref``."""
    F = np.asarray(F, float)
    F = F[np.all(F < np.asarray(ref), axis=1)]
    if len(F) == 0:
        return 0.0
    F = F[nondominated(F)]
    F = F[np.argsort(F[:, 0])]
    hv, prev = 0.0, ref[1]
    for f0, f1 in F:
        hv += (ref[0] - f0) * (prev - f1)
        prev = f1
    return float(hv)


def _fast_sort(F: np.ndarray, feas: np.ndarray) -> np.ndarray:
    """Pareto ranks with constraint domination (feasible beats infeasible)."""
    n = len(F)
    dom = np.zeros((n, n), bool)
    for i in range(n):
        for j in range(n):
            if i == j:
                continue
            if feas[i] and not feas[j]:
                dom[i, j] = True
            elif feas[i] == feas[j]:
                dom[i, j] = np.all(F[i] <= F[j]) and np.any(F[i] < F[j])
    rank = np.full(n, -1)
    count = dom.sum(axis=0)
    r, front = 0, np.flatnonzero(count == 0)
    while front.size:
        rank[front] = r
        for i in front:
            count[dom[i]] -= 1
        count[front] = -1
        front = np.flatnonzero(count == 0)
        r += 1
    return rank


def _crowding(F: np.ndarray) -> np.ndarray:
    n, m = F.shape
    d = np.zeros(n)
    if n <= 2:
        return np.full(n, np.inf)
    for k in range(m):
        o = np.argsort(F[:, k])
        d[o[0]] = d[o[-1]] = np.inf
        span = F[o[-1], k] - F[o[0], k]
        if span <= 0 or not np.isfinite(span):
            continue
        d[o[1:-1]] += (F[o[2:], k] - F[o[:-2], k]) / span
    return d


@dataclass
class PlacementResult:
    """Outcome of a metaheuristic: the archive of non-dominated feasible designs."""

    designs: list            # list of index tuples
    F: np.ndarray            # objective vectors of the designs
    history: pd.DataFrame    # per generation: evaluations, archive size, hypervolume (if ref given)
    n_evaluations: int

    def to_frame(self, problem: SensorPlacementProblem | None = None) -> pd.DataFrame:
        names = list(problem.objectives) if problem is not None else [f"f{k}" for k in range(self.F.shape[1])]
        df = pd.DataFrame(self.F, columns=names)
        df.insert(0, "sensors", self.designs)
        return df.sort_values(names).reset_index(drop=True)


def _archive_update(arch: dict, q: np.ndarray, f: np.ndarray, feas: bool) -> None:
    if not feas or not np.all(np.isfinite(f)):
        return
    f = np.round(np.asarray(f, float), 9)
    key = tuple(int(i) for i in np.flatnonzero(q))
    for k, g in list(arch.items()):
        if np.all(g <= f) and np.any(g < f):
            return
        if np.all(g == f):
            return
    for k, g in list(arch.items()):
        if np.all(f <= g) and np.any(f < g):
            del arch[k]
    arch[key] = f


def _init_population(problem, size, rng):
    P = rng.random((size, problem.n)) < rng.uniform(0.3, 0.9, size=(size, 1))
    P[0] = True                                         # the fully instrumented plant
    return P


def _mutate(q, rate, rng, fixed):
    flip = rng.random(q.size) < rate
    q = q ^ flip
    q[list(fixed)] = True
    return q


def _history_row(gen, problem, arch, ref):
    row = {"generation": gen, "evaluations": problem.n_evaluations, "archive": len(arch)}
    if ref is not None and arch:
        row["hypervolume"] = hypervolume_2d(np.array(list(arch.values()))[:, :2], ref)
    return row


def nsga2(problem: SensorPlacementProblem, pop_size: int = 40, generations: int = 60,
          crossover: float = 0.9, mutation: float | None = None, seed: int | None = 0,
          ref: Sequence[float] | None = None) -> PlacementResult:
    """NSGA-II of Deb, Pratap, Agarwal and Meyarivan (2002) on binary sensor vectors.

    Binary tournament on (rank, crowding distance), uniform crossover,
    bit-flip mutation, elitist (mu + lambda) survival by non-dominated sorting
    with constraint domination: a design that leaves a key variable
    unobservable loses against every observable design.
    """
    rng = np.random.default_rng(seed)
    mutation = 1.0 / problem.n if mutation is None else mutation
    P = _init_population(problem, pop_size, rng)
    evals = [problem.evaluate(q) for q in P]
    F = np.array([e[0] for e in evals]); feas = np.array([e[1] for e in evals])
    F[~np.isfinite(F)] = 1e12
    arch, hist = {}, []
    for q, f, ok in zip(P, F, feas):
        _archive_update(arch, q, f, ok)
    rank = _fast_sort(F, feas); crowd = _crowding(F)
    for gen in range(generations):
        children = []
        while len(children) < pop_size:
            pa = []
            for _ in range(2):
                i, j = rng.integers(pop_size, size=2)
                better = i if (rank[i], -crowd[i]) < (rank[j], -crowd[j]) else j
                pa.append(P[better])
            if rng.random() < crossover:
                m = rng.random(problem.n) < 0.5
                c1, c2 = np.where(m, pa[0], pa[1]), np.where(m, pa[1], pa[0])
            else:
                c1, c2 = pa[0].copy(), pa[1].copy()
            children += [_mutate(c1, mutation, rng, problem.fixed), _mutate(c2, mutation, rng, problem.fixed)]
        Q = np.array(children[:pop_size])
        ev = [problem.evaluate(q) for q in Q]
        FQ = np.array([e[0] for e in ev]); fQ = np.array([e[1] for e in ev])
        FQ[~np.isfinite(FQ)] = 1e12
        for q, f, ok in zip(Q, FQ, fQ):
            _archive_update(arch, q, f, ok)
        R = np.vstack([P, Q]); FR = np.vstack([F, FQ]); fR = np.concatenate([feas, fQ])
        rR = _fast_sort(FR, fR)
        sel = []
        for r in range(rR.max() + 1):
            idx = np.flatnonzero(rR == r)
            if len(sel) + len(idx) <= pop_size:
                sel += list(idx)
            else:
                cd = _crowding(FR[idx])
                sel += list(idx[np.argsort(-cd)][: pop_size - len(sel)])
                break
        sel = np.array(sel)
        P, F, feas = R[sel], FR[sel], fR[sel]
        rank = rR[sel]; crowd = _crowding(F)
        hist.append(_history_row(gen + 1, problem, arch, ref))
    return _result(arch, hist, problem)


def moga(problem: SensorPlacementProblem, pop_size: int = 40, generations: int = 60,
         crossover: float = 0.9, mutation: float | None = None, sigma_share: float = 0.1,
         seed: int | None = 0, ref: Sequence[float] | None = None) -> PlacementResult:
    """Multi-objective GA of Fonseca and Fleming (1993).

    The rank of a design is one plus the number of designs that dominate it;
    fitness is assigned by rank and shared among designs that are closer than
    ``sigma_share`` in the normalised objective space; parents are chosen by
    stochastic universal sampling; the population is replaced by the children
    (no elitism -- the non-dominated designs are kept in an external archive).
    """
    rng = np.random.default_rng(seed)
    mutation = 1.0 / problem.n if mutation is None else mutation
    P = _init_population(problem, pop_size, rng)
    arch, hist = {}, []
    for gen in range(generations):
        ev = [problem.evaluate(q) for q in P]
        F = np.array([e[0] for e in ev]); feas = np.array([e[1] for e in ev])
        F[~np.isfinite(F)] = 1e12
        for q, f, ok in zip(P, F, feas):
            _archive_update(arch, q, f, ok)
        # Fonseca-Fleming rank with constraint domination
        n = len(F)
        r = np.ones(n)
        for i in range(n):
            for j in range(n):
                if i != j and ((feas[j] and not feas[i]) or
                               (feas[i] == feas[j] and np.all(F[j] <= F[i]) and np.any(F[j] < F[i]))):
                    r[i] += 1
        order = np.argsort(r)
        fit = np.empty(n)
        # linear fitness by rank, averaged over equal ranks
        lin = np.linspace(2.0, 0.0, n)
        fit[order] = lin
        for val in np.unique(r):
            m = r == val
            fit[m] = fit[m].mean()
        # sharing within a rank
        G = F.copy()
        lo, hi = G.min(0), G.max(0)
        Gn = (G - lo) / np.where(hi > lo, hi - lo, 1.0)
        D = np.sqrt(((Gn[:, None, :] - Gn[None, :, :]) ** 2).sum(-1))
        sh = np.where((D < sigma_share) & (r[:, None] == r[None, :]), 1 - D / sigma_share, 0.0).sum(1)
        fit = fit / np.maximum(sh, 1.0)
        # stochastic universal sampling
        p = fit / fit.sum()
        cum = np.cumsum(p)
        pts = (rng.random() + np.arange(pop_size)) / pop_size
        parents = P[np.searchsorted(cum, pts).clip(0, n - 1)]
        rng.shuffle(parents)
        children = []
        for k in range(0, pop_size, 2):
            a, b = parents[k], parents[(k + 1) % pop_size]
            if rng.random() < crossover:
                cut = rng.integers(1, problem.n)
                a, b = np.r_[a[:cut], b[cut:]], np.r_[b[:cut], a[cut:]]
            children += [_mutate(a.copy(), mutation, rng, problem.fixed),
                         _mutate(b.copy(), mutation, rng, problem.fixed)]
        P = np.array(children[:pop_size])
        hist.append(_history_row(gen + 1, problem, arch, ref))
    return _result(arch, hist, problem)


def mosa(problem: SensorPlacementProblem, iterations: int = 2400, t0: float = 1.0, t_end: float = 1e-3,
         restarts: int = 4, seed: int | None = 0, ref: Sequence[float] | None = None,
         report_every: int = 40) -> PlacementResult:
    """Pareto-archived multi-objective simulated annealing.

    A single design moves by flipping one sensor. A move that the current
    design does not dominate is accepted; otherwise it is accepted with
    probability ``exp(-Delta / T)``, where ``Delta`` is the largest normalised
    deterioration of an objective and ``T`` falls geometrically from ``t0`` to
    ``t_end``. Every accepted feasible design is offered to the archive of
    non-dominated designs; the walk restarts ``restarts`` times from a random
    archive member to spread along the front (after Suppapitnarm et al., 2000).
    """
    rng = np.random.default_rng(seed)
    per = iterations // max(restarts, 1)
    arch, hist = {}, []
    q = np.ones(problem.n, bool)
    f, ok = problem.evaluate(q)
    _archive_update(arch, q, f, ok)
    scale = np.abs(f) + 1e-9
    step = 0
    for rs in range(max(restarts, 1)):
        if rs and arch:
            key = list(arch)[rng.integers(len(arch))]
            q = np.zeros(problem.n, bool); q[list(key)] = True
            f, ok = problem.evaluate(q)
        for it in range(per):
            T = t0 * (t_end / t0) ** (it / max(per - 1, 1))
            q2 = q.copy()
            j = rng.integers(problem.n)
            if j in set(problem.fixed):
                continue
            q2[j] = ~q2[j]
            f2, ok2 = problem.evaluate(q2)
            if not np.all(np.isfinite(f2)):
                ok2 = False
            if ok2 and not ok:
                accept = True
            elif ok and not ok2:
                accept = rng.random() < 0.1 * T / t0
            else:
                fin = np.isfinite(f2) & np.isfinite(f)
                with np.errstate(invalid="ignore"):
                    delta = float(np.max(((f2 - f) / scale)[fin])) if fin.any() else 0.0
                accept = delta <= 0 or rng.random() < np.exp(-delta / T)
            if accept:
                q, f, ok = q2, f2, ok2
                _archive_update(arch, q, f, ok)
            step += 1
            if step % report_every == 0:
                hist.append(_history_row(step, problem, arch, ref))
    return _result(arch, hist, problem)


def _result(arch, hist, problem) -> PlacementResult:
    designs = list(arch)
    F = np.array([arch[k] for k in designs]) if designs else np.zeros((0, len(problem.objectives)))
    return PlacementResult(designs=designs, F=F, history=pd.DataFrame(hist), n_evaluations=problem.n_evaluations)
