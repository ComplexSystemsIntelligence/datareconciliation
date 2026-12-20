"""
Temporal hierarchies: hourly readings and a daily fiscal total
==============================================================

Aggregation also happens in time. An online flow meter reports hourly
quantities with an error of 3 percent; a fiscal meter at the custody transfer
point, calibrated and certified, reports only the daily total, with an error of
0.3 percent. The hourly values of a day must add up to the daily total: 24
variables and one constraint per day, a temporal hierarchy (Athanasopoulos et
al. 2017).

Reconciling the hourly readings against the daily total distributes the
difference over the hours in proportion to their variances. The example
reconciles 30 days and compares the hourly errors before and after.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile_linear
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(14)

# [snippet:temporal]
days, H = 30, 24
hours = np.arange(days * H)
truth = (
    100
    + 20 * np.sin(2 * np.pi * (hours % H) / H)
    + 5 * rng.standard_normal(days * H).cumsum() / 10
)
truth = np.clip(truth, 40, None)  # t per hour
hourly = (
    truth * (1 + 0.03 * rng.standard_normal(truth.size)) + 1.5
)  # 3 % noise and a 1.5 t/h offset
A = np.r_[np.ones(H), -1.0][None, :]  # sum of hours - daily total = 0
rec = np.empty_like(hourly)
for d in range(days):
    sl = slice(d * H, (d + 1) * H)
    total = truth[sl].sum() * (1 + 0.003 * rng.standard_normal())
    y = np.r_[hourly[sl], total]
    sig = np.r_[0.03 * hourly[sl], 0.003 * total]
    rec[sl] = reconcile_linear(A, y, sig).x_hat[:H]
for name, v in [("hourly meter", hourly), ("reconciled", rec)]:
    e = v - truth
    print(
        f"{name:13s}: mean error {e.mean():+.2f} t/h, RMS error "
        f"{np.sqrt(np.mean(e**2)):.2f} t/h"
    )
# [/snippet:temporal]

fig, ax = plt.subplots(figsize=(6.2, 2.6))
k = slice(0, 72)
ax.plot(
    hours[k],
    hourly[k],
    color=PALETTE["gray"],
    lw=0.8,
    label="hourly meter",
)
ax.plot(
    hours[k],
    rec[k],
    color=PALETTE["blue"],
    lw=1.2,
    label="reconciled with daily totals",
)
ax.plot(
    hours[k],
    truth[k],
    color=PALETTE["verm"],
    lw=1.0,
    ls="--",
    label="true",
)
ax.set_xlabel("hour")
ax.set_ylabel("t/h")
ax.legend(ncols=3, fontsize=7, loc="upper left")
