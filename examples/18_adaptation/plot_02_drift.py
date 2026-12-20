"""
Matching the adaptation to the change: a catalyst that loses activity
====================================================================

The melt-index reactor of chapter 16 is run for 60 days with a slowly
deactivating catalyst: the instantaneous ``ln MI`` falls by 0.006 per day,
and on day 40 a new catalyst batch lowers it by a further 0.12. The online
measurements do not see either change; only the laboratory does, four-hourly
and one hour late.

The hybrid model of chapter 16 (learned kinetics, known mixing, reconciled
discharge rate) is trained on the first 15 days and then run in five ways:
unchanged, with a bias update from the laboratory, with recursive least
squares (recursive PLS with all components) and with moving windows of 30
laboratory samples, and as a just-in-time model.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression, Ridge

from datareconciliation.benchmarks import simulate_polymer
from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.softsensors import (
    JustInTimeRegressor,
    MovingWindowRegressor,
    RecursivePLS,
    mixing_filter,
    regression_metrics,
)

use_style()

# [snippet:drift]
shift = lambda t: (
    -0.006 * t / 24 + np.where(t > 40 * 24, -0.12, 0.0)
)  # unseen by the online meters
df = simulate_polymer(
    days=60, grade_order=[0, 1, 2, 4, 3] * 5, seed=5, shift=shift
)
dt, W = 0.1, 60.0
phi = np.column_stack(
    [np.ones(len(df)), np.log(df["r_meas"].clip(0.01)), 1 / df["T_meas"]]
)
F = mixing_filter(
    phi, W / df["P"].to_numpy(), dt
)  # discharge rate as reconciled in chapter 16
lab = df["lnMI_lab"].to_numpy()
t = df.index.to_numpy()
labelled = np.flatnonzero(~np.isnan(lab))
first = labelled[t[labelled] < 15 * 24]  # training laboratory samples
later = labelled[t[labelled] >= 15 * 24]
# [/snippet:drift]


# [snippet:adapt]
def run(model):
    """Predict every 6 min; a laboratory value is used 1 h after its sample was taken."""
    model.fit(F[first], lab[first])
    p, j = np.empty(len(df)), 0
    for i in range(len(df)):
        p[i] = np.ravel(model.predict(F[i : i + 1]))[0]
        if j < len(later) and i == later[j] + 10:
            model.update(
                F[later[j] : later[j] + 1], lab[later[j] : later[j] + 1]
            )
            j += 1
    return p


static = (
    LinearRegression(fit_intercept=False)
    .fit(F[first], lab[first])
    .predict(F)
)
pred = {
    "static": static,
    "recursive LS (memory 10)": run(RecursivePLS(3, forgetting=0.9)),
    "moving window (30)": run(
        MovingWindowRegressor(
            LinearRegression(fit_intercept=False), window=30
        )
    ),
    "just-in-time (30)": run(JustInTimeRegressor(Ridge(1e-6), k=30)),
}
bias, b, j = np.zeros(len(df)), 0.0, 0
for i in range(len(df)):
    bias[i] = b
    if j < len(later) and i == later[j] + 10:
        b = 0.7 * b + 0.3 * (lab[later[j]] - static[later[j]])
        j += 1
pred["bias update"] = static + bias
after = t >= 15 * 24
for k, p in pred.items():
    print(
        f"{k:25s}: RMSE of ln MI "
        f"{regression_metrics(df['lnMI'][after], p[after])['RMSE']:.3f}"
    )
# [/snippet:adapt]

# %%
fig, ax = plt.subplots(figsize=(6.2, 3.0))
d = t / 24
cols = {
    "static": PALETTE["gray"],
    "bias update": PALETTE["orange"],
    "recursive LS (memory 10)": PALETTE["blue"],
    "moving window (30)": PALETTE["green"],
    "just-in-time (30)": PALETTE["purple"],
}
for k, c in cols.items():
    ax.plot(
        d[after],
        (pred[k] - df["lnMI"].to_numpy())[after],
        color=c,
        lw=0.9,
        label=k,
    )
ax.axhline(0, color="#111827", lw=0.6)
ax.axvline(40, color=PALETTE["verm"], ls=":", lw=1.0)
ax.text(
    40.4, -0.1, "new catalyst batch", color=PALETTE["verm"], fontsize=7.5
)
ax.set_ylim(-0.12, 0.42)
ax.set_xlabel("day")
ax.set_ylabel("error of ln MI")
ax.legend(
    ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7.5
)
plt.show()
