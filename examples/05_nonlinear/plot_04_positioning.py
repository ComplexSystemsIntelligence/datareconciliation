"""
Beyond process plants: reconciling an indoor positioning system
===============================================================

Reconciliation is not limited to balances. An ultra-wideband (UWB) positioning
system in a warehouse measures the distances between a tag on a forklift and four
anchors in the corners of a 20 m x 10 m hall. The position of the tag is not
measured; it is linked to the measured distances by the geometry,

``d_i = || p - a_i ||``,  i = 1..4,

four nonlinear constraints in four measured and two unmeasured variables: two
degrees of redundancy. The layout of the warehouse adds knowledge: the forklift
drives along an aisle at y = 4 m, one more constraint. Rácz-Szabó, Ruppert and
Abonyi (2024) used such layout constraints to improve the position data of a
real warehouse.

The example tracks the forklift along the aisle with and without the aisle
constraint and compares the position errors.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile_nonlinear
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(12)

# [snippet:geometry]
anchors = np.array([[0.0, 0.0], [20.0, 0.0], [20.0, 10.0], [0.0, 10.0]])
path = np.column_stack([np.linspace(2, 18, 60), np.full(60, 4.0)])     # true positions on the aisle
D = np.linalg.norm(path[:, None, :] - anchors[None], axis=2)          # true distances
sigma_d = 0.30                                                         # m
Dm = D + rng.normal(0, sigma_d, D.shape)


def ranges(v):                           # v = (d1, d2, d3, d4, px, py)
    return v[:4] - np.linalg.norm(v[4:] - anchors, axis=1)


def ranges_and_aisle(v):
    return np.r_[ranges(v), v[5] - 4.0]
# [/snippet:geometry]

# [snippet:track]
sig = np.r_[np.full(4, sigma_d), np.nan, np.nan]
est = {"ranges": [], "ranges + aisle": []}
for d in Dm:
    y = np.r_[d, np.nan, np.nan]
    x0 = np.r_[d, 10.0, 5.0]
    est["ranges"].append(reconcile_nonlinear(ranges, y, sig, x0).x_hat[4:])
    est["ranges + aisle"].append(reconcile_nonlinear(ranges_and_aisle, y, sig, x0).x_hat[4:])
for k, v in est.items():
    err = np.linalg.norm(np.array(v) - path, axis=1)
    print(f"{k:15s}: RMS position error {np.sqrt(np.mean(err ** 2)):.3f} m")
# [/snippet:track]

fig, ax = plt.subplots(figsize=(6.0, 3.2))
ax.plot(*anchors.T, "^", color=PALETTE["gray"], ms=8, label="anchors")
ax.plot(*path.T, color=PALETTE["verm"], lw=1.2, label="true path")
P1, P2 = np.array(est["ranges"]), np.array(est["ranges + aisle"])
ax.plot(*P1.T, ".", color=PALETTE["sky"], ms=5, label="from ranges")
ax.plot(*P2.T, ".", color=PALETTE["blue"], ms=5, label="ranges + aisle constraint")
ax.set_xlim(-1, 21)
ax.set_ylim(-1, 11)
ax.set_aspect("equal")
ax.set_xlabel("x (m)")
ax.set_ylabel("y (m)")
ax.legend(loc="upper center", ncols=2, fontsize=7)
