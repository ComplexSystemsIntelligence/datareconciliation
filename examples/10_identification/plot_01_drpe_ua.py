"""
Estimating a model parameter with reconciliation
================================================

The heat exchanger of chapter 5 has a parameter that no instrument measures:
the product UA of its heat-transfer coefficient and area. It links the duty to
the logarithmic mean temperature difference, ``Q = UA * LMTD``. With the energy
balance this gives two constraints in six measured variables and one unknown
parameter: UA is observable and one degree of redundancy is left.

The naive estimate divides the measured duty by the measured LMTD. The
reconciled estimate treats UA as an unmeasured variable of the reconciliation
problem, so that the energy balance first makes the six measurements consistent.
The example compares the two over 300 samples of one steady state.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile_nonlinear
from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.benchmarks.heat_exchanger import (
    exchanger,
    h_oil,
    lmtd,
    steady_state,
)

use_style()
rng = np.random.default_rng(31)

# [snippet:drpe]
UA_true = 3.2  # kW/K
x = steady_state(UA_true)
sigma = np.array([0.04, 0.5, 0.5, 0.04, 0.5, 0.5])
Y = x + rng.normal(0, sigma, (300, 6))
naive = np.array(
    [
        y[0] * (h_oil(y[1]) - h_oil(y[2])) / lmtd(*y[[1, 2, 4, 5]])
        for y in Y
    ]
)
rec, rec_sd = [], []
for y in Y:
    r = reconcile_nonlinear(
        exchanger,
        np.r_[y, np.nan],
        np.r_[sigma, np.nan],
        np.r_[y, 3.0],
        measured=np.r_[np.ones(6, bool), False],
    )
    rec.append(r.x_hat[6])
    rec_sd.append(r.std_hat[6])
print("true UA %.2f kW/K" % UA_true)
print("naive:      mean %.3f  sd %.3f" % (np.mean(naive), np.std(naive)))
print(
    "reconciled: mean %.3f  sd %.3f  (predicted sd %.3f)"
    % (np.mean(rec), np.std(rec), np.mean(rec_sd))
)
# [/snippet:drpe]

fig, ax = plt.subplots(figsize=(6.0, 2.6))
bins = np.linspace(2.6, 3.8, 50)
ax.hist(
    naive,
    bins,
    color=PALETTE["gray"],
    alpha=0.7,
    label="naive: measured duty / measured LMTD",
)
ax.hist(
    rec,
    bins,
    histtype="step",
    lw=1.6,
    color=PALETTE["blue"],
    label="reconciled (UA as unknown)",
)
ax.axvline(UA_true, color=PALETTE["verm"], ls="--", lw=1.2, label="true")
ax.set_xlabel("UA (kW/K)")
ax.set_ylabel("samples")
ax.legend(fontsize=7)
