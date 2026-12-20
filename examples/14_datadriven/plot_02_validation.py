"""
Validation that respects time
=============================

Random K-fold cross-validation assumes exchangeable samples. Process data are
not exchangeable: the sample after a test sample is almost a copy of it. With
random folds every test sample has its neighbours in the training set, and a
flexible model that memorises the neighbourhood looks excellent.

The example estimates the error of two soft sensors for the debutanizer in
four ways on the training half: random 5-fold cross-validation, blocked
5-fold cross-validation with a gap, and forward chaining (train on the past,
test on the next block). It then measures the true error on the test half,
which lies in the future of all training data. The two models use the same
dynamic regressors: the inputs at lags 0 to 14 and the delayed analyser values
``y[t-8]`` to ``y[t-11]``.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression
from sklearn.base import clone
from sklearn.model_selection import KFold

from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.softsensors import (
    BlockedSplit,
    ForwardSplit,
    chronological_split,
    lagged,
    load_debutanizer,
    regression_metrics,
)

use_style()

# [snippet:regressors]
X, y = load_debutanizer()
D = X.assign(y=y)
lags = {
    **{c: range(15) for c in X},
    "y": [8, 9, 10, 11],
}  # analyser values older than its delay
Z = lagged(D, lags)
target = y.loc[Z.index].to_numpy()
Z = Z.to_numpy()
train, test = chronological_split(len(target), train=0.5, gap=12)
# [/snippet:regressors]

# [snippet:cv]
models = {
    "linear ARX": LinearRegression(),
    "boosted trees": HistGradientBoostingRegressor(
        max_iter=200, learning_rate=0.05, random_state=0
    ),
}
schemes = {
    "random 5-fold": KFold(5, shuffle=True, random_state=0),
    "blocked 5-fold": BlockedSplit(5, gap=20),
    "forward chaining": ForwardSplit(4, gap=20, min_train=0.4),
}
rmse = {}
for name, model in models.items():
    for s, cv in schemes.items():
        folds = list(cv.split(Z[train]))
        pred = np.concatenate(
            [
                clone(model)
                .fit(Z[train][a], target[train][a])
                .predict(Z[train][b])
                for a, b in folds
            ]
        )
        tested = np.concatenate([b for _, b in folds])
        rmse[(name, s)] = regression_metrics(target[train][tested], pred)[
            "RMSE"
        ]
    model.fit(Z[train], target[train])
    rmse[(name, "future (test half)")] = regression_metrics(
        target[test], model.predict(Z[test])
    )["RMSE"]
table = pd.Series(rmse).unstack(0)
print(table.round(3))
# [/snippet:cv]

# %%
# Random folds rank the models the wrong way round.
fig, ax = plt.subplots(figsize=(6.0, 2.7))
order = list(schemes) + ["future (test half)"]
w = 0.38
xpos = np.arange(len(order))
for i, (name, col) in enumerate(
    zip(models, [PALETTE["blue"], PALETTE["verm"]])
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
plt.show()
