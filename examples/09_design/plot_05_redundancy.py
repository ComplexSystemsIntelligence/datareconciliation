"""
Adding redundancy: precision, estimability and fault detection
==============================================================

A minimum observable network computes every flow but checks nothing: a
failing meter goes unnoticed and its error spreads to the computed flows. The
example starts from an optimal minimal design of the ammonia plant (meters on
F2, F5, F7), adds one, two and three meters and reports for every design the
four structural and statistical properties of this chapter: the sum of the
variances (Narasimhan and Jordache, 1999, Examples 10-3 and 10-4), the degree
of redundancy, the degree of estimability of the least protected flow, and the
power of the measurement test for a bias of three standard deviations.
"""

# %%
import itertools

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation.benchmarks import ammonia_flowsheet
from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:redundancy]
from datareconciliation.placement import (degree_of_estimability,
                                          detection_power,
                                          placement_criteria)

net, _ = ammonia_flowsheet()
A, names = net.incidence(), net.stream_names
sigma = np.ones(8)
base = [names.index(s) for s in ("F2", "F5", "F7")]
rest = [j for j in range(8) if j not in base]
J0 = placement_criteria(A, np.isin(range(8), base), sigma)["trace"]
rows = []
for k in (0, 1, 2, 3):
    for extra in itertools.combinations(rest, k):
        q = np.isin(range(8), base + list(extra))
        c = placement_criteria(A, q, sigma)
        est = min(degree_of_estimability(A, q, j) for j in range(8))
        rows.append({"added": " ".join(names[i] for i in extra) or "-",
                     "k": k, "change of J": c["trace"] - J0,
                     "redundancy": c["redundancy"], "estimability": est,
                     "min power": c["min_power"]})
tab = pd.DataFrame(rows)
best = tab.loc[tab.groupby("k")["change of J"].idxmin()]
print(f"J of the minimal design: {J0:.2f}")
print(best.round(2).to_string(index=False))
# [/snippet:redundancy]

# %%
# Power of the measurement test of every meter for the minimal design plus
# F1, and for the best design with three added meters.
q1 = np.isin(range(8), base + [names.index("F1")])
q3 = np.isin(range(8), base + [names.index(s) for s in ("F1", "F6", "F8")])
p1 = detection_power(A, q1, sigma, bias=3.0)
p3 = detection_power(A, q3, sigma, bias=3.0)
print("power, F2 F5 F7 + F1:", np.round(p1, 2))
print("power, F2 F5 F7 + F1 F6 F8:", np.round(p3, 2))
fig, ax = plt.subplots(figsize=(6.0, 2.4))
pos = np.arange(8)
ax.bar(pos - 0.2, np.nan_to_num(p1), 0.4, color=PALETTE["gray"],
       label="F2 F5 F7 + F1 (4 meters)")
ax.bar(pos + 0.2, np.nan_to_num(p3), 0.4, color=PALETTE["blue"],
       label="F2 F5 F7 + F1 F6 F8 (6 meters)")
ax.set_xticks(pos, names)
ax.set_ylabel("power for a 3-sigma bias")
ax.set_ylim(0, 1.05)
ax.legend(loc="upper left", fontsize=7, ncol=2)
plt.show()
