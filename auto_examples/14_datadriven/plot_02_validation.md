> Random K-fold cross-validation assumes exchangeable samples. Process data are not exchangeable: the sample after a test sample is almost a copy of it.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_02_validation.html

# Validation that respects time

Random K-fold cross-validation assumes exchangeable samples. Process data are not exchangeable: the sample after a test sample is almost a copy of it. With random folds every test sample has its neighbours in the training set, and a flexible model that memorises the neighbourhood looks excellent.

The example estimates the error of two soft sensors for the debutanizer in four ways on the training half: random 5-fold cross-validation, blocked 5-fold cross-validation with a gap, and forward chaining (train on the past, test on the next block). It then measures the true error on the test half, which lies in the future of all training data. The two models use the same dynamic regressors: the inputs at lags 0 to 14 and the delayed analyser values `y[t-8]` to `y[t-11]`.

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import [HistGradientBoostingRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html#sklearn.ensemble.HistGradientBoostingRegressor)
from sklearn.linear_model import [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)
from sklearn.base import [clone](https://scikit-learn.org/stable/modules/generated/sklearn.base.clone.html#sklearn.base.clone)
from sklearn.model_selection import [KFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.KFold.html#sklearn.model_selection.KFold)

from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import (
    [BlockedSplit](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.BlockedSplit.html#datareconciliation.softsensors.BlockedSplit),
    [ForwardSplit](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ForwardSplit.html#datareconciliation.softsensors.ForwardSplit),
    [chronological_split](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.chronological_split.html#datareconciliation.softsensors.chronological_split),
    [lagged](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.lagged.html#datareconciliation.softsensors.lagged),
    [load_debutanizer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_debutanizer.html#datareconciliation.softsensors.load_debutanizer),
    [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics),
)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
X, y = [load_debutanizer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_debutanizer.html#datareconciliation.softsensors.load_debutanizer)()
D = X.assign(y=y)
lags = {
    **{c: range(15) for c in X},
    "y": [8, 9, 10, 11],
}  # analyser values older than its delay
Z = [lagged](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.lagged.html#datareconciliation.softsensors.lagged)(D, lags)
target = y.loc[Z.index].to_numpy()
Z = Z.to_numpy()
train, test = [chronological_split](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.chronological_split.html#datareconciliation.softsensors.chronological_split)(len(target), train=0.5, gap=12)
models = {
    "linear ARX": [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)(),
    "boosted trees": [HistGradientBoostingRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html#sklearn.ensemble.HistGradientBoostingRegressor)(
        max_iter=200, learning_rate=0.05, random_state=0
    ),
}
schemes = {
    "random 5-fold": [KFold](https://scikit-learn.org/stable/modules/generated/sklearn.model_selection.KFold.html#sklearn.model_selection.KFold)(5, shuffle=True, random_state=0),
    "blocked 5-fold": [BlockedSplit](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.BlockedSplit.html#datareconciliation.softsensors.BlockedSplit)(5, gap=20),
    "forward chaining": [ForwardSplit](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ForwardSplit.html#datareconciliation.softsensors.ForwardSplit)(4, gap=20, min_train=0.4),
}
rmse = {}
for name, model in models.items():
    for s, cv in schemes.items():
        folds = list(cv.split(Z[train]))
        pred = [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)(
            [
                [clone](https://scikit-learn.org/stable/modules/generated/sklearn.base.clone.html#sklearn.base.clone)(model)
                .fit(Z[train][a], target[train][a])
                .predict(Z[train][b])
                for a, b in folds
            ]
        )
        tested = [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([b for _, b in folds])
        rmse[(name, s)] = [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(target[train][tested], pred)[
            "RMSE"
        ]
    model.fit(Z[train], target[train])
    rmse[(name, "future (test half)")] = [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(
        target[test], model.predict(Z[test])
    )["RMSE"]
table = [pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)(rmse).unstack(0)
print(table.round(3))

```

```
                    boosted trees  linear ARX
blocked 5-fold              0.076       0.041
forward chaining            0.089       0.049
future (test half)          0.176       0.043
random 5-fold               0.024       0.036

```

Random folds rank the models the wrong way round.

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.7))
order = list(schemes) + ["future (test half)"]
w = 0.38
xpos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(order))
for i, (name, col) in enumerate(
    zip(models, [[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"]])
):
    ax.bar(
        xpos + (i - 0.5) * w,
        table.loc[order, name],
        w,
        color=col,
        label=name,
    )
ax.set_xticks(xpos, order)
ax.set_ylabel("RMSE (normalised C4)")
ax.legend(loc="upper left")
ax.axvline(2.5, color="#9CA3AF", lw=0.8, ls=":")
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 02 validation](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_02_validation_001.png)

**Total running time of the script:** (0 minutes 10.025 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
