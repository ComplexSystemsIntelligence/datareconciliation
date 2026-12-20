"""Classical examples of the data reconciliation literature, with their data.

The functions return the published data so that the results of the original
authors can be reproduced with the package. They are not simulations of this
package: every number comes from the cited source.

* :func:`heat_exchanger_bypass` -- the flow process of Narasimhan and Jordache
  (1999, Figure 1-2 and Examples 1-1 to 8-3): a splitter, a heat exchanger, a
  valve on the bypass and a mixer, six streams.
* :func:`ammonia_flowsheet` -- the simplified ammonia process used for sensor
  network design by Narasimhan and Jordache (1999, Figure 10-1, Examples 10-2
  to 10-8): five units and eight streams.
* :func:`ripps_example` -- the single unit with four streams of known
  composition of Ripps (1965), as reconciled by Crowe, Garcia Campos and
  Hrymak (1983, Example 1).
* :func:`crowe_leak_example` -- three units in series with an unsuspected leak
  in the second one (Crowe et al., 1983, Example 2).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..network import ENV, FlowNetwork

__all__ = ["heat_exchanger_bypass", "ammonia_flowsheet", "ripps_example", "crowe_leak_example"]


def heat_exchanger_bypass():
    """Heat exchanger with a bypass (Narasimhan and Jordache, 1999, Fig. 1-2).

    Stream 1 is split (SPL) into stream 2, which passes the heat exchanger
    (HX) as stream 4, and stream 3, which passes the bypass valve (VAL) as
    stream 5; streams 4 and 5 are mixed (MIX) into stream 6. The constraints
    are ``x1 - x2 - x3 = 0``, ``x2 - x4 = 0``, ``x3 - x5 = 0`` and
    ``x4 + x5 - x6 = 0``.

    Returns
    -------
    net : FlowNetwork
    data : DataFrame
        Columns ``true`` and ``measured`` (Table 1-1 of the book); every meter
        has the same standard deviation in the original examples.
    """
    streams = {"F1": (ENV, "SPL"), "F2": ("SPL", "HX"), "F3": ("SPL", "VAL"),
               "F4": ("HX", "MIX"), "F5": ("VAL", "MIX"), "F6": ("MIX", ENV)}
    layout = {"SPL": (1.5, 0.0), "HX": (3.5, 0.9), "VAL": (3.5, -0.9), "MIX": (5.5, 0.0)}
    routes = {"F2": [(1.5, 0.0), (1.5, 0.9), (3.5, 0.9)],
              "F3": [(1.5, 0.0), (1.5, -0.9), (3.5, -0.9)],
              "F4": [(3.5, 0.9), (5.5, 0.9), (5.5, 0.0)],
              "F5": [(3.5, -0.9), (5.5, -0.9), (5.5, 0.0)]}
    net = FlowNetwork(streams, units=["SPL", "HX", "VAL", "MIX"], layout=layout, routes=routes)
    data = pd.DataFrame({"true": [100.0, 64.0, 36.0, 64.0, 36.0, 100.0],
                         "measured": [101.91, 64.45, 34.65, 64.20, 36.44, 98.88]},
                        index=list(streams))
    return net, data


def ammonia_flowsheet():
    """Simplified ammonia process (Narasimhan and Jordache, 1999, Fig. 10-1).

    Five units, eight streams, overall mass flows only. Fresh feed F1 and the
    recycle F7 are mixed in unit N1; F2, F3 and F4 pass units N2 (the reactor)
    and N3 in series; unit N4 separates F4 into the product F6 and F5, which
    unit N5 splits into the recycle F7 and the purge F8. The structure was
    reconstructed from the constraint matrix, the fundamental cutsets and the
    spanning trees given in Examples 10-5 to 10-8 of the book.

    Returns
    -------
    net : FlowNetwork
    cost : Series
        Sensor costs of Table 10-4.
    """
    streams = {"F1": (ENV, "N1"), "F2": ("N1", "N2"), "F3": ("N2", "N3"), "F4": ("N3", "N4"),
               "F5": ("N4", "N5"), "F6": ("N4", ENV), "F7": ("N5", "N1"), "F8": ("N5", ENV)}
    layout = {"N1": (1.4, 0.0), "N2": (3.0, 0.0), "N3": (4.6, 0.0), "N4": (6.2, 0.0),
              "N5": (6.2, -1.6)}
    routes = {"F1": [(0.0, 0.0), (1.4, 0.0)],
              "F6": [(6.2, 0.0), (6.2, 1.0), (7.8, 1.0)],
              "F7": [(6.2, -1.6), (1.4, -1.6), (1.4, 0.0)],
              "F8": [(6.2, -1.6), (7.8, -1.6)]}
    net = FlowNetwork(streams, units=["N1", "N2", "N3", "N4", "N5"], layout=layout, routes=routes)
    cost = pd.Series([2.5, 4.0, 3.5, 3.0, 1.0, 2.0, 2.0, 1.5], index=list(streams), name="cost")
    return net, cost


def ripps_example():
    """Single unit with four streams of known composition (Ripps, 1965).

    The three rows are the balances of three components; the entries are the
    mass fractions of the components in the four streams, signed by direction
    (Crowe, Garcia Campos and Hrymak, 1983, Example 1).

    Returns
    -------
    B : ndarray (3, 4)
        Component balances ``B x = 0``.
    data : DataFrame
        Columns ``true``, ``measured`` and ``sigma`` (square roots of the
        variances of the original).
    """
    B = np.array([[0.1, 0.6, -0.2, -0.7],
                  [0.8, 0.1, -0.2, -0.1],
                  [0.1, 0.3, -0.6, -0.2]])
    data = pd.DataFrame({"true": [0.1739, 5.0435, 1.2175, 4.0001],
                         "measured": [0.1850, 4.7935, 1.2295, 3.8800],
                         "sigma": np.sqrt([2.89e-4, 2.50e-3, 5.76e-4, 4.0e-2])},
                        index=["x1", "x2", "x3", "x4"])
    return B, data


def crowe_leak_example():
    """Three units in series with a leak in the second one (Crowe et al., 1983).

    Total mass balances of units U1, U2 and U3 with streams F1 (feed), F2,
    F3 and F4 (product). The true flows are 100, 100, 95 and 95: unit 2 loses
    5 units through a leak that is not in the model. Every meter has unit
    variance.

    Returns
    -------
    net : FlowNetwork
        The model *without* the leak.
    data : DataFrame
        Columns ``true``, ``measured`` and ``sigma``.
    """
    streams = {"F1": (ENV, "U1"), "F2": ("U1", "U2"), "F3": ("U2", "U3"), "F4": ("U3", ENV)}
    net = FlowNetwork(streams, units=["U1", "U2", "U3"],
                      layout={"U1": (1.5, 0.0), "U2": (3.5, 0.0), "U3": (5.5, 0.0)})
    data = pd.DataFrame({"true": [100.0, 100.0, 95.0, 95.0],
                         "measured": [98.5, 101.0, 96.5, 95.5],
                         "sigma": [1.0, 1.0, 1.0, 1.0]}, index=list(streams))
    return net, data
