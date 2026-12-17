"""Process networks: units (nodes), streams (edges) and their balance equations.

A :class:`FlowNetwork` describes a flowsheet as a directed graph. Every stream
leaves one node and enters another; the special node ``"ENV"`` stands for the
plant boundary (feeds come from it, products go to it). The total mass balance
of each internal unit is one linear equation, so the whole network is summarised
by its incidence matrix ``A`` (units x streams) and the constraint ``A x = 0``.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Mapping, Sequence

import numpy as np

__all__ = ["ENV", "FlowNetwork"]

ENV = "ENV"


@dataclass
class FlowNetwork:
    """A flowsheet given by its streams.

    Parameters
    ----------
    streams:
        Mapping ``name -> (source, destination)``. Use ``"ENV"`` for the plant
        boundary.
    units:
        Optional explicit order of the internal units. By default the units are
        listed in order of first appearance.
    layout:
        Optional coordinates ``unit -> (x, y)`` of a flowsheet drawing. With a
        layout, :func:`~datareconciliation.plotting.plot_network` draws the plant
        with orthogonal lines in the arrangement of the P&I figures of the book.
    routes:
        Optional way points ``stream -> [(x, y), ...]`` of the line of a stream
        between its two ends (for recycles and other streams that should not
        take the default route). A feed starts and a product ends at its first
        and last way point.

    Examples
    --------
    >>> net = FlowNetwork({"F1": ("ENV", "M"), "F2": ("M", "ENV")})
    >>> net.incidence()
    array([[ 1., -1.]])
    """

    streams: Mapping[str, tuple[str, str]]
    units: Sequence[str] | None = None
    layout: Mapping[str, tuple[float, float]] | None = None
    routes: Mapping[str, Sequence[tuple[float, float]]] | None = None
    _units: list[str] = field(init=False, repr=False)

    def __post_init__(self) -> None:
        self.streams = dict(self.streams)
        seen: list[str] = []
        for src, dst in self.streams.values():
            for n in (src, dst):
                if n != ENV and n not in seen:
                    seen.append(n)
        if self.units is None:
            self._units = seen
        else:
            missing = set(seen) - set(self.units)
            if missing:
                raise ValueError(f"units missing from the explicit list: {sorted(missing)}")
            self._units = list(self.units)

    # ------------------------------------------------------------------ basics
    @property
    def stream_names(self) -> list[str]:
        return list(self.streams)

    @property
    def unit_names(self) -> list[str]:
        return list(self._units)

    @property
    def n_streams(self) -> int:
        return len(self.streams)

    @property
    def n_units(self) -> int:
        return len(self._units)

    def incidence(self) -> np.ndarray:
        """Incidence matrix (+1 for an inlet, -1 for an outlet of a unit)."""
        A = np.zeros((self.n_units, self.n_streams))
        idx = {u: i for i, u in enumerate(self._units)}
        for j, (src, dst) in enumerate(self.streams.values()):
            if src != ENV:
                A[idx[src], j] -= 1.0
            if dst != ENV:
                A[idx[dst], j] += 1.0
        return A

    def inlets(self, unit: str) -> list[str]:
        """Streams that enter a unit."""
        return [s for s, (_, d) in self.streams.items() if d == unit]

    def outlets(self, unit: str) -> list[str]:
        """Streams that leave a unit."""
        return [s for s, (a, _) in self.streams.items() if a == unit]

    def index(self, names: Iterable[str]) -> np.ndarray:
        """Column indices of the given streams."""
        pos = {s: j for j, s in enumerate(self.streams)}
        return np.array([pos[n] for n in names], dtype=int)

    def mask(self, measured: Iterable[str]) -> np.ndarray:
        """Boolean mask over the streams, true where the stream is measured."""
        m = np.zeros(self.n_streams, dtype=bool)
        m[self.index(list(measured))] = True
        return m

    def imbalance(self, x: np.ndarray) -> np.ndarray:
        """Balance residual of every unit for a full flow vector (or matrix of rows)."""
        x = np.asarray(x, dtype=float)
        return x @ self.incidence().T

    def is_consistent(self, x: np.ndarray, tol: float = 1e-8) -> bool:
        return bool(np.all(np.abs(self.imbalance(x)) <= tol * max(1.0, np.abs(x).max())))

    def graph(self):
        """The network as a :mod:`networkx` multigraph (stream names on the edges)."""
        import networkx as nx

        g = nx.MultiDiGraph()
        g.add_nodes_from(self._units)
        for s, (src, dst) in self.streams.items():
            g.add_edge(src, dst, key=s, name=s)
        return g

    # ------------------------------------------------------------- builders
    @classmethod
    def from_dict(cls, spec: Mapping) -> "FlowNetwork":
        """Build from ``{"streams": {name: [src, dst], ...}, "units": [...]}``."""
        streams = {k: tuple(v) for k, v in spec["streams"].items()}
        layout = {k: tuple(v) for k, v in spec.get("layout", {}).items()} or None
        routes = {k: [tuple(p) for p in v] for k, v in spec.get("routes", {}).items()} or None
        return cls(streams, spec.get("units"), layout, routes)

    @classmethod
    def from_yaml(cls, path: str) -> "FlowNetwork":
        import yaml

        with open(path, encoding="utf-8") as fh:
            return cls.from_dict(yaml.safe_load(fh))

    def to_dict(self) -> dict:
        d = {"units": self.unit_names, "streams": {k: list(v) for k, v in self.streams.items()}}
        if self.layout:
            d["layout"] = {k: list(v) for k, v in self.layout.items()}
        if self.routes:
            d["routes"] = {k: [list(p) for p in v] for k, v in self.routes.items()}
        return d

    def __repr__(self) -> str:  # pragma: no cover - cosmetic
        return f"FlowNetwork({self.n_units} units, {self.n_streams} streams)"
