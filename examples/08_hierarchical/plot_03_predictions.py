"""
Reconciling the predictions of models on several levels
=======================================================

When a quantity is predicted on several levels of a hierarchy by independent
models (soft sensors on units, a model of the plant, a forecast of the site),
the predictions do not add up. The aggregation rules are constraints, and the
predictions can be reconciled exactly like measurements: their errors, estimated
on validation data, give the weights (Hanzelik et al.). In the forecasting
literature the same estimator is the WLS or MinT reconciliation of Hyndman et
al. (2011) and Wickramasuriya et al. (2019).

The example builds base predictions for the site hierarchy of the first example
with level-dependent errors (the plant- and site-level models are more precise
in relative terms), estimates the error variances on a validation period and
compares four strategies on a test period: the base predictions, bottom-up
(sum the unit predictions), OLS reconciliation (equal weights) and WLS
reconciliation (weights from the validation errors).
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation import (
    Hierarchy,
    error_weights,
    reconcile_hierarchy,
)
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(23)

# [snippet:predict]
h = Hierarchy(
    {"Site": ["P1", "P2"], "P1": ["U1", "U2", "U3"], "P2": ["U4", "U5"]}
)
S = h.summing_matrix()
T = 600
level = np.array([42.0, 18.0, 25.0, 61.0, 14.0])
bottom = level * (
    1
    + 0.15 * np.sin(np.arange(T)[:, None] / 24 * 2 * np.pi + np.arange(5))
)
truth = bottom @ S.T  # all series, shape (T, 8)
rel_err = pd.Series(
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
    "OLS": reconcile_hierarchy(h, base[test], np.eye(len(h.series))),
    "WLS": reconcile_hierarchy(h, base[test], W),
}
rmse = pd.DataFrame(
    {
        k: np.sqrt(np.mean((v - truth[test]) ** 2, axis=0))
        for k, v in methods.items()
    },
    index=h.series,
)
print(rmse.round(2))
# [/snippet:predict]

fig, ax = plt.subplots(figsize=(6.2, 2.8))
pos = np.arange(len(h.series))
cols = [
    PALETTE["gray"],
    PALETTE["orange"],
    PALETTE["sky"],
    PALETTE["blue"],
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
