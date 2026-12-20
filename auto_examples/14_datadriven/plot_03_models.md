> Five predictors of the butane content of the debutanizer are compared on the test half of the record, trained on the first half: analyser hold: the newest available analyser value y[t-8] – the baseline every soft sensor has to…

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_03_models.html

# From a static regression to a dynamic soft sensor

Five predictors of the butane content of the debutanizer are compared on the test half of the record, trained on the first half:

- *analyser hold*: the newest available analyser value `y[t-8]` – the baseline every soft sensor has to beat;

- *static*: a linear regression on the current inputs;

- *FIR*: a linear regression on the inputs at lags 0 to 14;

- *ARX*: the FIR regressors plus the delayed analyser values `y[t-8...t-11]`;

- *ARX, boosted trees*: the same regressors in a gradient-boosted tree model.

The inputs alone explain little of the target in the future, the analyser hold explains much, and the linear ARX model, which combines the two, is the best. The trees cannot extrapolate to the wider range of the test half.

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import [HistGradientBoostingRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html#sklearn.ensemble.HistGradientBoostingRegressor)
from sklearn.linear_model import [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression), [RidgeCV](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.RidgeCV.html#sklearn.linear_model.RidgeCV)
from sklearn.pipeline import [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)
from sklearn.preprocessing import [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html#sklearn.preprocessing.StandardScaler)

from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import (
    [ApplicabilityDomain](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ApplicabilityDomain.html#datareconciliation.softsensors.ApplicabilityDomain),
    [chronological_split](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.chronological_split.html#datareconciliation.softsensors.chronological_split),
    [lagged](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.lagged.html#datareconciliation.softsensors.lagged),
    [load_debutanizer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_debutanizer.html#datareconciliation.softsensors.load_debutanizer),
    [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics),
)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
X, y = [load_debutanizer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_debutanizer.html#datareconciliation.softsensors.load_debutanizer)()
D = X.assign(y=y)
L = [lagged](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.lagged.html#datareconciliation.softsensors.lagged)(D, {**{c: range(15) for c in X}, "y": [8, 9, 10, 11]})
t = L.index
target = y.loc[t].to_numpy()
train, test = [chronological_split](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.chronological_split.html#datareconciliation.softsensors.chronological_split)(len(t), train=0.5, gap=12)
cols = {
    "static": [f"{c}[t]" for c in X],
    "FIR": [c for c in L if not c.startswith("y")],
    "ARX": list(L.columns),
}
models = {
    "static": ("static", [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)()),
    "FIR": ("FIR", [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)()),
    "ARX, linear": (
        "ARX",
        [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)([StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html#sklearn.preprocessing.StandardScaler)(), [RidgeCV](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.RidgeCV.html#sklearn.linear_model.RidgeCV)([np.logspace](https://numpy.org/doc/stable/reference/generated/numpy.logspace.html#numpy.logspace)(-3, 3, 13))),
    ),
    "ARX, boosted trees": (
        "ARX",
        [HistGradientBoostingRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html#sklearn.ensemble.HistGradientBoostingRegressor)(
            max_iter=200, learning_rate=0.05, random_state=0
        ),
    ),
}
pred = {"analyser hold": L["y[t-8]"].to_numpy()[test]}
for name, (c, m) in models.items():
    m.fit(L[cols[c]].to_numpy()[train], target[train])
    pred[name] = m.predict(L[cols[c]].to_numpy()[test])
scores = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
    {k: [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(target[test], p) for k, p in pred.items()}
).T
print(scores.round(3))
inside = (target[test] >= target[train].min()) & (
    target[test] <= target[train].max()
)
print(
    f"{inside.mean():.0%} of the test targets lie inside the training range;"
)
for k in ("ARX, linear", "ARX, boosted trees"):
    e = pred[k] - target[test]
    print(
        f"  {k}: RMSE {[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(e[inside] ** 2)):.3f} inside, "
        f"{[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(e[~inside] ** 2)):.3f} outside; "
        f"predictions span {pred[k].min():.2f}-{pred[k].max():.2f} "
        f"(training targets {target[train].min():.2f}-{target[train].max():.2f})"
    )
U = X.loc[t].to_numpy()  # the seven current inputs
domain = [ApplicabilityDomain](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ApplicabilityDomain.html#datareconciliation.softsensors.ApplicabilityDomain)(n_components=5, alpha=0.01).fit(U[train])
print(
    f"inputs outside the training domain: "
    f"{1 - domain.coverage(U[train]):.0%} of training, "
    f"{1 - domain.coverage(U[test]):.0%} of test samples"
)

```

```
                     RMSE    MAE     R2    max
analyser hold       0.110  0.080  0.600  0.470
static              0.181  0.136 -0.087  0.778
FIR                 0.142  0.102  0.330  0.461
ARX, linear         0.043  0.032  0.938  0.202
ARX, boosted trees  0.176  0.116 -0.035  0.678
96% of the test targets lie inside the training range;
  ARX, linear: RMSE 0.043 inside, 0.056 outside; predictions span -0.02-1.02 (training targets 0.05-1.00)
  ARX, boosted trees: RMSE 0.180 inside, 0.072 outside; predictions span 0.06-1.00 (training targets 0.05-1.00)
inputs outside the training domain: 5% of training, 53% of test samples

```

A week of the test period: the ARX model anticipates the analyser.

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.2, 2.8))
w = slice(300, 300 + 4 * 24 * 7 // 2)  # 3.5 days of 15-min samples
ts = t[test][w]
ax.plot(
    ts,
    target[test][w],
    color="#111827",
    lw=1.6,
    label="analyser (shifted to process time)",
)
ax.plot(
    ts,
    pred["analyser hold"][w],
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    lw=1.0,
    ls="--",
    label="analyser hold",
)
ax.plot(
    ts,
    pred["ARX, linear"][w],
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    lw=1.1,
    label="ARX, linear",
)
ax.plot(
    ts,
    pred["ARX, boosted trees"][w],
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"],
    lw=1.0,
    label="ARX, boosted trees",
)
ax.set_xlabel("sample (15 min)")
ax.set_ylabel("C4 content")
ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))

```

![plot 03 models](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_03_models_001.png)

```
<matplotlib.legend.Legend object at 0x7f9334fb8980>

```

Where the information of the linear ARX model lies. The delayed analyser values carry most of the weight (printed); the map shows the standardised coefficients of the inputs by lag, which correct the analyser value for what happened since it was sampled.

```Python
ridge = models["ARX, linear"][1][-1]
coef = [pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)(ridge.coef_, index=cols["ARX"])
print(coef.filter(like="y[").round(3))
grid = [np.full](https://numpy.org/doc/stable/reference/generated/numpy.full.html#numpy.full)((7, 15), [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan))
names = list(X.columns)
for k, v in coef.drop(coef.filter(like="y[").index).items():
    var, lag = k.split("[")
    lag = int(lag.strip("t]").replace("-", "") or 0)
    grid[names.index(var), lag] = v
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(5.2, 2.6))
lim = [np.nanmax](https://numpy.org/doc/stable/reference/generated/numpy.nanmax.html#numpy.nanmax)(np.abs(grid))
im = ax.imshow(grid, cmap="RdBu_r", vmin=-lim, vmax=lim, aspect="auto")
ax.set_yticks(range(7), names)
ax.set_xticks(range(0, 15, 2))
ax.set_xlabel("lag (samples)")
ax.grid(False)
fig.colorbar(im, ax=ax, label="standardised coefficient", shrink=0.9)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 models](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_03_models_002.png)

```
y[t-8]     0.463
y[t-9]    -0.227
y[t-10]   -0.156
y[t-11]    0.030
dtype: float64

```

**Total running time of the script:** (0 minutes 1.045 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
