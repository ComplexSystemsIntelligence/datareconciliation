> The melt-index reactor of chapter 16 is run for 60 days with a slowly deactivating catalyst: the instantaneous ln MI falls by 0.006 per day, and on day 40 a new catalyst batch lowers it by a further 0.12.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_02_drift.html

# Matching the adaptation to the change: a catalyst that loses activity

The melt-index reactor of chapter 16 is run for 60 days with a slowly deactivating catalyst: the instantaneous `lnMI` falls by 0.006 per day, and on day 40 a new catalyst batch lowers it by a further 0.12. The online measurements do not see either change; only the laboratory does, four-hourly and one hour late.

The hybrid model of chapter 16 (learned kinetics, known mixing, reconciled discharge rate) is trained on the first 15 days and then run in five ways: unchanged, with a bias update from the laboratory, with recursive least squares (recursive PLS with all components) and with moving windows of 30 laboratory samples, and as a just-in-time model.

```Python
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression), [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)

from datareconciliation.benchmarks import [simulate_polymer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_polymer.html#datareconciliation.benchmarks.simulate_polymer)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import (
    [JustInTimeRegressor](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.JustInTimeRegressor.html#datareconciliation.softsensors.JustInTimeRegressor),
    [MovingWindowRegressor](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.MovingWindowRegressor.html#datareconciliation.softsensors.MovingWindowRegressor),
    [RecursivePLS](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.RecursivePLS.html#datareconciliation.softsensors.RecursivePLS),
    [mixing_filter](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.mixing_filter.html#datareconciliation.softsensors.mixing_filter),
    [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics),
)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
shift = lambda t: (
    -0.006 * t / 24 + [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(t > 40 * 24, -0.12, 0.0)
)  # unseen by the online meters
df = [simulate_polymer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_polymer.html#datareconciliation.benchmarks.simulate_polymer)(
    days=60, grade_order=[0, 1, 2, 4, 3] * 5, seed=5, shift=shift
)
dt, W = 0.1, 60.0
phi = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
    [[np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(len(df)), [np.log](https://numpy.org/doc/stable/reference/generated/numpy.log.html#numpy.log)(df["r_meas"].clip(0.01)), 1 / df["T_meas"]]
)
F = [mixing_filter](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.mixing_filter.html#datareconciliation.softsensors.mixing_filter)(
    phi, W / df["P"].to_numpy(), dt
)  # discharge rate as reconciled in chapter 16
lab = df["lnMI_lab"].to_numpy()
t = df.index.to_numpy()
labelled = [np.flatnonzero](https://numpy.org/doc/stable/reference/generated/numpy.flatnonzero.html#numpy.flatnonzero)(~[np.isnan](https://numpy.org/doc/stable/reference/generated/numpy.isnan.html#numpy.isnan)(lab))
first = labelled[t[labelled] < 15 * 24]  # training laboratory samples
later = labelled[t[labelled] >= 15 * 24]
def run(model):
    """Predict every 6 min; a laboratory value is used 1 h after its sample was taken."""
    model.fit(F[first], lab[first])
    p, j = [np.empty](https://numpy.org/doc/stable/reference/generated/numpy.empty.html#numpy.empty)(len(df)), 0
    for i in range(len(df)):
        p[i] = [np.ravel](https://numpy.org/doc/stable/reference/generated/numpy.ravel.html#numpy.ravel)(model.predict(F[i : i + 1]))[0]
        if j < len(later) and i == later[j] + 10:
            model.update(
                F[later[j] : later[j] + 1], lab[later[j] : later[j] + 1]
            )
            j += 1
    return p

static = (
    [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)(fit_intercept=False)
    .fit(F[first], lab[first])
    .predict(F)
)
pred = {
    "static": static,
    "recursive LS (memory 10)": run([RecursivePLS](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.RecursivePLS.html#datareconciliation.softsensors.RecursivePLS)(3, forgetting=0.9)),
    "moving window (30)": run(
        [MovingWindowRegressor](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.MovingWindowRegressor.html#datareconciliation.softsensors.MovingWindowRegressor)(
            [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)(fit_intercept=False), window=30
        )
    ),
    "just-in-time (30)": run([JustInTimeRegressor](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.JustInTimeRegressor.html#datareconciliation.softsensors.JustInTimeRegressor)([Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)(1e-6), k=30)),
}
bias, b, j = [np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)(len(df)), 0.0, 0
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
        f"{[regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(df['lnMI'][after], p[after])['RMSE']:.3f}"
    )

```

```
static                   : RMSE of ln MI 0.272
recursive LS (memory 10) : RMSE of ln MI 0.023
moving window (30)       : RMSE of ln MI 0.025
just-in-time (30)        : RMSE of ln MI 0.172
bias update              : RMSE of ln MI 0.021

```

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.2, 3.0))
d = t / 24
cols = {
    "static": [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    "bias update": [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"],
    "recursive LS (memory 10)": [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    "moving window (30)": [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["green"],
    "just-in-time (30)": [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["purple"],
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
ax.axvline(40, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], ls=":", lw=1.0)
ax.text(
    40.4, -0.1, "new catalyst batch", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], fontsize=7.5
)
ax.set_ylim(-0.12, 0.42)
ax.set_xlabel("day")
ax.set_ylabel("error of ln MI")
ax.legend(
    ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7.5
)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 02 drift](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_02_drift_001.png)

**Total running time of the script:** (0 minutes 12.346 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
