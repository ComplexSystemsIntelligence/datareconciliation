"""Benchmark flowsheets with known true values.

The networks are small, transparent and fully documented so that every number
in the book can be reproduced. True flows are chosen to satisfy the balances
exactly; :func:`make_measurements` adds noise, biases and leaks.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..network import ENV, FlowNetwork

__all__ = ["mixer_splitter", "recycle_plant", "utility_network", "consistent_flows", "make_measurements"]


def mixer_splitter():
    """Two feeds are mixed, heated and split into two products.

    Units: mixer M, heater H, splitter S. Streams F1, F2 (feeds), F3 (mixed),
    F4 (heated), F5, F6 (products).
    """
    net = FlowNetwork({"F1": (ENV, "M"), "F2": (ENV, "M"), "F3": ("M", "H"),
                       "F4": ("H", "S"), "F5": ("S", ENV), "F6": ("S", ENV)})
    x = pd.Series({"F1": 60.0, "F2": 40.0, "F3": 100.0, "F4": 100.0, "F5": 70.0, "F6": 30.0}, name="true")
    return net, x


def recycle_plant():
    """A reactor--separator loop with purge.

    Units: mixer M, reactor R, separator S, splitter P (purge/recycle).
    Streams: F1 fresh feed, F2 reactor feed, F3 reactor outlet, F4 product,
    F5 separator overhead, F6 recycle, F7 purge.
    """
    net = FlowNetwork({"F1": (ENV, "M"), "F2": ("M", "R"), "F3": ("R", "S"), "F4": ("S", ENV),
                       "F5": ("S", "P"), "F6": ("P", "M"), "F7": ("P", ENV)})
    x = pd.Series({"F1": 100.0, "F2": 180.0, "F3": 180.0, "F4": 92.0, "F5": 88.0, "F6": 80.0, "F7": 8.0},
                  name="true")
    return net, x


def utility_network():
    """A steam-distribution-like network: 8 headers and users, 16 streams.

    Built for this book (it is not a reproduction of a published plant): a
    boiler house B feeds a high-pressure header HP; turbines T1 and T2 let down
    to the medium-pressure header MP; a let-down valve V connects HP and MP
    directly; MP feeds the low-pressure header LP through turbine T3; process
    users take steam from every header and condensate returns to the
    deaerator D.
    """
    s = {
        "S1": (ENV, "B"),      # boiler feed water make-up
        "S2": ("D", "B"),      # deaerated water to boiler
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
        "S15": ("LP", "D"),    # LP steam to deaerator
        "S16": (ENV, "D"),     # condensate return
    }
    net = FlowNetwork(s, units=["B", "HP", "T1", "T2", "V", "MP", "T3", "LP", "D"])
    free = {"S1": 15.0, "S7": 35.0, "S4": 60.0, "S5": 45.0, "S12": 50.0, "S14": 55.0, "S16": 120.0}
    # D: S15 + S16 = S2 ; B: S1 + S2 = S3 ; choose S3 so that everything closes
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
    assert net.is_consistent(x.to_numpy()), "utility network true values do not close"
    return net, x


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
