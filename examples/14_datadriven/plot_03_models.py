"""
From a static regression to a dynamic soft sensor
=================================================

Five predictors of the butane content of the debutanizer are compared on the
test half of the record, trained on the first half:

* *analyser hold*: the newest available analyser value ``y[t-8]`` -- the
  baseline every soft sensor has to beat;
* *static*: a linear regression on the current inputs;
* *FIR*: a linear regression on the inputs at lags 0 to 14;
* *ARX*: the FIR regressors plus the delayed analyser values ``y[t-8 ... t-11]``;
* *ARX, boosted trees*: the same regressors in a gradient-boosted tree model.

The inputs alone explain little of the target in the future, the analyser
hold explains much, and the linear ARX model, which combines the two, is the
best. The trees cannot extrapolate to the wider range of the test half.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.softsensors import (
    ApplicabilityDomain,
    chronological_split,
    lagged,
    load_debutanizer,
    regression_metrics,
)

use_style()

# [snippet:models]
X, y = load_debutanizer()
D = X.assign(y=y)
L = lagged(D, {**{c: range(15) for c in X}, "y": [8, 9, 10, 11]})
t = L.index
target = y.loc[t].to_numpy()
train, test = chronological_split(len(t), train=0.5, gap=12)
cols = {
    "static": [f"{c}[t]" for c in X],
    "FIR": [c for c in L if not c.startswith("y")],
    "ARX": list(L.columns),
}
models = {
    "static": ("static", LinearRegression()),
    "FIR": ("FIR", LinearRegression()),
    "ARX, linear": (
        "ARX",
        make_pipeline(StandardScaler(), RidgeCV(np.logspace(-3, 3, 13))),
    ),
    "ARX, boosted trees": (
        "ARX",
        HistGradientBoostingRegressor(
            max_iter=200, learning_rate=0.05, random_state=0
        ),
    ),
}
pred = {"analyser hold": L["y[t-8]"].to_numpy()[test]}
for name, (c, m) in models.items():
    m.fit(L[cols[c]].to_numpy()[train], target[train])
    pred[name] = m.predict(L[cols[c]].to_numpy()[test])
scores = pd.DataFrame(
    {k: regression_metrics(target[test], p) for k, p in pred.items()}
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
        f"  {k}: RMSE {np.sqrt(np.mean(e[inside] ** 2)):.3f} inside, "
        f"{np.sqrt(np.mean(e[~inside] ** 2)):.3f} outside; "
        f"predictions span {pred[k].min():.2f}-{pred[k].max():.2f} "
        f"(training targets {target[train].min():.2f}-{target[train].max():.2f})"
    )
U = X.loc[t].to_numpy()  # the seven current inputs
domain = ApplicabilityDomain(n_components=5, alpha=0.01).fit(U[train])
print(
    f"inputs outside the training domain: "
    f"{1 - domain.coverage(U[train]):.0%} of training, "
    f"{1 - domain.coverage(U[test]):.0%} of test samples"
)
# [/snippet:models]

# %%
# A week of the test period: the ARX model anticipates the analyser.
fig, ax = plt.subplots(figsize=(6.2, 2.8))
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
    color=PALETTE["gray"],
    lw=1.0,
    ls="--",
    label="analyser hold",
)
ax.plot(
    ts,
    pred["ARX, linear"][w],
    color=PALETTE["blue"],
    lw=1.1,
    label="ARX, linear",
)
ax.plot(
    ts,
    pred["ARX, boosted trees"][w],
    color=PALETTE["verm"],
    lw=1.0,
    label="ARX, boosted trees",
)
ax.set_xlabel("sample (15 min)")
ax.set_ylabel("C4 content")
ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))

# %%
# Where the information of the linear ARX model lies. The delayed analyser
# values carry most of the weight (printed); the map shows the standardised
# coefficients of the inputs by lag, which correct the analyser value for
# what happened since it was sampled.
ridge = models["ARX, linear"][1][-1]
coef = pd.Series(ridge.coef_, index=cols["ARX"])
print(coef.filter(like="y[").round(3))
grid = np.full((7, 15), np.nan)
names = list(X.columns)
for k, v in coef.drop(coef.filter(like="y[").index).items():
    var, lag = k.split("[")
    lag = int(lag.strip("t]").replace("-", "") or 0)
    grid[names.index(var), lag] = v
fig, ax = plt.subplots(figsize=(5.2, 2.6))
lim = np.nanmax(np.abs(grid))
im = ax.imshow(grid, cmap="RdBu_r", vmin=-lim, vmax=lim, aspect="auto")
ax.set_yticks(range(7), names)
ax.set_xticks(range(0, 15, 2))
ax.set_xlabel("lag (samples)")
ax.grid(False)
fig.colorbar(im, ax=ax, label="standardised coefficient", shrink=0.9)
plt.show()
