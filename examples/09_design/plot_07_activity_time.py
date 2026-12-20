"""
Sensors for activity-time monitoring on an assembly line
========================================================

Balances are not only about mass and energy. On an assembly line the time a
product spends at a workstation is the sum of the times of its activities,
and the lead time of the line is the sum of the station and transfer times.
Ruppert and Abonyi (2018) used such time balances to reconcile the activity
times measured by different sources and to detect faulty activities. The
question of this example is which times to measure.

The line has four stations with two activities each (16 times in all). The
candidate sources differ in cost and precision: activity times from
instrumented tools or cameras (standard deviation 1.5 s, cost 3), station
cycle times from PLC time stamps (0.5 s, cost 1), transfer times from RFID
gates (1 s, cost 1.5) and the lead time from the MES (2 s, cost 0.5). The
nominal times and the sensor data are assumptions of the example, not
measurements of a real line. The design must estimate every activity time
and should reveal a faulty time source: the objectives are cost, the sum of
the variances of the eight activity times, and the smallest power of the
measurement test, over the installed sensors, for an error of 8 s in one
source (a missed scan or a clock offset).
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:activity]
from datareconciliation.placement import (SensorPlacementProblem,
                                          nondominated, nsga2)

act = [f"a{k}{i}" for k in range(1, 5) for i in (1, 2)]    # activities
names = act + ["c1", "c2", "c3", "c4", "t12", "t23", "t34", "L"]
n = len(names)
A = np.zeros((5, n))
for k in range(4):                     # station time = sum of activities
    A[k, names.index(f"c{k + 1}")] = 1
    A[k, [names.index(f"a{k + 1}1"), names.index(f"a{k + 1}2")]] = -1
A[4, names.index("L")] = 1             # lead time = stations + transfers
for v in ["c1", "c2", "c3", "c4", "t12", "t23", "t34"]:
    A[4, names.index(v)] = -1
sigma = np.r_[np.full(8, 1.5), np.full(4, 0.5), np.full(3, 1.0), 2.0]
cost = np.r_[np.full(8, 3.0), np.full(4, 1.0), np.full(3, 1.5), 0.5]
problem = SensorPlacementProblem(A=A, sigma=sigma, cost=cost,
                                 key=list(range(8)),
                                 objectives=("cost", "trace", "-min_power"),
                                 bias=8.0, absolute=True)
res = nsga2(problem, pop_size=60, generations=80, seed=0)
front = res.to_frame(problem)
front["min_power"] = -front.pop("-min_power")
front["sensors"] = [" ".join(names[i] for i in s) for s in front["sensors"]]
print(f"designs on the front: {len(front)}, "
      f"evaluated: {res.n_evaluations} of {2 ** n}")
cheap = front[front["min_power"] >= 0.5].sort_values("cost").iloc[0]
print(f"cheapest design with power >= 0.5: cost {cheap['cost']:.1f}, "
      f"trace {cheap['trace']:.2f} s^2, power {cheap['min_power']:.2f}")
print("  sensors:", cheap["sensors"])
# [/snippet:activity]

# check against complete enumeration (65,536 sets)
full = problem.enumerate()
full = full[full["observable"]]
G = np.c_[full["cost"], full["trace"], -full["min_power"]]
exact = G[nondominated(G)]
found = {tuple(np.round(r, 6)) for r in res.F}
hit = sum(tuple(np.round(r, 6)) in found for r in exact)
print(f"exact front: {len(exact)} designs, found by NSGA-II: {hit}")

# %%
# The front projected on cost and precision, coloured by detection power.
fig, ax = plt.subplots(figsize=(6.0, 2.9))
sc = ax.scatter(front["cost"], front["trace"], c=front["min_power"],
                cmap="viridis", vmin=0, vmax=1, s=22)
ax.scatter([cheap["cost"]], [cheap["trace"]], s=90, facecolor="none",
           edgecolor=PALETTE["orange"], lw=1.6,
           label="cheapest with power $\\geq$ 0.5")
fig.colorbar(sc, ax=ax, label="smallest power (8 s error)")
ax.set_xlabel("cost")
ax.set_ylabel("sum of variances of activities (s$^2$)")
ax.legend(fontsize=7, loc="upper right")
plt.show()
