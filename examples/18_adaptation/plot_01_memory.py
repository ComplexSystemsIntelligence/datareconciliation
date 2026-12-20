"""
How long should an adaptive soft sensor remember?
=================================================

An adaptive model trades stability for plasticity: a short memory follows
changes quickly but learns the noise, the outliers and the collinearities of
the latest few samples; a long memory is stable but slow. The right memory
depends on what changes in the process.

The H2S soft sensor of the sulphur recovery unit (inputs at lags 0, 2, 5 and
10 min) is trained on the first 4000 minutes and run over the remaining
six days. Analyser values arrive with a 10-min delay and are used for
updating as soon as they arrive. Recursive PLS with forgetting factors from
0.995 to 0.9999 (memories of 200 to 10000 samples) and moving-window ridge
regressions of 1000 to 4000 samples are compared with the static model and
with a bias update of the static model.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import Ridge, RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.softsensors import (
    MovingWindowRegressor,
    RecursivePLS,
    lagged,
    load_sru,
    regression_metrics,
)

use_style()

X, Y = load_sru()
L = lagged(X, [0, 2, 5, 10])
y = Y.loc[L.index, "H2S"].to_numpy()
Z = L.to_numpy()
start, delay = 4000, 10
test = np.arange(start, len(y))


# [snippet:online]
def run_online(model, every=1):
    """Predict every minute; update with the analyser values as they arrive."""
    p = np.empty(len(test))
    for j, i in enumerate(test):
        p[j] = np.ravel(model.predict(Z[i : i + 1]))[0]
        k = i - delay  # the newest available analyser value
        if k >= start and k % every == 0:
            model.update(
                Z[k - every + 1 : k + 1], y[k - every + 1 : k + 1]
            )
    return p


rmse = lambda p: regression_metrics(y[test], p)["RMSE"]
static = make_pipeline(
    StandardScaler(), RidgeCV(np.logspace(-3, 3, 13))
).fit(Z[:start], y[:start])
p_static = static.predict(Z[test])
rpls = {
    lam: rmse(run_online(RecursivePLS(5, lam).fit(Z[:start], y[:start])))
    for lam in (0.995, 0.998, 0.999, 0.9995, 0.9999)
}
mw = {
    w: rmse(
        run_online(
            MovingWindowRegressor(
                make_pipeline(StandardScaler(), Ridge(1.0)),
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
bias, b = np.zeros(len(y)), 0.0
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
# [/snippet:online]

# %%
fig, ax = plt.subplots(figsize=(5.6, 2.8))
ax.semilogx(
    [1 / (1 - k) for k in rpls],
    list(rpls.values()),
    "o-",
    color=PALETTE["blue"],
    label="recursive PLS",
)
ax.semilogx(
    list(mw),
    list(mw.values()),
    "s-",
    color=PALETTE["green"],
    label="moving window",
)
ax.axhline(
    rmse(p_static), color="#111827", ls="--", lw=1.0, label="static model"
)
ax.axhline(
    rmse(p_static + bias[test]),
    color=PALETTE["orange"],
    ls=":",
    lw=1.2,
    label="static + bias update",
)
ax.set_xlabel("memory (samples)")
ax.set_ylabel("RMSE of H2S (test)")
ax.set_ylim(0, None)
ax.legend()
plt.show()
