> A data-driven soft sensor interpolates between its training samples. Outside the region they cover, its prediction is an extrapolation of unknown quality, even if the number looks plausible.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_03_domain.html

# When not to trust a prediction: the applicability domain

A data-driven soft sensor interpolates between its training samples. Outside the region they cover, its prediction is an extrapolation of unknown quality, even if the number looks plausible. A PCA model of the training inputs measures how far a new input lies from that region, along the directions of normal variation (T^2) and across them (Q).

The example trains two soft sensors of the H2S concentration of the sulphur recovery unit (Fortuna et al., 2007) on the first 4000 minutes, with the five inputs at lags 0, 2, 5 and 10 minutes, and runs them over the remaining six days. The applicability domain divides the test period into samples inside and outside the training region.

```Python
import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import [HistGradientBoostingRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html#sklearn.ensemble.HistGradientBoostingRegressor)
from sklearn.linear_model import [RidgeCV](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.RidgeCV.html#sklearn.linear_model.RidgeCV)
from sklearn.pipeline import [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)
from sklearn.preprocessing import [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html#sklearn.preprocessing.StandardScaler)

from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import (
    [ApplicabilityDomain](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ApplicabilityDomain.html#datareconciliation.softsensors.ApplicabilityDomain),
    [lagged](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.lagged.html#datareconciliation.softsensors.lagged),
    [load_sru](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_sru.html#datareconciliation.softsensors.load_sru),
)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
X, Y = [load_sru](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_sru.html#datareconciliation.softsensors.load_sru)()
L = [lagged](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.lagged.html#datareconciliation.softsensors.lagged)(X, [0, 2, 5, 10])
y = Y.loc[L.index, "H2S"].to_numpy()
Z = L.to_numpy()
train, test = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(0, 4000), [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(4100, len(y))
domain = [ApplicabilityDomain](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ApplicabilityDomain.html#datareconciliation.softsensors.ApplicabilityDomain)(n_components=3, alpha=0.01).fit(Z[train])
inside = domain.inside(Z[test])
models = {
    "ridge": [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(
        [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html#sklearn.preprocessing.StandardScaler)(), [RidgeCV](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.RidgeCV.html#sklearn.linear_model.RidgeCV)([np.logspace](https://numpy.org/doc/stable/reference/generated/numpy.logspace.html#numpy.logspace)(-3, 3, 13))
    ),
    "boosted trees": [HistGradientBoostingRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html#sklearn.ensemble.HistGradientBoostingRegressor)(random_state=0),
}
err = {}
for name, m in models.items():
    e = m.fit(Z[train], y[train]).predict(Z[test]) - y[test]
    err[name] = e
    print(
        f"{name:13s}: RMSE {[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(e**2)):.4f} overall, "
        f"{[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(e[inside] ** 2)):.4f} inside, "
        f"{[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(e[~inside] ** 2)):.4f} outside the domain"
    )
print(
    f"{[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(~inside):.0%} of the test samples lie outside the "
    f"applicability domain"
)

```

```
ridge        : RMSE 0.0345 overall, 0.0285 inside, 0.0437 outside the domain
boosted trees: RMSE 0.0896 overall, 0.0365 inside, 0.1443 outside the domain
34% of the test samples lie outside the applicability domain

```

```Python
phi = domain.statistics(Z[test])["phi"].to_numpy()
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(6.2, 3.8), sharex=True)
t = L.index[test] / 60
ax[0].plot(
    t,
    np.abs(err["boosted trees"]),
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"],
    lw=0.5,
    label="boosted trees",
)
ax[0].plot(
    t, np.abs(err["ridge"]), color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], lw=0.5, label="ridge"
)
ax[0].set_ylabel("|error| of H2S")
ax[0].legend(ncol=2, loc="upper left")
ax[1].semilogy(t, phi, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], lw=0.5)
ax[1].fill_between(
    t,
    1e-2,
    1e4,
    where=~inside,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"],
    alpha=0.15,
    lw=0,
    step="mid",
)
ax[1].set_ylim([np.percentile](https://numpy.org/doc/stable/reference/generated/numpy.percentile.html#numpy.percentile)(phi, 0.5) * 0.8, phi.max() * 1.5)
ax[1].set_ylabel(r"combined index $\varphi$")
ax[1].set_xlabel("hour")
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 domain](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_03_domain_001.png)

**Total running time of the script:** (0 minutes 0.561 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
