> Energy balances multiply flows by temperatures, so the constraints of a heat exchanger network are bilinear.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_08_hen.html

# A heat exchanger network in two operating regimes

Energy balances multiply flows by temperatures, so the constraints of a heat exchanger network are bilinear. Linearised at an operating point they become a local linear model `Jdx=0`, and the sensor placement machinery of the linear case applies – but the model, and with it the value of a sensor set, changes with the operating point. Following Dörgő, Haragovics and Abonyi (2019), every candidate set is evaluated with the local model of each regime and judged by its worst regime.

A hot oil stream is split between two exchangers that heat two water streams, and mixed again: four balances (the split, two exchanger duties and the mixing enthalpy) in thirteen flows and temperatures. Regime 1 is normal operation, regime 2 a high-throughput operation with a different split. Flow meters cost 3 (5 on the hot oil), thermocouples 0.5; flows are measured within 2 percent, temperatures within 0.5 K. The operating points and sensor data are assumptions of the example. Every variable is scaled by the standard deviation of its own sensor, so the precision objective, the sum of the variances, counts in units of “one direct measurement”.

```Python
import itertools

import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.nonlinear import [numerical_jacobian](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.nonlinear.numerical_jacobian.html#datareconciliation.nonlinear.numerical_jacobian)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
from datareconciliation.placement import [SensorPlacementProblem](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.SensorPlacementProblem.html#datareconciliation.placement.SensorPlacementProblem), [nondominated](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.nondominated.html#datareconciliation.placement.nondominated)

names = ["FH", "FH1", "FH2", "TH", "TH1", "TH2", "THm",
         "FC1", "TC1i", "TC1o", "FC2", "TC2i", "TC2o"]
CPH, CPC = 2.5, 4.18                         # kJ/(kg K): oil, water

def balances(v):
    FH, FH1, FH2, TH, TH1, TH2, THm, FC1, T1i, T1o, FC2, T2i, T2o = v
    return [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([FH - FH1 - FH2,
                     FH1 * CPH * (TH - TH1) - FC1 * CPC * (T1o - T1i),
                     FH2 * CPH * (TH - TH2) - FC2 * CPC * (T2o - T2i),
                     FH * THm - FH1 * TH1 - FH2 * TH2])

def operating_point(FH1, FH2, TH, TH1, TH2, FC1, T1i, FC2, T2i):
    T1o = T1i + FH1 * CPH * (TH - TH1) / (FC1 * CPC)
    T2o = T2i + FH2 * CPH * (TH - TH2) / (FC2 * CPC)
    THm = (FH1 * TH1 + FH2 * TH2) / (FH1 + FH2)
    return [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([FH1 + FH2, FH1, FH2, TH, TH1, TH2, THm,
                     FC1, T1i, T1o, FC2, T2i, T2o])

x1 = operating_point(6, 4, 180, 100, 110, 8, 20, 5, 25)    # regime 1
x2 = operating_point(5, 9, 170, 95, 120, 8, 30, 7, 25)     # regime 2
is_flow = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([n.startswith("F") for n in names])
sigma = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(is_flow, 0.02 * x1, 0.5)
cost = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(is_flow, 3.0, 0.5)
cost[:3] = 5.0                                              # hot-oil meters
# local linear models in variables scaled by their sensor's sigma
J1 = [numerical_jacobian](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.nonlinear.numerical_jacobian.html#datareconciliation.nonlinear.numerical_jacobian)(balances, x1) * sigma
J2 = [numerical_jacobian](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.nonlinear.numerical_jacobian.html#datareconciliation.nonlinear.numerical_jacobian)(balances, x2) * sigma
ones = [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(len(names))
common = dict(sigma=ones, cost=cost, objectives=("cost", "trace"))
designs = {"regime 1": [SensorPlacementProblem](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.SensorPlacementProblem.html#datareconciliation.placement.SensorPlacementProblem)(A=J1, **common),
           "regime 2": [SensorPlacementProblem](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.SensorPlacementProblem.html#datareconciliation.placement.SensorPlacementProblem)(A=J2, **common),
           "worst case": [SensorPlacementProblem](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.SensorPlacementProblem.html#datareconciliation.placement.SensorPlacementProblem)(regimes=[J1, J2], **common)}
tables = {k: p.enumerate() for k, p in designs.items()}
for k, t in tables.items():
    t = t[t["observable"]]
    F = t[["cost", "trace"]].to_numpy()
    print(f"{k:10s}: {len(t)} observable sets, {[nondominated](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.nondominated.html#datareconciliation.placement.nondominated)(F).sum()} on front")
# designs optimal for regime 1 alone, judged in the worst regime
t1, tw = tables["regime 1"], tables["worst case"].set_index("sensors")
f1 = t1[t1["observable"]]
f1 = f1[[nondominated](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.nondominated.html#datareconciliation.placement.nondominated)(f1[["cost", "trace"]].to_numpy())]
loss = tw.loc[f1["sensors"], "trace"].to_numpy() / f1["trace"].to_numpy()
print(f"regime-1 optima in the worst regime: variance x{loss.min():.2f} "
      f"to x{loss.max():.2f}")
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

```

```
regime 1  : 590 observable sets, 12 on front
regime 2  : 590 observable sets, 11 on front
worst case: 590 observable sets, 11 on front
regime-1 optima in the worst regime: variance x1.00 to x1.67
best within cost 15, designed for regime 1: FH1 TH TH1 TH2 THm FC1 TC1i TC1o FC2 TC2i TC2o
    trace in regime 1 11.91, worst case 18.48
best within cost 15, designed for worst case: FH2 TH TH1 TH2 THm FC1 TC1i TC1o FC2 TC2i TC2o
    trace in regime 1 12.07, worst case 12.07

```

Fronts of cost against the worst-case sum of variances: the robust front, and the regime-1 optima evaluated in the worst regime.

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.9))
tw_ = tables["worst case"]
tw_ = tw_[tw_["observable"]]
Fw = tw_[["cost", "trace"]].to_numpy()
fw = Fw[[nondominated](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.nondominated.html#datareconciliation.placement.nondominated)(Fw)]
fw = fw[[np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(fw[:, 0])]
ax.scatter(Fw[:, 0], Fw[:, 1], s=3, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], alpha=0.15,
           rasterized=True, label="all sets (worst case)")
ax.step(fw[:, 0], fw[:, 1], where="post", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], lw=1.4,
        label="front designed for both regimes")
c1 = f1["cost"].to_numpy()
w1 = tw.loc[f1["sensors"], "trace"].to_numpy()
o = [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(c1)
ax.plot(c1[o], w1[o], "s", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"], ms=4,
        label="front of regime 1, judged in worst regime")
ax.set_ylim(0, 30)
ax.set_xlabel("cost")
ax.set_ylabel("worst-case sum of scaled variances")
ax.legend(fontsize=7, loc="upper right", frameon=True, framealpha=0.95)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 08 hen](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_08_hen_001.png)

**Total running time of the script:** (0 minutes 5.354 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
