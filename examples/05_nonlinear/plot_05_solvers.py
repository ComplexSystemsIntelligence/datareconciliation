"""
Solving nonlinear reconciliation problems
=========================================

The bilinear problem of the teaching plant (example 1 of this section) is solved
from a poor starting point, the measured values with rough guesses for the
unmeasured flows and the extent of reaction, by three methods:

* successive linearisation (Knepper and Gorman 1980): linearise the
  constraints, solve the linear problem in closed form, repeat;
* sequential quadratic programming (SLSQP in SciPy);
* an interior-point/trust-region method (``trust-constr`` in SciPy).

All three reach the same solution; they differ in the path. The figure shows the
objective and the largest constraint violation after every iteration.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import (
    reconcile_nonlinear,
    successive_linearization,
)
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(21)

net, flows = teaching_plant()
B = net.incidence()


def balances(z):
    F, (w2, w3, w4, w5, xi) = z[:7], z[7:]
    F1, F2, F3, F4, F5, F6, F7 = F
    return np.concatenate(
        [
            B @ F,
            [
                F1 + F6 * w5 - F2 * w2,
                F2 * w2 - F3 * w3 - xi,
                F3 * w3 - F4 * w4 - F5 * w5,
            ],
        ]
    )


z_true = np.r_[flows.to_numpy(), 156 / 180, 66.2 / 180, 0.05, 0.70, 89.8]
sigma = np.array(
    [
        1.5,
        2.5,
        2.5,
        1.2,
        np.nan,
        1.6,
        np.nan,
        0.01,
        0.01,
        0.005,
        0.01,
        np.nan,
    ]
)
measured = np.isfinite(sigma)
y = np.where(
    measured, z_true + rng.normal(0, np.nan_to_num(sigma)), np.nan
)

# [snippet:solve]
x0 = np.where(measured, y, [0, 0, 0, 0, 50.0, 0, 50.0, 0, 0, 0, 0, 50.0])
runs = {
    "successive linearisation": successive_linearization(
        balances, y, sigma, x0, measured=measured
    ),
    "SQP (SLSQP)": reconcile_nonlinear(
        balances, y, sigma, x0, measured=measured, method="SLSQP"
    ),
    "trust-constr": reconcile_nonlinear(
        balances, y, sigma, x0, measured=measured, method="trust-constr"
    ),
}
for name, r in runs.items():
    print(
        f"{name:25s} iterations {len(r.info['history']):3d}  objective "
        f"{r.info['history'][-1][0]:.4f}"
        f"  max violation {r.info['max_constraint_violation']:.1e}  xi = "
        f"{r.x_hat[-1]:.3f}"
    )
# [/snippet:solve]

fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.6))
for (name, r), c in zip(
    runs.items(), [PALETTE["verm"], PALETTE["blue"], PALETTE["green"]]
):
    h = np.array(r.info["history"])
    axs[0].plot(
        np.arange(1, len(h) + 1),
        h[:, 0],
        "-o",
        ms=2.5,
        color=c,
        label=name,
    )
    axs[1].semilogy(
        np.arange(1, len(h) + 1),
        np.maximum(h[:, 1], 1e-14),
        "-o",
        ms=2.5,
        color=c,
    )
axs[0].set_xlabel("iteration")
axs[0].set_ylabel("objective")
axs[0].set_yscale("log")
axs[1].set_xlabel("iteration")
axs[1].set_ylabel("max |f(x)|")
axs[0].legend(fontsize=7)
