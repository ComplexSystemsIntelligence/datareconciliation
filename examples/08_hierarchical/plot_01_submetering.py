"""
Sub-metering: when the sub-meters do not add up
===============================================

The electricity of a site is measured by a precise fiscal meter at the grid
connection, by two plant meters and by sub-meters on five process units. The
sum of the sub-meters never equals the plant meter, and the plant meters never
add up to the site meter. The hierarchy is a set of linear constraints,
``parent = sum of children``, and reconciliation makes the readings coherent,
weighting every meter by its uncertainty. One unit (U5) has no sub-meter; its
consumption follows from the difference of its plant meter and the other
sub-meters.

The example reconciles one day of readings (MWh) and checks the precision of
the reconciled values by simulation.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation import Hierarchy, reconcile_linear
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(3)

# [snippet:hierarchy]
h = Hierarchy(
    {"Site": ["P1", "P2"], "P1": ["U1", "U2", "U3"], "P2": ["U4", "U5"]}
)
A = h.constraint_matrix()
truth = pd.Series(
    {"U1": 42.0, "U2": 18.0, "U3": 25.0, "U4": 61.0, "U5": 14.0}
)
x = h.summing_matrix() @ truth[h.bottom].to_numpy()
rel = {
    "Site": 0.005,
    "P1": 0.01,
    "P2": 0.01,
    "U1": 0.03,
    "U2": 0.03,
    "U3": 0.03,
    "U4": 0.03,
    "U5": np.nan,
}
sigma = np.array([rel[s] * v for s, v in zip(h.series, x)])
measured = np.isfinite(sigma)
y = np.where(measured, x + rng.normal(0, np.nan_to_num(sigma)), np.nan)
res = reconcile_linear(A, y, sigma, measured, names=h.series)
table = res.to_frame()[
    ["measured", "sigma", "reconciled", "sigma_hat", "status"]
]
table.insert(0, "true", x)
print(table.round(2))
m = dict(zip(h.series, y))
print(
    "site - plants: %.2f MWh, P1 - its units: %.2f MWh"
    % (
        m["Site"] - m["P1"] - m["P2"],
        m["P1"] - m["U1"] - m["U2"] - m["U3"],
    )
)
# [/snippet:hierarchy]

fig, ax = plt.subplots(figsize=(6.0, 2.7))
pos = np.arange(len(h.series))
ax.bar(
    pos - 0.2, 100 * sigma / x, 0.4, color=PALETTE["gray"], label="meter"
)
ax.bar(
    pos + 0.2,
    100 * res.std_hat / x,
    0.4,
    color=PALETTE["blue"],
    label="reconciled",
)
ax.set_xticks(pos, h.series)
ax.set_ylabel("relative σ (%)")
ax.legend(loc="upper left")
