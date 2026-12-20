"""
Minimum observable networks of the ammonia plant
================================================

Narasimhan and Jordache (1999, Chapter 10) design the flow meters of a
simplified ammonia plant with five units and eight streams. Three meters are
the minimum: every consistent flow vector has 8 - 5 = 3 independent
coordinates. The example enumerates every set of three meters, keeps the
observable ones, finds those with the smallest sum of estimation variances
(unit variance for every meter) and the cheapest one with the sensor costs of
the book, and reproduces the numbers of Examples 10-2, 10-5 and 10-8.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.benchmarks import ammonia_flowsheet
from datareconciliation.plotting import PALETTE, plot_network, use_style

use_style()

# [snippet:minimal]
from datareconciliation.placement import SensorPlacementProblem

net, cost = ammonia_flowsheet()
A, names = net.incidence(), net.stream_names
problem = SensorPlacementProblem(A=A, cost=cost.to_numpy())
sets = problem.enumerate(min_size=3, max_size=3)
obs = sets[sets["observable"]].copy()
obs["meters"] = [" ".join(names[i] for i in s) for s in obs["sensors"]]
print(f"sets of three meters: {len(sets)}, observable: {len(obs)}")
obs["trace"] = obs["trace"].round(6)
best = obs[obs["trace"] == obs["trace"].min()]
print(f"smallest sum of variances: {obs['trace'].min():.2f}")
print(best["meters"].to_list())
cheap = obs.loc[obs["cost"].idxmin()]
print(f"cheapest: {cheap['meters']}, cost {cheap['cost']:.1f}")
# [/snippet:minimal]

# %%
# Flowsheet with the cheapest design, and the trade-off of all observable
# minimal designs between cost and the sum of variances (marker area grows
# with the number of designs at the same point).
fig, axes = plt.subplots(1, 2, figsize=(7.4, 2.9),
                         gridspec_kw={"width_ratios": [1.25, 1]})
plot_network(net, ax=axes[0], measured=[names[i] for i in cheap["sensors"]])
axes[0].set_title("cheapest observable design", fontsize=9)
ax = axes[1]
others = obs[~obs.index.isin(best.index)]
counts = others.groupby(["cost", "trace"]).size().reset_index(name="n")
ax.scatter(counts["cost"], counts["trace"], s=14 + 10 * (counts["n"] - 1),
           color=PALETTE["gray"], label="other observable sets")
ax.scatter(best["cost"], best["trace"], s=30, color=PALETTE["blue"],
           label="smallest variance")
ax.scatter([cheap["cost"]], [cheap["trace"]], s=40, marker="s",
           color=PALETTE["orange"], label="cheapest")
ax.set_xlabel("cost of the three meters")
ax.set_ylabel("sum of variances")
ax.legend(loc="upper right", fontsize=7)
fig.subplots_adjust(wspace=0.3)
plt.show()
