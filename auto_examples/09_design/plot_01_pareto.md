> The precision of reconciled values can be computed before a single value is measured (equation 4.4 of the book), so the choice of meters is an optimisation problem.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_01_pareto.html

# Choosing the meters: cost against precision

The precision of reconciled values can be computed before a single value is measured (equation 4.4 of the book), so the choice of meters is an optimisation problem. The teaching plant has seven streams and therefore 128 possible sets of flow meters. The example evaluates all of them for two key variables, the product F4 and the purge F7 (the purge is the loss of the plant), with a cost of one unit for a meter on a boundary stream and 1.5 units for a meter inside the recycle loop, and extracts the Pareto front: the sets that no other set beats in both cost and precision. For every Pareto-optimal set it also reports how many redundant meters it has and whether every redundant meter can be told apart from the others (no equivalent sets).

![plot 01 pareto](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_pareto_001.png)

```
observable sets: 90
                    meters  cost  max_sd_key  n_redundant  equivalent sets
                    F4, F7   2.0       1.200            0                0
                F1, F4, F7   3.0       0.949            3                1
        F1, F3, F4, F5, F7   6.0       0.907            5                2
    F1, F2, F3, F4, F5, F7   7.5       0.889            6                1
F1, F2, F3, F4, F5, F6, F7   9.0       0.873            7                0

(0.7, 4.7)

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import (
    enumerate_sensor_sets,
    equivalent_sets,
    pareto_front,
)
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
net, x = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
B, names = net.incidence(), net.stream_names
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4]
)  # meter on each stream
cost = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [1.0, 1.5, 1.5, 1.0, 1.5, 1.5, 1.0]
)  # boundary 1, inside the loop 1.5
key = [names.index("F4"), names.index("F7")]
sets = enumerate_sensor_sets(B, sigma, key=key, cost=cost)
front = pareto_front(sets, cost="cost", quality="max_sd_key")
front["meters"] = [
    ", ".join(names[i] for i in s) for s in front["sensors"]
]
front["equivalent sets"] = [
    len(equivalent_sets(B, [names[i] for i in s], names))
    for s in front["sensors"]
]
print("observable sets:", len(sets))
cols = ["meters", "cost", "max_sd_key", "n_redundant", "equivalent sets"]
print(front[cols].round(3).to_string(index=False))
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 3.0))
ax.scatter(
    sets["cost"],
    sets["max_sd_key"],
    s=12,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    alpha=0.6,
    label="all observable sets",
)
ax.plot(
    front["cost"],
    front["max_sd_key"],
    "-o",
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    ms=5,
    label="Pareto front",
)
labels = "ABCDEFGH"
for k, (_, r) in enumerate(front.iterrows()):
    ax.annotate(
        labels[k],
        (r["cost"], r["max_sd_key"]),
        xytext=(0, 6),
        textcoords="offset points",
        fontsize=8,
        ha="center",
        color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
        fontweight="bold",
    )
key_text = "\n".join(
    f"{labels[k]}: {m}" for k, m in enumerate(front["meters"])
)
ax.text(
    0.99,
    0.98,
    key_text,
    transform=ax.transAxes,
    ha="right",
    va="top",
    fontsize=7,
    family="monospace",
    multialignment="left",
    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec="#D1D5DB"),
)
ax.set_xlabel("cost of the meters")
ax.set_ylabel("worst σ of F4 and F7 (kg/h)")
ax.legend(loc="upper left")
ax.set_ylim(0.7, 4.7)

```

**Total running time of the script:** (0 minutes 0.123 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
