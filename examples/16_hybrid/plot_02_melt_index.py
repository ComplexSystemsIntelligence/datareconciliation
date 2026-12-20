"""
A melt-index soft sensor: learned kinetics, known mixing, reconciled flows
=========================================================================

The melt index of a polyethylene grade is measured in the laboratory every
four hours; operators need it continuously, above all during grade changes.
The structure used here goes back to McAuley and MacGregor (1991):

* the polymer made at time t has an *instantaneous* melt index that depends
  on the hydrogen-to-ethylene ratio ``r`` and the temperature ``T``,
  ``ln MI_i = b0 + b1 ln r + b2 / T``, with unknown coefficients;
* the bed is a well-mixed blend: ``ln MI`` follows ``ln MI_i`` through a first-
  order lag with the residence time ``tau = W / P`` (bed mass over discharge rate).

Because the mixing filter is linear, the filtered features
``[1, ln r, 1/T]`` enter the laboratory values linearly and the coefficients
follow from ordinary least squares. The residence time needs the discharge
rate ``P``, whose meter is poor and reads 15 % high; the mass balance
``E = P + V`` with good ethylene and vent meters lets reconciliation correct it.

The model is trained on 30 days with four grades and tested on the next 30
days, which include a grade never seen in training.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression

from datareconciliation.benchmarks import simulate_polymer
from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.softsensors import (
    mixing_filter,
    regression_metrics,
)

use_style()

# [snippet:data]
order = [
    0,
    1,
    2,
    4,
    0,
    1,
    2,
    4,
    0,
    1,
    3,
    2,
    3,
    1,
    0,
    3,
    4,
    2,
    3,
    1,
    0,
]  # grade 3 appears on day 30
df = simulate_polymer(days=60, grade_order=order, sigma={"P": 1.0}, seed=3)
df["P_meas"] *= 1.15  # discharge meter reads 15 % high
dt, W = 0.1, 60.0  # h, t
train = df.index < 30 * 24
# [/snippet:data]

# [snippet:reconcile]
A = np.array([[1.0, -1.0, -1.0]])  # E - P - V = 0
sigma = np.array(
    [0.15, 1.0, 0.03]
)  # t/h: ethylene, discharge, vent meters
Y = df[["E_meas", "P_meas", "V_meas"]].to_numpy()
r = Y @ A.T  # balance residual of every sample
K = (sigma**2 * A) / (
    A @ (sigma**2 * A).T
)  # WLS gain Sigma A^T (A Sigma A^T)^-1
df["P_rec"] = (Y - r * K)[:, 1]
print(
    f"mean discharge: meter {df.P_meas.mean():.2f}, reconciled "
    f"{df.P_rec.mean():.2f}, "
    f"true {df.P.mean():.2f} t/h"
)
# [/snippet:reconcile]

# [snippet:hybrid]
phi = np.column_stack(
    [np.ones(len(df)), np.log(df["r_meas"].clip(0.01)), 1 / df["T_meas"]]
)
lab = df["lnMI_lab"].to_numpy()
has = ~np.isnan(lab)
pred = {}
for name, P in [
    ("hybrid, metered P", df["P_meas"]),
    ("hybrid, reconciled P", df["P_rec"]),
]:
    F = mixing_filter(
        phi, W / P.to_numpy(), dt
    )  # the known mixing dynamics
    b = (
        LinearRegression(fit_intercept=False)
        .fit(F[has & train], lab[has & train])
        .coef_
    )
    pred[name] = F @ b
    print(f"{name}: ln MI_i = {b[0]:.1f} + {b[1]:.2f} ln r {b[2]:+.0f}/T")
b = (
    LinearRegression(fit_intercept=False)
    .fit(phi[has & train], lab[has & train])
    .coef_
)
pred["static regression"] = (
    phi @ b
)  # the same features without the dynamics
pred["laboratory hold"] = pd.Series(lab, index=df.index).ffill().to_numpy()
# [/snippet:hybrid]

# [snippet:score]
since = (
    df.groupby((df["grade"].diff() != 0).cumsum()).cumcount() * dt
)  # hours since a grade change
test = ~train
for name, p in pred.items():
    all_ = regression_metrics(df["lnMI"][test], p[test])["RMSE"]
    tr = regression_metrics(
        df["lnMI"][test & (since < 12)], p[test & (since < 12)]
    )["RMSE"]
    print(
        f"{name:22s}: RMSE of ln MI {all_:.3f} (test), {tr:.3f} (first 12 h "
        f"of a grade)"
    )
# [/snippet:score]

# %%
# The first transition to the new grade (day 30) and the next change.
w = (df.index >= 29.5 * 24) & (df.index <= 34 * 24)
d = df.index[w] / 24
fig, ax = plt.subplots(
    2,
    1,
    figsize=(6.2, 4.0),
    sharex=True,
    gridspec_kw={"height_ratios": [2, 1]},
)
ax[0].plot(
    d,
    np.exp(df["lnMI"][w]),
    color="#111827",
    lw=2.0,
    label="true melt index",
)
ax[0].plot(
    d[has[w]],
    np.exp(lab[w][has[w]]),
    "o",
    color="#111827",
    ms=3.5,
    mfc="white",
    label="laboratory",
)
style = {
    "static regression": (PALETTE["orange"], "--"),
    "laboratory hold": (PALETTE["gray"], ":"),
    "hybrid, metered P": (PALETTE["verm"], "-"),
    "hybrid, reconciled P": (PALETTE["blue"], "-"),
}
for name, (c, ls) in style.items():
    ax[0].plot(
        d, np.exp(pred[name][w]), color=c, ls=ls, lw=1.2, label=name
    )
    if name.startswith("hybrid"):
        ax[1].plot(
            d, pred[name][w] - df["lnMI"][w], color=c, lw=1.1, label=name
        )
ax[0].set_ylabel("melt index (g/10 min)")
ax[0].legend(
    ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7.5
)
ax[1].axhline(0, color="#9CA3AF", lw=0.6)
ax[1].set_ylabel("error of ln MI")
ax[1].set_xlabel("day")
ax[1].legend(loc="lower left", fontsize=7.5)
plt.show()
