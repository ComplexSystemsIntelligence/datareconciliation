"""
Choosing the meters: cost against precision
===========================================

The precision of reconciled values can be computed before a single value is
measured (equation 4.4 of the book), so the choice of meters is an optimisation
problem. The teaching plant has seven streams and therefore 128 possible sets
of flow meters. The example evaluates all of them for two key variables, the
product F4 and the purge F7 (the purge is the loss of the plant), with a cost of
one unit for a meter on a boundary stream and 1.5 units for a meter inside the
recycle loop, and extracts the Pareto front: the sets that no other set beats
in both cost and precision. For every Pareto-optimal set it also reports how
many redundant meters it has and whether every redundant meter can be told apart
from the others (no equivalent sets).
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import enumerate_sensor_sets, equivalent_sets, pareto_front
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:enumerate]
net, x = teaching_plant()
B, names = net.incidence(), net.stream_names
sigma = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])          # meter on each stream
cost = np.array([1.0, 1.5, 1.5, 1.0, 1.5, 1.5, 1.0])            # boundary 1, inside the loop 1.5
key = [names.index("F4"), names.index("F7")]
sets = enumerate_sensor_sets(B, sigma, key=key, cost=cost)
front = pareto_front(sets, cost="cost", quality="max_sd_key")
front["meters"] = [", ".join(names[i] for i in s) for s in front["sensors"]]
front["equivalent sets"] = [len(equivalent_sets(B, [names[i] for i in s], names))
                           for s in front["sensors"]]
print("observable sets:", len(sets))
cols = ["meters", "cost", "max_sd_key", "n_redundant", "equivalent sets"]
print(front[cols].round(3).to_string(index=False))
# [/snippet:enumerate]

fig, ax = plt.subplots(figsize=(6.0, 3.0))
ax.scatter(sets["cost"], sets["max_sd_key"], s=12, color=PALETTE["gray"], alpha=0.6, label="all observable sets")
ax.plot(front["cost"], front["max_sd_key"], "-o", color=PALETTE["blue"], ms=5, label="Pareto front")
for _, r in front.iterrows():
    ax.annotate(r["meters"], (r["cost"], r["max_sd_key"]), xytext=(4, 3), textcoords="offset points", fontsize=6.5)
ax.set_xlabel("cost of the meters")
ax.set_ylabel("worst σ of F4 and F7 (kg/h)")
ax.legend(loc="upper right")
