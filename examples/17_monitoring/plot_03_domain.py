"""
When not to trust a prediction: the applicability domain
========================================================

A data-driven soft sensor interpolates between its training samples. Outside
the region they cover, its prediction is an extrapolation of unknown quality,
even if the number looks plausible. A PCA model of the training inputs
measures how far a new input lies from that region, along the directions of
normal variation (T^2) and across them (Q).

The example trains two soft sensors of the H2S concentration of the sulphur
recovery unit (Fortuna et al., 2007) on the first 4000 minutes, with the five
inputs at lags 0, 2, 5 and 10 minutes, and runs them over the remaining six
days. The applicability domain divides the test period into samples inside
and outside the training region.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import RidgeCV
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.softsensors import (
    ApplicabilityDomain,
    lagged,
    load_sru,
)

use_style()

# [snippet:domain]
X, Y = load_sru()
L = lagged(X, [0, 2, 5, 10])
y = Y.loc[L.index, "H2S"].to_numpy()
Z = L.to_numpy()
train, test = np.arange(0, 4000), np.arange(4100, len(y))
domain = ApplicabilityDomain(n_components=3, alpha=0.01).fit(Z[train])
inside = domain.inside(Z[test])
models = {
    "ridge": make_pipeline(
        StandardScaler(), RidgeCV(np.logspace(-3, 3, 13))
    ),
    "boosted trees": HistGradientBoostingRegressor(random_state=0),
}
err = {}
for name, m in models.items():
    e = m.fit(Z[train], y[train]).predict(Z[test]) - y[test]
    err[name] = e
    print(
        f"{name:13s}: RMSE {np.sqrt(np.mean(e**2)):.4f} overall, "
        f"{np.sqrt(np.mean(e[inside] ** 2)):.4f} inside, "
        f"{np.sqrt(np.mean(e[~inside] ** 2)):.4f} outside the domain"
    )
print(
    f"{np.mean(~inside):.0%} of the test samples lie outside the "
    f"applicability domain"
)
# [/snippet:domain]

# %%
phi = domain.statistics(Z[test])["phi"].to_numpy()
fig, ax = plt.subplots(2, 1, figsize=(6.2, 3.8), sharex=True)
t = L.index[test] / 60
ax[0].plot(
    t,
    np.abs(err["boosted trees"]),
    color=PALETTE["verm"],
    lw=0.5,
    label="boosted trees",
)
ax[0].plot(
    t, np.abs(err["ridge"]), color=PALETTE["blue"], lw=0.5, label="ridge"
)
ax[0].set_ylabel("|error| of H2S")
ax[0].legend(ncol=2, loc="upper left")
ax[1].semilogy(t, phi, color=PALETTE["gray"], lw=0.5)
ax[1].fill_between(
    t,
    1e-2,
    1e4,
    where=~inside,
    color=PALETTE["orange"],
    alpha=0.15,
    lw=0,
    step="mid",
)
ax[1].set_ylim(np.percentile(phi, 0.5) * 0.8, phi.max() * 1.5)
ax[1].set_ylabel(r"combined index $\varphi$")
ax[1].set_xlabel("hour")
plt.show()
