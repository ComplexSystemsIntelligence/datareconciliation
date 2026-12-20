> Narasimhan and Jordache (1999, Chapter 10) design the flow meters of a simplified ammonia plant with five units and eight streams. Three meters are the minimum: every consistent flow vector has 8 - 5 = 3 independent coordinates.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_04_ammonia.html

# Minimum observable networks of the ammonia plant

Narasimhan and Jordache (1999, Chapter 10) design the flow meters of a simplified ammonia plant with five units and eight streams. Three meters are the minimum: every consistent flow vector has 8 - 5 = 3 independent coordinates. The example enumerates every set of three meters, keeps the observable ones, finds those with the smallest sum of estimation variances (unit variance for every meter) and the cheapest one with the sensor costs of the book, and reproduces the numbers of Examples 10-2, 10-5 and 10-8.

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.benchmarks import [ammonia_flowsheet](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.ammonia_flowsheet.html#datareconciliation.benchmarks.ammonia_flowsheet)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [plot_network](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_network.html#datareconciliation.plotting.plot_network), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
from datareconciliation.placement import [SensorPlacementProblem](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.SensorPlacementProblem.html#datareconciliation.placement.SensorPlacementProblem)

net, cost = [ammonia_flowsheet](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.ammonia_flowsheet.html#datareconciliation.benchmarks.ammonia_flowsheet)()
A, names = net.incidence(), net.stream_names
problem = [SensorPlacementProblem](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.SensorPlacementProblem.html#datareconciliation.placement.SensorPlacementProblem)(A=A, cost=cost.to_numpy())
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

```

```
sets of three meters: 56, observable: 32
smallest sum of variances: 11.00
['F1 F2 F6', 'F1 F3 F6', 'F1 F4 F6', 'F2 F5 F7', 'F3 F5 F7', 'F4 F5 F7']
cheapest: F5 F6 F8, cost 4.5

```

Flowsheet with the cheapest design, and the trade-off of all observable minimal designs between cost and the sum of variances (marker area grows with the number of designs at the same point).

```Python
fig, axes = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(7.4, 2.9),
                         gridspec_kw={"width_ratios": [1.25, 1]})
[plot_network](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_network.html#datareconciliation.plotting.plot_network)(net, ax=axes[0], measured=[names[i] for i in cheap["sensors"]])
axes[0].set_title("cheapest observable design", fontsize=9)
ax = axes[1]
others = obs[~obs.index.isin(best.index)]
counts = others.groupby(["cost", "trace"]).size().reset_index(name="n")
ax.scatter(counts["cost"], counts["trace"], s=14 + 10 * (counts["n"] - 1),
           color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], label="other observable sets")
ax.scatter(best["cost"], best["trace"], s=30, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
           label="smallest variance")
ax.scatter([cheap["cost"]], [cheap["trace"]], s=40, marker="s",
           color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"], label="cheapest")
ax.set_xlabel("cost of the three meters")
ax.set_ylabel("sum of variances")
ax.legend(loc="upper right", fontsize=7)
fig.subplots_adjust(wspace=0.3)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![cheapest observable design](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_04_ammonia_001.png)

```
/home/runner/work/datareconciliation/datareconciliation/docs/_gallery_src/09_design/plot_04_ammonia.py:57: UserWarning: This figure was using a layout engine that is incompatible with subplots_adjust and/or tight_layout; not calling subplots_adjust.
  fig.subplots_adjust(wspace=0.3)

```

**Total running time of the script:** (0 minutes 0.145 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
