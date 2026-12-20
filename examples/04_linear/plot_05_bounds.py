"""
Bounds: when least squares returns a negative flow
==================================================

The closed-form solution of linear reconciliation knows nothing about the sign
of a flow. If a small flow is computed from large ones, its estimate can be
negative. Adding the bound ``x >= 0`` turns the problem into a quadratic
program, which the package solves when the closed-form solution violates a
bound.

The example runs the teaching plant at a low purge rate (0.8 kg/h instead of 8)
with the meters of the previous examples. The purge is computed as the
difference F1 - F4 of two meters with standard deviations of 1.5 and
1.2 kg/h, so in about a third of the samples its estimate is negative.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile
from datareconciliation.benchmarks import make_measurements, teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:bounds]
net, x = teaching_plant()
x = x.copy()
x["F7"], x["F5"], x["F4"] = 0.8, 80.8, 99.2  # low purge, still balanced
assert net.is_consistent(x.to_numpy())
meters = ["F1", "F2", "F3", "F4", "F6"]
sigma = {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6}
Y = make_measurements(
    x, [sigma.get(s, 1.0) for s in net.stream_names], n=400, seed=3
)
free, bounded, active = [], [], 0
for _, row in Y.iterrows():
    y = {s: row[s] for s in meters}
    free.append(reconcile(net, y, sigma).x_hat)
    r = reconcile(net, y, sigma, bounds=(0.0, np.inf))
    bounded.append(r.x_hat)
    active += "F7" in r.info["active"]
free, bounded = np.array(free), np.array(bounded)
print(
    "negative purge estimates without bounds: %d of %d"
    % ((free[:, 6] < 0).sum(), len(free))
)
print(
    "bound active on F7: %d; smallest bounded estimate %.3f"
    % (active, bounded[:, 6].min())
)
# [/snippet:bounds]

fig, ax = plt.subplots(figsize=(6.0, 2.6))
bins = np.linspace(-5, 6, 45)
ax.hist(
    free[:, 6], bins, color=PALETTE["gray"], alpha=0.7, label="closed form"
)
ax.hist(
    bounded[:, 6],
    bins,
    histtype="step",
    lw=1.6,
    color=PALETTE["blue"],
    label="with x ≥ 0 (QP)",
)
ax.axvline(0.8, color=PALETTE["verm"], lw=1.2, ls="--", label="true purge")
ax.set_xlabel("estimated purge F7 (kg/h)")
ax.set_ylabel("samples")
ax.legend()
