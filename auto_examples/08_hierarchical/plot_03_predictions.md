> When a quantity is predicted on several levels of a hierarchy by independent models (soft sensors on units, a model of the plant, a forecast of the site), the predictions do not add up.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/08_hierarchical/plot_03_predictions.html

# Reconciling the predictions of models on several levels

When a quantity is predicted on several levels of a hierarchy by independent models (soft sensors on units, a model of the plant, a forecast of the site), the predictions do not add up. The aggregation rules are constraints, and the predictions can be reconciled exactly like measurements: their errors, estimated on validation data, give the weights (Hanzelik et al.). In the forecasting literature the same estimator is the WLS or MinT reconciliation of Hyndman et al. (2011) and Wickramasuriya et al. (2019).

The example builds base predictions for the site hierarchy of the first example with level-dependent errors (the plant- and site-level models are more precise in relative terms), estimates the error variances on a validation period and compares four strategies on a test period: the base predictions, bottom-up (sum the unit predictions), OLS reconciliation (equal weights) and WLS reconciliation (weights from the validation errors).

![plot 03 predictions](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_03_predictions_001.png)

```
      base  bottom-up   OLS   WLS
Site  3.38       6.19  2.39  2.35
P1    2.51       4.45  1.86  1.83
P2    2.38       4.21  1.89  1.85
U1    3.45       3.45  2.61  2.39
U2    1.72       1.72  1.78  1.60
U3    2.04       2.04  1.90  1.83
U4    3.86       3.86  2.55  2.05
U5    1.63       1.63  2.00  1.55

(0.0, 1.6)

```

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation import (
    Hierarchy,
    error_weights,
    reconcile_hierarchy,
)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(23)
h = Hierarchy(
    {"Site": ["P1", "P2"], "P1": ["U1", "U2", "U3"], "P2": ["U4", "U5"]}
)
S = h.summing_matrix()
T = 600
level = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([42.0, 18.0, 25.0, 61.0, 14.0])
bottom = level * (
    1
    + 0.15 * [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(T)[:, None] / 24 * 2 * [np.pi](https://numpy.org/doc/stable/reference/constants.html#numpy.pi) + [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(5))
)
truth = bottom @ S.T  # all series, shape (T, 8)
rel_err = [pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)(
    {
        "Site": 0.02,
        "P1": 0.03,
        "P2": 0.03,
        "U1": 0.08,
        "U2": 0.10,
        "U3": 0.08,
        "U4": 0.06,
        "U5": 0.12,
    }
)[h.series].to_numpy()
base = truth * (1 + rel_err * rng.standard_normal(truth.shape))
val, test = slice(0, 300), slice(300, T)
W = error_weights(base[val] - truth[val], kind="variance")
methods = {
    "base": base[test],
    "bottom-up": base[test][:, [h.series.index(b) for b in h.bottom]]
    @ S.T,
    "OLS": reconcile_hierarchy(h, base[test], [np.eye](https://numpy.org/doc/stable/reference/generated/numpy.eye.html#numpy.eye)(len(h.series))),
    "WLS": reconcile_hierarchy(h, base[test], W),
}
rmse = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
    {
        k: [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((v - truth[test]) ** 2, axis=0))
        for k, v in methods.items()
    },
    index=h.series,
)
print(rmse.round(2))
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.2, 2.8))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(h.series))
cols = [
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"],
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["sky"],
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
]
for i, (k, c) in enumerate(zip(rmse.columns, cols)):
    ax.bar(
        pos + (i - 1.5) * 0.2,
        rmse[k] / rmse["base"],
        0.2,
        color=c,
        label=k,
    )
ax.set_xticks(pos, h.series)
ax.set_ylabel("RMSE / RMSE of base")
ax.legend(ncols=4, fontsize=7, loc="upper left")
ax.set_ylim(0, 1.6)

```

**Total running time of the script:** (0 minutes 0.156 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
