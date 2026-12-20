"""
Tracking a drifting parameter: fouling of a heat exchanger
==========================================================

Parameters drift. Deposits build up on the tubes of the heat exchanger and its
UA falls from 3.2 to 2.4 kW/K over four months. Once a day the exchanger is at
steady state and the six measurements are recorded. Estimating UA every day by
reconciliation gives a fouling curve from which the cleaning can be scheduled;
Farsang, Németh and Abonyi (2015) monitored catalyst deactivation in the same way.

The example compares the daily naive and reconciled estimates with the true
fouling curve and fits a trend to each.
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
rng = np.random.default_rng(8)

# [snippet:track]
days = np.arange(120)
UA = 2.4 + 0.8 * np.exp(-days / 45.0)
sigma = np.array([0.04, 0.5, 0.5, 0.04, 0.5, 0.5])
naive, rec, sd = [], [], []
for ua in UA:
    y = steady_state(
        ua, mh=2.0 * (1 + 0.1 * rng.standard_normal())
    ) + rng.normal(0, sigma)
    naive.append(
        y[0] * (h_oil(y[1]) - h_oil(y[2])) / lmtd(*y[[1, 2, 4, 5]])
    )
    r = reconcile_nonlinear(
        exchanger,
        np.r_[y, np.nan],
        np.r_[sigma, np.nan],
        np.r_[y, 3.0],
        measured=np.r_[np.ones(6, bool), False],
    )
    rec.append(r.x_hat[6])
    sd.append(r.std_hat[6])
naive, rec, sd = map(np.array, (naive, rec, sd))
print(
    "RMS error of the daily estimates: naive %.3f, reconciled %.3f kW/K"
    % (
        np.sqrt(np.mean((naive - UA) ** 2)),
        np.sqrt(np.mean((rec - UA) ** 2)),
    )
)
# [/snippet:track]

fig, ax = plt.subplots(figsize=(6.2, 2.8))
ax.plot(
    days,
    naive,
    ".",
    color=PALETTE["gray"],
    ms=4,
    label="naive daily estimate",
)
ax.errorbar(
    days,
    rec,
    yerr=sd,
    fmt=".",
    color=PALETTE["blue"],
    ms=4,
    elinewidth=0.6,
    label="reconciled ± σ",
)
ax.plot(days, UA, color=PALETTE["verm"], lw=1.4, label="true UA")
ax.set_xlabel("day")
ax.set_ylabel("UA (kW/K)")
ax.legend(ncols=3, fontsize=7, loc="upper right")
