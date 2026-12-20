> A soft sensor computes its prediction from measured inputs, and the errors of those inputs pass through the model into the prediction.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/15_beside/plot_01_uncertainty.html

# How input uncertainty reaches the prediction

A soft sensor computes its prediction from measured inputs, and the errors of those inputs pass through the model into the prediction. For a smooth model `y=f(x)` the law of propagation of uncertainty gives, to first order, `u(y)^2=JSigmaJ^T` with the gradient `J` of the model and the covariance `Sigma` of the input errors. Reconciliation replaces the raw covariance by the much smaller posterior covariance of the reconciled values.

The purity model of the teaching plant (chapter 11) predicts the product purity from the recycle ratio `R=F6/F1`. The example evaluates the uncertainty of its prediction with raw and with reconciled flows over the operating range, checks the linearisation by Monte Carlo, and compares the widths of split-conformal prediction intervals of the two models.

```Python
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)
from sklearn.pipeline import [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)
from sklearn.preprocessing import [FunctionTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.FunctionTransformer.html#sklearn.preprocessing.FunctionTransformer), [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)

from datareconciliation import (
    ConformalRegressor,
    ReconcilingTransformer,
    reconcile_linear,
)
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import [propagate](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.propagate.html#datareconciliation.softsensors.propagate)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(15)
net, _ = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
A = net.incidence()
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4]
)  # kg/h, the seven flow meters

def flows(feed, ratio):
    """True flows of the teaching plant at a feed rate and a recycle ratio R = F6/F1."""
    rec, purge = ratio * feed, 0.08 * feed
    return [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
        [
            feed,
            feed + rec,
            feed + rec,
            feed - purge,
            rec + purge,
            rec,
            purge,
        ]
    )

def purity(ratio):  # % B in the product (illustrative)
    return 99.5 - 6.0 * [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(-3.0 * (ratio - 0.5))

n = 1200
feed, ratio = 100 + 6 * rng.standard_normal(n), rng.uniform(0.5, 1.1, n)
Y = flows(feed, ratio) + rng.normal(0, sigma, (n, 7))
lab = purity(ratio) + rng.normal(0, 0.1, n)
R = [FunctionTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.FunctionTransformer.html#sklearn.preprocessing.FunctionTransformer)(lambda Y: (Y[:, 5] / Y[:, 0])[:, None])
raw = [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(R, [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)(3), [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)(1e-6)).fit(
    Y[:600], lab[:600]
)
rec = [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(
    ReconcilingTransformer(A, sigma), R, [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)(3), [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)(1e-6)
).fit(Y[:600], lab[:600])
S_raw = [np.diag](https://numpy.org/doc/stable/reference/generated/numpy.diag.html#numpy.diag)(sigma**2)
grid = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(0.5, 1.1, 13)
u = {"raw": , "reconciled": , "raw MC": , "reconciled MC": }
for r0 in grid:
    x0 = flows([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([100.0]), [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([r0]))[0]
    post = reconcile_linear(A, x0, sigma)  # posterior covariance at x0
    S_rec = post.cov_hat
    a = [propagate](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.propagate.html#datareconciliation.softsensors.propagate)(
        raw.predict, x0, S_raw, n_mc=4000
    )  # f(y) with raw inputs
    b = [propagate](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.propagate.html#datareconciliation.softsensors.propagate)(
        raw.predict, x0, S_rec, n_mc=4000
    )  # f(x_hat): same model, reconciled inputs
    u["raw"].append(a["u_lin"])
    u["raw MC"].append(a["u_mc"])
    u["reconciled"].append(b["u_lin"])
    u["reconciled MC"].append(b["u_mc"])
x_mid = flows([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([100.0]), [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([0.8]))[0]
share = [propagate](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.propagate.html#datareconciliation.softsensors.propagate)(raw.predict, x_mid, S_raw)
print(
    f"at R = 0.8: u_raw = {share['u_lin']:.3f} %, shares F1 "
    f"{share['share_0']:.0%}, F6 {share['share_5']:.0%}"
)
print(
    f"           u_reconciled = {u['reconciled'][6]:.3f} %  (ratio "
    f"{u['raw'][6] / u['reconciled'][6]:.1f})"
)
for name, model in [("raw", raw), ("reconciled", rec)]:
    cp = ConformalRegressor(model, alpha=0.1, calibration_size=0.3).fit(
        Y[:600], lab[:600]
    )
    p, lo, hi = cp.predict_interval(Y[600:])
    cover = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((lab[600:] >= lo) & (lab[600:] <= hi))
    print(
        f"{name:10s}: 90 % interval half-width {cp.q_:.3f} %, coverage on "
        f"new data {cover:.0%}"
    )

```

```
at R = 0.8: u_raw = 0.153 %, shares F1 36%, F6 64%
           u_reconciled = 0.109 %  (ratio 1.4)
raw       : 90 % interval half-width 0.354 %, coverage on new data 93%
reconciled: 90 % interval half-width 0.305 %, coverage on new data 94%

```

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(5.6, 2.8))
ax.plot(
    grid, u["raw"], color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], label="raw flows (linearised)"
)
ax.plot(
    grid,
    u["raw MC"],
    "o",
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"],
    ms=3.5,
    mfc="white",
    label="raw flows (Monte Carlo)",
)
ax.plot(
    grid,
    u["reconciled"],
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="reconciled flows (linearised)",
)
ax.plot(
    grid,
    u["reconciled MC"],
    "o",
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    ms=3.5,
    mfc="white",
    label="reconciled flows (Monte Carlo)",
)
ax.set_xlabel("recycle ratio R = F6 / F1")
ax.set_ylabel("u(predicted purity) (%)")
ax.set_ylim(0, None)
ax.legend()
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 01 uncertainty](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_uncertainty_001.png)

**Total running time of the script:** (0 minutes 0.192 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
