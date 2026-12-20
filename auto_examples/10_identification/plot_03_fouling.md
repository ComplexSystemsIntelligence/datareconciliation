> Parameters drift. Deposits build up on the tubes of the heat exchanger and its UA falls from 3.2 to 2.4 kW/K over four months. Once a day the exchanger is at steady state and the six measurements are recorded.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/10_identification/plot_03_fouling.html

# Tracking a drifting parameter: fouling of a heat exchanger

Parameters drift. Deposits build up on the tubes of the heat exchanger and its UA falls from 3.2 to 2.4 kW/K over four months. Once a day the exchanger is at steady state and the six measurements are recorded. Estimating UA every day by reconciliation gives a fouling curve from which the cleaning can be scheduled; Farsang, Németh and Abonyi (2015) monitored catalyst deactivation in the same way.

The example compares the daily naive and reconciled estimates with the true fouling curve and fits a trend to each.

![plot 03 fouling](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_03_fouling_001.png)

```
RMS error of the daily estimates: naive 0.074, reconciled 0.055 kW/K

<matplotlib.legend.Legend object at 0x7f930d197a40>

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
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(8)
days = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(120)
UA = 2.4 + 0.8 * [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(-days / 45.0)
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([0.04, 0.5, 0.5, 0.04, 0.5, 0.5])
naive, rec, sd = , , 
for ua in UA:
    y = steady_state(
        ua, mh=2.0 * (1 + 0.1 * rng.standard_normal())
    ) + rng.normal(0, sigma)
    naive.append(
        y[0] * (h_oil(y[1]) - h_oil(y[2])) / lmtd(*y[[1, 2, 4, 5]])
    )
    r = reconcile_nonlinear(
        exchanger,
        [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[y, [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)],
        [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[sigma, [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)],
        [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[y, 3.0],
        measured=[np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[[np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(6, bool), False],
    )
    rec.append(r.x_hat[6])
    sd.append(r.std_hat[6])
naive, rec, sd = map([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array), (naive, rec, sd))
print(
    "RMS error of the daily estimates: naive %.3f, reconciled %.3f kW/K"
    % (
        [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((naive - UA) ** 2)),
        [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((rec - UA) ** 2)),
    )
)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.2, 2.8))
ax.plot(
    days,
    naive,
    ".",
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    ms=4,
    label="naive daily estimate",
)
ax.errorbar(
    days,
    rec,
    yerr=sd,
    fmt=".",
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    ms=4,
    elinewidth=0.6,
    label="reconciled ± σ",
)
ax.plot(days, UA, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], lw=1.4, label="true UA")
ax.set_xlabel("day")
ax.set_ylabel("UA (kW/K)")
ax.legend(ncols=3, fontsize=7, loc="upper right")

```

**Total running time of the script:** (0 minutes 1.300 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
