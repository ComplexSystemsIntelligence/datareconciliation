> The heat exchanger of chapter 5 has a parameter that no instrument measures: the product UA of its heat-transfer coefficient and area. It links the duty to the logarithmic mean temperature difference, Q = UA * LMTD.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/10_identification/plot_01_drpe_ua.html

# Estimating a model parameter with reconciliation

The heat exchanger of chapter 5 has a parameter that no instrument measures: the product UA of its heat-transfer coefficient and area. It links the duty to the logarithmic mean temperature difference, `Q=UA*LMTD`. With the energy balance this gives two constraints in six measured variables and one unknown parameter: UA is observable and one degree of redundancy is left.

The naive estimate divides the measured duty by the measured LMTD. The reconciled estimate treats UA as an unmeasured variable of the reconciliation problem, so that the energy balance first makes the six measurements consistent. The example compares the two over 300 samples of one steady state.

![plot 01 drpe ua](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_drpe_ua_001.png)

```
true UA 3.20 kW/K
naive:      mean 3.201  sd 0.077
reconciled: mean 3.199  sd 0.062  (predicted sd 0.061)

<matplotlib.legend.Legend object at 0x7f930d1140e0>

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile_nonlinear
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.benchmarks.heat_exchanger import (
    exchanger,
    h_oil,
    lmtd,
    steady_state,
)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(31)
UA_true = 3.2  # kW/K
x = steady_state(UA_true)
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([0.04, 0.5, 0.5, 0.04, 0.5, 0.5])
Y = x + rng.normal(0, sigma, (300, 6))
naive = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [
        y[0] * (h_oil(y[1]) - h_oil(y[2])) / lmtd(*y[[1, 2, 4, 5]])
        for y in Y
    ]
)
rec, rec_sd = , 
for y in Y:
    r = reconcile_nonlinear(
        exchanger,
        [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[y, [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)],
        [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[sigma, [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)],
        [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[y, 3.0],
        measured=[np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[[np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(6, bool), False],
    )
    rec.append(r.x_hat[6])
    rec_sd.append(r.std_hat[6])
print("true UA %.2f kW/K" % UA_true)
print("naive:      mean %.3f  sd %.3f" % ([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(naive), [np.std](https://numpy.org/doc/stable/reference/generated/numpy.std.html#numpy.std)(naive)))
print(
    "reconciled: mean %.3f  sd %.3f  (predicted sd %.3f)"
    % ([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(rec), [np.std](https://numpy.org/doc/stable/reference/generated/numpy.std.html#numpy.std)(rec), [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(rec_sd))
)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.6))
bins = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(2.6, 3.8, 50)
ax.hist(
    naive,
    bins,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    alpha=0.7,
    label="naive: measured duty / measured LMTD",
)
ax.hist(
    rec,
    bins,
    histtype="step",
    lw=1.6,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="reconciled (UA as unknown)",
)
ax.axvline(UA_true, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], ls="--", lw=1.2, label="true")
ax.set_xlabel("UA (kW/K)")
ax.set_ylabel("samples")
ax.legend(fontsize=7)

```

**Total running time of the script:** (0 minutes 2.121 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
