> The melt index of a polyethylene grade is measured in the laboratory every four hours; operators need it continuously, above all during grade changes. The structure used here goes back to McAuley and MacGregor (1991):

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_02_melt_index.html

# A melt-index soft sensor: learned kinetics, known mixing, reconciled flows

The melt index of a polyethylene grade is measured in the laboratory every four hours; operators need it continuously, above all during grade changes. The structure used here goes back to McAuley and MacGregor (1991):

- the polymer made at time t has an *instantaneous* melt index that depends on the hydrogen-to-ethylene ratio `r` and the temperature `T`, `lnMI_i=b0+b1lnr+b2/T`, with unknown coefficients;

- the bed is a well-mixed blend: `lnMI` follows `lnMI_i` through a first- order lag with the residence time `tau=W/P` (bed mass over discharge rate).

Because the mixing filter is linear, the filtered features `[1,lnr,1/T]` enter the laboratory values linearly and the coefficients follow from ordinary least squares. The residence time needs the discharge rate `P`, whose meter is poor and reads 15 % high; the mass balance `E=P+V` with good ethylene and vent meters lets reconciliation correct it.

The model is trained on 30 days with four grades and tested on the next 30 days, which include a grade never seen in training.

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)

from datareconciliation.benchmarks import [simulate_polymer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_polymer.html#datareconciliation.benchmarks.simulate_polymer)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import (
    [mixing_filter](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.mixing_filter.html#datareconciliation.softsensors.mixing_filter),
    [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics),
)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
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
df = [simulate_polymer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_polymer.html#datareconciliation.benchmarks.simulate_polymer)(days=60, grade_order=order, sigma={"P": 1.0}, seed=3)
df["P_meas"] *= 1.15  # discharge meter reads 15 % high
dt, W = 0.1, 60.0  # h, t
train = df.index < 30 * 24
A = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[1.0, -1.0, -1.0]])  # E - P - V = 0
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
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
phi = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
    [[np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(len(df)), [np.log](https://numpy.org/doc/stable/reference/generated/numpy.log.html#numpy.log)(df["r_meas"].clip(0.01)), 1 / df["T_meas"]]
)
lab = df["lnMI_lab"].to_numpy()
has = ~[np.isnan](https://numpy.org/doc/stable/reference/generated/numpy.isnan.html#numpy.isnan)(lab)
pred = {}
for name, P in [
    ("hybrid, metered P", df["P_meas"]),
    ("hybrid, reconciled P", df["P_rec"]),
]:
    F = [mixing_filter](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.mixing_filter.html#datareconciliation.softsensors.mixing_filter)(
        phi, W / P.to_numpy(), dt
    )  # the known mixing dynamics
    b = (
        [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)(fit_intercept=False)
        .fit(F[has & train], lab[has & train])
        .coef_
    )
    pred[name] = F @ b
    print(f"{name}: ln MI_i = {b[0]:.1f} + {b[1]:.2f} ln r {b[2]:+.0f}/T")
b = (
    [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)(fit_intercept=False)
    .fit(phi[has & train], lab[has & train])
    .coef_
)
pred["static regression"] = (
    phi @ b
)  # the same features without the dynamics
pred["laboratory hold"] = [pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)(lab, index=df.index).ffill().to_numpy()
since = (
    df.groupby((df["grade"].diff() != 0).cumsum()).cumcount() * dt
)  # hours since a grade change
test = ~train
for name, p in pred.items():
    all_ = [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(df["lnMI"][test], p[test])["RMSE"]
    tr = [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(
        df["lnMI"][test & (since < 12)], p[test & (since < 12)]
    )["RMSE"]
    print(
        f"{name:22s}: RMSE of ln MI {all_:.3f} (test), {tr:.3f} (first 12 h "
        f"of a grade)"
    )

```

```
mean discharge: meter 22.28, reconciled 19.45, true 19.38 t/h
hybrid, metered P: ln MI_i = 26.0 + 1.15 ln r -8504/T
hybrid, reconciled P: ln MI_i = 27.1 + 1.15 ln r -8923/T
hybrid, metered P     : RMSE of ln MI 0.023 (test), 0.050 (first 12 h of a grade)
hybrid, reconciled P  : RMSE of ln MI 0.007 (test), 0.006 (first 12 h of a grade)
static regression     : RMSE of ln MI 0.199 (test), 0.459 (first 12 h of a grade)
laboratory hold       : RMSE of ln MI 0.155 (test), 0.366 (first 12 h of a grade)

```

The first transition to the new grade (day 30) and the next change.

```Python
w = (df.index >= 29.5 * 24) & (df.index <= 34 * 24)
d = df.index[w] / 24
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(
    2,
    1,
    figsize=(6.2, 4.0),
    sharex=True,
    gridspec_kw={"height_ratios": [2, 1]},
)
ax[0].plot(
    d,
    [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(df["lnMI"][w]),
    color="#111827",
    lw=2.0,
    label="true melt index",
)
ax[0].plot(
    d[has[w]],
    [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(lab[w][has[w]]),
    "o",
    color="#111827",
    ms=3.5,
    mfc="white",
    label="laboratory",
)
style = {
    "static regression": ([PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"], "--"),
    "laboratory hold": ([PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], ":"),
    "hybrid, metered P": ([PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], "-"),
    "hybrid, reconciled P": ([PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], "-"),
}
for name, (c, ls) in style.items():
    ax[0].plot(
        d, [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(pred[name][w]), color=c, ls=ls, lw=1.2, label=name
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
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 02 melt index](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_02_melt_index_001.png)

**Total running time of the script:** (0 minutes 0.233 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
