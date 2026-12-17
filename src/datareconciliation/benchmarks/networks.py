"""Benchmark flowsheets with known true values.

The networks are small, transparent and fully documented so that every number
in the book can be reproduced. True flows are chosen to satisfy the balances
exactly; :func:`make_measurements` adds noise, biases and leaks.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..network import ENV, FlowNetwork

__all__ = ["teaching_plant", "recycle_plant", "steam_network", "utility_network", "consistent_flows", "make_measurements"]


def teaching_plant():
    """The running example of the book: a reactor--separator loop with recycle and purge.

    Units: mixer M1, reactor R1, separator S1, splitter SP1. Streams: F1 fresh
    feed, F2 reactor feed, F3 reactor effluent, F4 overhead product, F5
    bottoms, F6 recycle, F7 purge. The true flows (kg/h) close every balance.
    The layout reproduces the P&I figure of chapter 3.
    """
    streams = {"F1": (ENV, "M1"), "F2": ("M1", "R1"), "F3": ("R1", "S1"), "F4": ("S1", ENV),
               "F5": ("S1", "SP1"), "F6": ("SP1", "M1"), "F7": ("SP1", ENV)}
    layout = {"M1": (1.5, 0.0), "R1": (3.5, 0.0), "S1": (5.5, 0.0), "SP1": (5.5, -1.8)}
    routes = {"F1": [(0.0, 0.0), (1.5, 0.0)],
              "F4": [(5.5, 0.0), (5.5, 1.1), (7.3, 1.1)],
              "F6": [(5.5, -1.8), (1.5, -1.8), (1.5, 0.0)],
              "F7": [(5.5, -1.8), (7.3, -1.8)]}
    net = FlowNetwork(streams, units=["M1", "R1", "S1", "SP1"], layout=layout, routes=routes)
    x = pd.Series({"F1": 100.0, "F2": 180.0, "F3": 180.0, "F4": 92.0, "F5": 88.0, "F6": 80.0, "F7": 8.0},
                  name="true")
    assert net.is_consistent(x.to_numpy())
    return net, x


def recycle_plant():
    """Alias of :func:`teaching_plant` kept for backward compatibility."""
    return teaching_plant()


def steam_network():
    """A steam and condensate network: 9 units and 16 streams.

    Built for this book (it is not a reproduction of a published plant) in the
    size of the classical gross-error studies: a boiler B feeds the
    high-pressure header HP; turbines T1 and T2 and the let-down valve V supply
    the medium-pressure header MP; turbine T3 supplies the low-pressure header
    LP; process users take steam from every header and condensate returns to the
    deaerator D.
    """
    s = {
        "S1": (ENV, "B"),      # boiler feed-water make-up
        "S2": ("D", "B"),      # deaerated water to the boiler
        "S3": ("B", "HP"),     # boiler steam
        "S4": ("HP", "T1"),
        "S5": ("HP", "T2"),
        "S6": ("HP", "V"),
        "S7": ("HP", ENV),     # HP process user
        "S8": ("T1", "MP"),
        "S9": ("T2", "MP"),
        "S10": ("V", "MP"),
        "S11": ("MP", "T3"),
        "S12": ("MP", ENV),    # MP process user
        "S13": ("T3", "LP"),
        "S14": ("LP", ENV),    # LP process user
        "S15": ("LP", "D"),    # LP steam to the deaerator
        "S16": (ENV, "D"),     # condensate return
    }
    layout = {"B": (1.0, 0.0), "HP": (3.0, 0.0), "T1": (5.0, 1.3), "T2": (5.0, 0.0), "V": (5.0, -1.3),
              "MP": (7.0, 0.0), "T3": (9.0, 0.0), "LP": (11.0, 0.0), "D": (6.0, -3.0)}
    routes = {"S1": [(-0.6, 0.0), (1.0, 0.0)],
              "S2": [(6.0, -3.0), (1.0, -3.0), (1.0, 0.0)],
              "S4": [(3.0, 0.0), (3.6, 0.0), (3.6, 1.3), (5.0, 1.3)],
              "S6": [(3.0, 0.0), (3.6, 0.0), (3.6, -1.3), (5.0, -1.3)],
              "S7": [(3.0, 0.0), (3.0, 2.4)],
              "S8": [(5.0, 1.3), (6.4, 1.3), (6.4, 0.0), (7.0, 0.0)],
              "S10": [(5.0, -1.3), (6.4, -1.3), (6.4, 0.0), (7.0, 0.0)],
              "S12": [(7.0, 0.0), (7.0, 2.4)],
              "S14": [(11.0, 0.0), (12.6, 0.0)],
              "S15": [(11.0, 0.0), (11.0, -3.0), (6.0, -3.0)],
              "S16": [(6.0, -4.5), (6.0, -3.0)]}
    net = FlowNetwork(s, units=["B", "HP", "T1", "T2", "V", "MP", "T3", "LP", "D"], layout=layout, routes=routes)
    free = {"S1": 15.0, "S7": 35.0, "S4": 60.0, "S5": 45.0, "S12": 50.0, "S14": 55.0, "S16": 120.0}
    S15 = 20.0
    S2 = S15 + free["S16"]
    S3 = free["S1"] + S2
    S6 = S3 - free["S4"] - free["S5"] - free["S7"]
    S8, S9, S10 = free["S4"], free["S5"], S6
    S11 = S8 + S9 + S10 - free["S12"]
    S13 = S11
    S14 = S13 - S15
    x = pd.Series({"S1": free["S1"], "S2": S2, "S3": S3, "S4": free["S4"], "S5": free["S5"], "S6": S6,
                   "S7": free["S7"], "S8": S8, "S9": S9, "S10": S10, "S11": S11, "S12": free["S12"],
                   "S13": S13, "S14": S14, "S15": S15, "S16": free["S16"]}, name="true")
    assert net.is_consistent(x.to_numpy()), "steam network true values do not close"
    return net, x


def utility_network():
    """Alias of :func:`steam_network` kept for backward compatibility."""
    return steam_network()


def consistent_flows(net: FlowNetwork, guess) -> pd.Series:
    """Project an arbitrary flow vector onto the balance subspace (least change)."""
    A = net.incidence()
    g = np.asarray(guess, float)
    x = g - A.T @ np.linalg.solve(A @ A.T, A @ g)
    return pd.Series(x, index=net.stream_names)


def make_measurements(x_true, sigma, n: int = 1, bias: dict | None = None, seed: int | None = 0,
                      relative: bool = False) -> pd.DataFrame:
    """Noisy measurements of the true values, with optional constant biases.

    ``sigma`` is absolute, or relative to the true value if ``relative=True``.
    """
    rng = np.random.default_rng(seed)
    x = pd.Series(x_true, dtype=float)
    s = np.asarray(sigma, float) * (np.abs(x.to_numpy()) if relative else 1.0)
    s = np.broadcast_to(s, x.shape)
    Y = x.to_numpy() + rng.normal(0, s, size=(n, len(x)))
    if bias:
        for k, v in bias.items():
            Y[:, list(x.index).index(k)] += v
    return pd.DataFrame(Y, columns=x.index)
