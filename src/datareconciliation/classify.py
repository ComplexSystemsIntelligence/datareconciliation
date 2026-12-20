"""Observability and redundancy of the variables of a linear model.

Which variables can be computed, and which can be corrected, depends only on
the structure of the model and on the choice of the measured variables, not on
the measured values. Two equivalent methods are provided.

*Algebraic* (Crowe 1989; Sánchez and Romagnoli 1996): an unmeasured variable
is observable when it has a zero component in every vector of the null space
of :math:`\\mathbf{A}_u`; a measured variable is redundant when its column of
the projected constraint matrix :math:`\\mathbf{P}\\mathbf{A}_x` is not zero.

*Graph-based* (Václavek 1969; Mah 1990): for flow networks, an unmeasured
stream is observable when it does not lie on a cycle of the graph of the
unmeasured streams (the environment node included); a measured stream is
redundant when it survives the merging of the nodes connected by unmeasured
streams, i.e. when its two ends do not fall into the same merged node.

Measured variables whose columns of :math:`\\mathbf{P}\\mathbf{A}_x` are
parallel form an *equivalent set*: a gross error in any of them produces the
same residuals, so the tests can detect it but cannot tell which member of the
set is at fault (two meters in series are the classic case).
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy import linalg

from .linear import project

__all__ = ["Classification", "classify", "classify_graph", "equivalent_sets", "bias_circuits",
           "equivalency_classes"]


@dataclass
class Classification:
    """Class of every variable: ``redundant``, ``nonredundant`` (measured),
    ``observable``, ``unobservable`` (unmeasured)."""

    names: list[str]
    classes: list[str]

    def __getitem__(self, name: str) -> str:
        return self.classes[self.names.index(name)]

    def to_dict(self) -> dict:
        return dict(zip(self.names, self.classes))

    def to_frame(self) -> pd.DataFrame:
        return pd.DataFrame({"class": self.classes}, index=pd.Index(self.names, name="variable"))

    def of(self, kind: str) -> list[str]:
        """Names of the variables of one class."""
        return [n for n, c in zip(self.names, self.classes) if c == kind]

    def counts(self) -> pd.Series:
        return pd.Series(self.classes).value_counts().reindex(
            ["redundant", "nonredundant", "observable", "unobservable"], fill_value=0)


def classify(A, measured, names=None, tol: float = 1e-9) -> Classification:
    """Algebraic classification of the variables of ``A x = c``.

    Parameters
    ----------
    A : array (m, n)
        Constraint (incidence) matrix.
    measured : boolean mask (n,) or list of names
        The measured variables.
    names : list of str, optional
        Variable names (default ``x1 ... xn``).

    Examples
    --------
    >>> from datareconciliation.benchmarks import teaching_plant
    >>> net, _ = teaching_plant()
    >>> c = classify(net.incidence(), net.mask(["F1", "F4"]), net.stream_names)
    >>> c["F7"], c["F2"], c["F1"]
    ('observable', 'unobservable', 'nonredundant')
    """
    A = np.asarray(A, float)
    n = A.shape[1]
    names = list(names) if names is not None else [f"x{j + 1}" for j in range(n)]
    mask = _mask(measured, names)
    pr = project(A, mask, tol=tol)
    classes = [""] * n
    im = np.flatnonzero(mask)
    iu = np.flatnonzero(~mask)
    for k, j in enumerate(im):
        classes[j] = "redundant" if pr.redundant_m[k] else "nonredundant"
    for k, j in enumerate(iu):
        classes[j] = "observable" if pr.observable_u[k] else "unobservable"
    return Classification(names, classes)


def classify_graph(net, measured) -> Classification:
    """Graph-based classification of the streams of a :class:`FlowNetwork`.

    Unmeasured streams on a cycle of the unmeasured subgraph (environment
    included) are unobservable; measured streams whose two ends merge into one
    node when the nodes joined by unmeasured streams are merged are
    nonredundant.
    """
    import networkx as nx

    names = net.stream_names
    mset = set(measured if not isinstance(measured, np.ndarray) else np.array(names)[measured])
    g = nx.MultiGraph()
    g.add_nodes_from(net.unit_names + ["ENV"])
    for s, (a, b) in net.streams.items():
        if s not in mset:
            g.add_edge(a, b, key=s)
    # an edge lies on a cycle iff it is not a bridge (parallel edges are cycles too)
    bridges = set()
    simple = nx.Graph()
    simple.add_nodes_from(g.nodes)
    multi = {}
    for a, b, k in g.edges(keys=True):
        e = frozenset((a, b))
        multi[e] = multi.get(e, 0) + 1
        simple.add_edge(a, b)
    for a, b in nx.bridges(simple):
        if multi[frozenset((a, b))] == 1:
            bridges.add(frozenset((a, b)))
    comp = {}
    for i, cc in enumerate(nx.connected_components(g)):
        for v in cc:
            comp[v] = i
    classes = []
    for s, (a, b) in net.streams.items():
        if s in mset:
            classes.append("nonredundant" if comp[a] == comp[b] else "redundant")
        else:
            loop = a == b
            classes.append("observable" if (frozenset((a, b)) in bridges and not loop) else "unobservable")
    return Classification(names, classes)


def equivalent_sets(A, measured, names=None, tol: float = 1e-8) -> list[list[str]]:
    """Groups of redundant measured variables that gross-error tests cannot tell apart.

    Two measured variables are equivalent when their columns of the projected
    constraint matrix are parallel. Only groups of two or more are returned.
    """
    A = np.asarray(A, float)
    names = list(names) if names is not None else [f"x{j + 1}" for j in range(A.shape[1])]
    mask = _mask(measured, names)
    pr = project(A, mask)
    G = pr.G
    mnames = [n for n, m in zip(names, mask) if m]
    if G.size == 0:
        return []
    cols = []
    for k in range(G.shape[1]):
        v = G[:, k]
        nv = linalg.norm(v)
        cols.append(v / nv if nv > tol else None)
    groups, used = [], set()
    for i in range(len(cols)):
        if cols[i] is None or i in used:
            continue
        grp = [i]
        for j in range(i + 1, len(cols)):
            if cols[j] is not None and j not in used and abs(abs(cols[i] @ cols[j]) - 1) < tol:
                grp.append(j)
        if len(grp) > 1:
            used.update(grp)
            groups.append([mnames[k] for k in grp])
    return groups


def bias_circuits(A, measured=None, names=None, max_size: int | None = None,
                  tol: float = 1e-8) -> list[list[str]]:
    """Minimal sets of measured variables whose bias signatures are dependent.

    The signature of a bias in measurement ``j`` is the column ``G e_j`` of the
    projected constraint matrix. A *circuit* is a minimal set of columns that
    is linearly dependent; in a flow network it is a cycle of the process graph
    (Narasimhan and Jordache, 1999, Example 7-9). Biases on any ``c - 1``
    streams of a circuit of size ``c`` produce the same residuals as suitable
    biases on any other ``c - 1`` of them, so they cannot be told apart.
    """
    from itertools import combinations

    A = np.asarray(A, float)
    names = list(names) if names is not None else [f"x{j + 1}" for j in range(A.shape[1])]
    mask = _mask(measured if measured is not None else np.ones(A.shape[1], bool), names)
    G = project(A, mask).G
    mnames = [n for n, m in zip(names, mask) if m]
    k = G.shape[1]
    max_size = max_size or min(k, G.shape[0] + 1)
    found: list[tuple[int, ...]] = []
    for size in range(1, max_size + 1):
        for comb in combinations(range(k), size):
            if any(set(c) <= set(comb) for c in found):
                continue
            M = G[:, comb]
            if np.linalg.matrix_rank(M, tol=tol * max(1.0, np.abs(M).max())) < size:
                found.append(comb)
    return [[mnames[j] for j in c] for c in found]


def equivalency_classes(A, measured=None, names=None, tol: float = 1e-8) -> list[list[list[str]]]:
    """Equivalency classes of bias sets generated by the circuits.

    For every circuit of size ``c`` the class contains its ``c`` subsets of
    size ``c - 1`` and the circuit itself; the sets of one class produce
    identical residuals (for suitable magnitudes), so no test can choose
    between them.
    """
    from itertools import combinations

    out = []
    for circ in bias_circuits(A, measured, names, tol=tol):
        if len(circ) < 2:
            continue
        cls = [list(c) for c in combinations(circ, len(circ) - 1)] + [list(circ)]
        out.append(cls)
    return out


def _mask(measured, names) -> np.ndarray:
    measured = list(measured) if not isinstance(measured, np.ndarray) else measured
    if isinstance(measured, np.ndarray) and measured.dtype == bool:
        return measured
    if len(measured) and isinstance(measured[0], (bool, np.bool_)):
        return np.asarray(measured, bool)
    m = np.zeros(len(names), bool)
    for nm in measured:
        m[names.index(nm)] = True
    return m
