> An adaptive model trades stability for plasticity: a short memory follows changes quickly but learns the noise, the outliers and the collinearities of the latest few samples; a long memory is stable but slow.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_01_memory.html

# How long should an adaptive soft sensor remember?

An adaptive model trades stability for plasticity: a short memory follows changes quickly but learns the noise, the outliers and the collinearities of the latest few samples; a long memory is stable but slow. The right memory depends on what changes in the process.

The H2S soft sensor of the sulphur recovery unit (inputs at lags 0, 2, 5 and 10 min) is trained on the first 4000 minutes and run over the remaining six days. Analyser values arrive with a 10-min delay and are used for updating as soon as they arrive. Recursive PLS with forgetting factors from 0.995 to 0.9999 (memories of 200 to 10000 samples) and moving-window ridge regressions of 1000 to 4000 samples are compared with the static model and with a bias update of the static model.

```Python
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge), [RidgeCV](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.RidgeCV.html#sklearn.linear_model.RidgeCV)
from sklearn.pipeline import [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)
from sklearn.preprocessing import [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html#sklearn.preprocessing.StandardScaler)

from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import (
    [MovingWindowRegressor](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.MovingWindowRegressor.html#datareconciliation.softsensors.MovingWindowRegressor),
    [RecursivePLS](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.RecursivePLS.html#datareconciliation.softsensors.RecursivePLS),
    [lagged](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.lagged.html#datareconciliation.softsensors.lagged),
    [load_sru](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_sru.html#datareconciliation.softsensors.load_sru),
    [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics),
)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()

X, Y = [load_sru](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_sru.html#datareconciliation.softsensors.load_sru)()
L = [lagged](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.lagged.html#datareconciliation.softsensors.lagged)(X, [0, 2, 5, 10])
y = Y.loc[L.index, "H2S"].to_numpy()
Z = L.to_numpy()
start, delay = 4000, 10
test = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(start, len(y))
def run_online(model, every=1):
    """Predict every minute; update with the analyser values as they arrive."""
    p = [np.empty](https://numpy.org/doc/stable/reference/generated/numpy.empty.html#numpy.empty)(len(test))
    for j, i in enumerate(test):
        p[j] = [np.ravel](https://numpy.org/doc/stable/reference/generated/numpy.ravel.html#numpy.ravel)(model.predict(Z[i : i + 1]))[0]
        k = i - delay  # the newest available analyser value
        if k >= start and k % every == 0:
            model.update(
                Z[k - every + 1 : k + 1], y[k - every + 1 : k + 1]
            )
    return p

rmse = lambda p: [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(y[test], p)["RMSE"]
static = [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(
    [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html#sklearn.preprocessing.StandardScaler)(), [RidgeCV](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.RidgeCV.html#sklearn.linear_model.RidgeCV)([np.logspace](https://numpy.org/doc/stable/reference/generated/numpy.logspace.html#numpy.logspace)(-3, 3, 13))
).fit(Z[:start], y[:start])
p_static = static.predict(Z[test])
rpls = {
    lam: rmse(run_online([RecursivePLS](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.RecursivePLS.html#datareconciliation.softsensors.RecursivePLS)(5, lam).fit(Z[:start], y[:start])))
    for lam in (0.995, 0.998, 0.999, 0.9995, 0.9999)
}
mw = {
    w: rmse(
        run_online(
            [MovingWindowRegressor](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.MovingWindowRegressor.html#datareconciliation.softsensors.MovingWindowRegressor)(
                [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)([StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html#sklearn.preprocessing.StandardScaler)(), [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)(1.0)),
                window=w,
                refit_every=60,
            ).fit(Z[:start], y[:start]),
            every=60,
        )
    )
    for w in (1000, 2000, 4000)
}
# bias update: exponentially weighted mean of the delayed analyser residuals
e = y - static.predict(Z)
bias, b = [np.zeros](https://numpy.org/doc/stable/reference/generated/numpy.zeros.html#numpy.zeros)(len(y)), 0.0
for i in range(start, len(y)):
    bias[i] = b
    b = 0.98 * b + 0.02 * e[i - delay]
print(
    f"static {rmse(p_static):.4f}, bias update "
    f"{rmse(p_static + bias[test]):.4f}"
)
print(
    "recursive PLS:",
    {f"{1 / (1 - k):.0f}": round(v, 4) for k, v in rpls.items()},
)
print("moving window:", {k: round(v, 4) for k, v in mw.items()})

```

```
static 0.0343, bias update 0.0332
recursive PLS: {'200': 0.059, '500': 0.0747, '1000': 0.0355, '2000': 0.035, '10000': 0.0378}
moving window: {1000: 0.112, 2000: 0.0541, 4000: 0.0343}

```

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(5.6, 2.8))
ax.semilogx(
    [1 / (1 - k) for k in rpls],
    list(rpls.values()),
    "o-",
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="recursive PLS",
)
ax.semilogx(
    list(mw),
    list(mw.values()),
    "s-",
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["green"],
    label="moving window",
)
ax.axhline(
    rmse(p_static), color="#111827", ls="--", lw=1.0, label="static model"
)
ax.axhline(
    rmse(p_static + bias[test]),
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"],
    ls=":",
    lw=1.2,
    label="static + bias update",
)
ax.set_xlabel("memory (samples)")
ax.set_ylabel("RMSE of H2S (test)")
ax.set_ylim(0, None)
ax.legend()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 01 memory](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_memory_001.png)

**Total running time of the script:** (0 minutes 6.043 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
