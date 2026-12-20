"""
A heat exchanger network in two operating regimes
=================================================

Energy balances multiply flows by temperatures, so the constraints of a heat
exchanger network are bilinear. Linearised at an operating point they become a
local linear model ``J dx = 0``, and the sensor placement machinery of the
linear case applies -- but the model, and with it the value of a sensor set,
changes with the operating point. Following Dörgő, Haragovics and Abonyi
(2019), every candidate set is evaluated with the local model of each regime
and judged by its worst regime.

A hot oil stream is split between two exchangers that heat two water streams,
and mixed again: four balances (the split, two exchanger duties and the mixing
enthalpy) in thirteen flows and temperatures. Regime 1 is normal operation,
regime 2 a high-throughput operation with a different split. Flow meters cost
3 (5 on the hot oil), thermocouples 0.5; flows are measured within 2 percent,
temperatures within 0.5 K. The operating points and sensor data are
assumptions of the example. Every variable is scaled by the standard deviation
of its own sensor, so the precision objective, the sum of the variances, counts
in units of "one direct measurement".
"""

# %%
import itertools

import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.nonlinear import numerical_jacobian
from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:hen]
from datareconciliation.placement import SensorPlacementProblem, nondominated

names = ["FH", "FH1", "FH2", "TH", "TH1", "TH2", "THm",
         "FC1", "TC1i", "TC1o", "FC2", "TC2i", "TC2o"]
CPH, CPC = 2.5, 4.18                         # kJ/(kg K): oil, water


def balances(v):
    FH, FH1, FH2, TH, TH1, TH2, THm, FC1, T1i, T1o, FC2, T2i, T2o = v
    return np.array([FH - FH1 - FH2,
                     FH1 * CPH * (TH - TH1) - FC1 * CPC * (T1o - T1i),
                     FH2 * CPH * (TH - TH2) - FC2 * CPC * (T2o - T2i),
                     FH * THm - FH1 * TH1 - FH2 * TH2])


def operating_point(FH1, FH2, TH, TH1, TH2, FC1, T1i, FC2, T2i):
    T1o = T1i + FH1 * CPH * (TH - TH1) / (FC1 * CPC)
    T2o = T2i + FH2 * CPH * (TH - TH2) / (FC2 * CPC)
    THm = (FH1 * TH1 + FH2 * TH2) / (FH1 + FH2)
    return np.array([FH1 + FH2, FH1, FH2, TH, TH1, TH2, THm,
                     FC1, T1i, T1o, FC2, T2i, T2o])


x1 = operating_point(6, 4, 180, 100, 110, 8, 20, 5, 25)    # regime 1
x2 = operating_point(5, 9, 170, 95, 120, 8, 30, 7, 25)     # regime 2
is_flow = np.array([n.startswith("F") for n in names])
sigma = np.where(is_flow, 0.02 * x1, 0.5)
cost = np.where(is_flow, 3.0, 0.5)
cost[:3] = 5.0                                              # hot-oil meters
# local linear models in variables scaled by their sensor's sigma
J1 = numerical_jacobian(balances, x1) * sigma
J2 = numerical_jacobian(balances, x2) * sigma
ones = np.ones(len(names))
common = dict(sigma=ones, cost=cost, objectives=("cost", "trace"))
designs = {"regime 1": SensorPlacementProblem(A=J1, **common),
           "regime 2": SensorPlacementProblem(A=J2, **common),
           "worst case": SensorPlacementProblem(regimes=[J1, J2], **common)}
tables = {k: p.enumerate() for k, p in designs.items()}
for k, t in tables.items():
    t = t[t["observable"]]
    F = t[["cost", "trace"]].to_numpy()
    print(f"{k:10s}: {len(t)} observable sets, {nondominated(F).sum()} on front")
# designs optimal for regime 1 alone, judged in the worst regime
t1, tw = tables["regime 1"], tables["worst case"].set_index("sensors")
f1 = t1[t1["observable"]]
f1 = f1[nondominated(f1[["cost", "trace"]].to_numpy())]
loss = tw.loc[f1["sensors"], "trace"].to_numpy() / f1["trace"].to_numpy()
print(f"regime-1 optima in the worst regime: variance x{loss.min():.2f} "
      f"to x{loss.max():.2f}")
# [/snippet:hen]

# [snippet:budget]
budget = 15.0
t1i = tables["regime 1"].set_index("sensors")
for k in ("regime 1", "worst case"):
    t = tables[k][tables[k]["observable"] & (tables[k]["cost"] <= budget)]
    b = t.loc[t["trace"].idxmin()]
    s = b["sensors"]
    print(f"best within cost {budget:.0f}, designed for {k}: "
          f"{' '.join(names[i] for i in s)}")
    print(f"    trace in regime 1 {t1i.loc[[s], 'trace'].iloc[0]:.2f}, "
          f"worst case {tw.loc[[s], 'trace'].iloc[0]:.2f}")
# [/snippet:budget]

# %%
# Fronts of cost against the worst-case sum of variances: the robust front,
# and the regime-1 optima evaluated in the worst regime.
fig, ax = plt.subplots(figsize=(6.0, 2.9))
tw_ = tables["worst case"]
tw_ = tw_[tw_["observable"]]
Fw = tw_[["cost", "trace"]].to_numpy()
fw = Fw[nondominated(Fw)]
fw = fw[np.argsort(fw[:, 0])]
ax.scatter(Fw[:, 0], Fw[:, 1], s=3, color=PALETTE["gray"], alpha=0.15,
           rasterized=True, label="all sets (worst case)")
ax.step(fw[:, 0], fw[:, 1], where="post", color=PALETTE["blue"], lw=1.4,
        label="front designed for both regimes")
c1 = f1["cost"].to_numpy()
w1 = tw.loc[f1["sensors"], "trace"].to_numpy()
o = np.argsort(c1)
ax.plot(c1[o], w1[o], "s", color=PALETTE["orange"], ms=4,
        label="front of regime 1, judged in worst regime")
ax.set_ylim(0, 30)
ax.set_xlabel("cost")
ax.set_ylabel("worst-case sum of scaled variances")
ax.legend(fontsize=7, loc="upper right", frameon=True, framealpha=0.95)
plt.show()
