> A minimum observable network computes every flow but checks nothing: a failing meter goes unnoticed and its error spreads to the computed flows.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_05_redundancy.html

# Adding redundancy: precision, estimability and fault detection

A minimum observable network computes every flow but checks nothing: a failing meter goes unnoticed and its error spreads to the computed flows. The example starts from an optimal minimal design of the ammonia plant (meters on F2, F5, F7), adds one, two and three meters and reports for every design the four structural and statistical properties of this chapter: the sum of the variances (Narasimhan and Jordache, 1999, Examples 10-3 and 10-4), the degree of redundancy, the degree of estimability of the least protected flow, and the power of the measurement test for a bias of three standard deviations.

```Python
import itertools

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation.benchmarks import [ammonia_flowsheet](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.ammonia_flowsheet.html#datareconciliation.benchmarks.ammonia_flowsheet)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
from datareconciliation.placement import ([degree_of_estimability](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.degree_of_estimability.html#datareconciliation.placement.degree_of_estimability),
                                          [detection_power](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.detection_power.html#datareconciliation.placement.detection_power),
                                          [placement_criteria](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.placement_criteria.html#datareconciliation.placement.placement_criteria))

net, _ = [ammonia_flowsheet](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.ammonia_flowsheet.html#datareconciliation.benchmarks.ammonia_flowsheet)()
A, names = net.incidence(), net.stream_names
sigma = [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(8)
base = [names.index(s) for s in ("F2", "F5", "F7")]
rest = [j for j in range(8) if j not in base]
J0 = [placement_criteria](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.placement_criteria.html#datareconciliation.placement.placement_criteria)(A, [np.isin](https://numpy.org/doc/stable/reference/generated/numpy.isin.html#numpy.isin)(range(8), base), sigma)["trace"]
rows = 
for k in (0, 1, 2, 3):
    for extra in [itertools.combinations](https://docs.python.org/3/library/itertools.html#itertools.combinations)(rest, k):
        q = [np.isin](https://numpy.org/doc/stable/reference/generated/numpy.isin.html#numpy.isin)(range(8), base + list(extra))
        c = [placement_criteria](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.placement_criteria.html#datareconciliation.placement.placement_criteria)(A, q, sigma)
        est = min([degree_of_estimability](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.degree_of_estimability.html#datareconciliation.placement.degree_of_estimability)(A, q, j) for j in range(8))
        rows.append({"added": " ".join(names[i] for i in extra) or "-",
                     "k": k, "change of J": c["trace"] - J0,
                     "redundancy": c["redundancy"], "estimability": est,
                     "min power": c["min_power"]})
tab = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(rows)
best = tab.loc[tab.groupby("k")["change of J"].idxmin()]
print(f"J of the minimal design: {J0:.2f}")
print(best.round(2).to_string(index=False))

```

```
J of the minimal design: 11.00
   added  k  change of J  redundancy  estimability  min power
       -  0         0.00           0             1       0.00
      F1  1        -3.33           1             1       0.00
   F1 F6  2        -6.00           2             2       0.23
F1 F6 F8  3        -7.00           3             3       0.31

```

Power of the measurement test of every meter for the minimal design plus F1, and for the best design with three added meters.

```Python
q1 = [np.isin](https://numpy.org/doc/stable/reference/generated/numpy.isin.html#numpy.isin)(range(8), base + [names.index("F1")])
q3 = [np.isin](https://numpy.org/doc/stable/reference/generated/numpy.isin.html#numpy.isin)(range(8), base + [names.index(s) for s in ("F1", "F6", "F8")])
p1 = [detection_power](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.detection_power.html#datareconciliation.placement.detection_power)(A, q1, sigma, bias=3.0)
p3 = [detection_power](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.detection_power.html#datareconciliation.placement.detection_power)(A, q3, sigma, bias=3.0)
print("power, F2 F5 F7 + F1:", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(p1, 2))
print("power, F2 F5 F7 + F1 F6 F8:", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(p3, 2))
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.4))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(8)
ax.bar(pos - 0.2, [np.nan_to_num](https://numpy.org/doc/stable/reference/generated/numpy.nan_to_num.html#numpy.nan_to_num)(p1), 0.4, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
       label="F2 F5 F7 + F1 (4 meters)")
ax.bar(pos + 0.2, [np.nan_to_num](https://numpy.org/doc/stable/reference/generated/numpy.nan_to_num.html#numpy.nan_to_num)(p3), 0.4, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
       label="F2 F5 F7 + F1 F6 F8 (6 meters)")
ax.set_xticks(pos, names)
ax.set_ylabel("power for a 3-sigma bias")
ax.set_ylim(0, 1.05)
ax.legend(loc="upper left", fontsize=7, ncol=2)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 05 redundancy](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_05_redundancy_001.png)

```
power, F2 F5 F7 + F1: [0.22 0.22  nan  nan 0.    nan 0.22  nan]
power, F2 F5 F7 + F1 F6 F8: [0.31 0.31  nan  nan 0.31 0.31 0.31 0.31]

```

**Total running time of the script:** (0 minutes 0.214 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
