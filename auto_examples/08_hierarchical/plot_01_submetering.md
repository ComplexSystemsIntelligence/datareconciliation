> The electricity of a site is measured by a precise fiscal meter at the grid connection, by two plant meters and by sub-meters on five process units.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/08_hierarchical/plot_01_submetering.html

# Sub-metering: when the sub-meters do not add up

The electricity of a site is measured by a precise fiscal meter at the grid connection, by two plant meters and by sub-meters on five process units. The sum of the sub-meters never equals the plant meter, and the plant meters never add up to the site meter. The hierarchy is a set of linear constraints, `parent=sumofchildren`, and reconciliation makes the readings coherent, weighting every meter by its uncertainty. One unit (U5) has no sub-meter; its consumption follows from the difference of its plant meter and the other sub-meters.

The example reconciles one day of readings (MWh) and checks the precision of the reconciled values by simulation.

![plot 01 submetering](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_submetering_001.png)

```
           true  measured  sigma  reconciled  sigma_hat        status
variable
Site      160.0    161.63   0.80      160.45       0.64     redundant
P1         85.0     82.83   0.85       84.10       0.62     redundant
P2         75.0     75.31   0.75       76.35       0.62     redundant
U1         42.0     41.28   1.26       41.43       0.85     redundant
U2         18.0     17.76   0.54       17.78       0.51     redundant
U3         25.0     24.84   0.75       24.89       0.67     redundant
U4         61.0     57.30   1.83       57.30       1.83  nonredundant
U5         14.0       NaN    NaN       19.05       1.93    observable
site - plants: 3.49 MWh, P1 - its units: -1.05 MWh

<matplotlib.legend.Legend object at 0x7f9334e823c0>

```

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation import Hierarchy, reconcile_linear
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(3)
h = Hierarchy(
    {"Site": ["P1", "P2"], "P1": ["U1", "U2", "U3"], "P2": ["U4", "U5"]}
)
A = h.constraint_matrix()
truth = [pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)(
    {"U1": 42.0, "U2": 18.0, "U3": 25.0, "U4": 61.0, "U5": 14.0}
)
x = h.summing_matrix() @ truth[h.bottom].to_numpy()
rel = {
    "Site": 0.005,
    "P1": 0.01,
    "P2": 0.01,
    "U1": 0.03,
    "U2": 0.03,
    "U3": 0.03,
    "U4": 0.03,
    "U5": [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan),
}
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([rel[s] * v for s, v in zip(h.series, x)])
measured = [np.isfinite](https://numpy.org/doc/stable/reference/generated/numpy.isfinite.html#numpy.isfinite)(sigma)
y = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(measured, x + rng.normal(0, [np.nan_to_num](https://numpy.org/doc/stable/reference/generated/numpy.nan_to_num.html#numpy.nan_to_num)(sigma)), [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan))
res = reconcile_linear(A, y, sigma, measured, names=h.series)
table = res.to_frame()[
    ["measured", "sigma", "reconciled", "sigma_hat", "status"]
]
table.insert(0, "true", x)
print(table.round(2))
m = dict(zip(h.series, y))
print(
    "site - plants: %.2f MWh, P1 - its units: %.2f MWh"
    % (
        m["Site"] - m["P1"] - m["P2"],
        m["P1"] - m["U1"] - m["U2"] - m["U3"],
    )
)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.7))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(h.series))
ax.bar(
    pos - 0.2, 100 * sigma / x, 0.4, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], label="meter"
)
ax.bar(
    pos + 0.2,
    100 * res.std_hat / x,
    0.4,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="reconciled",
)
ax.set_xticks(pos, h.series)
ax.set_ylabel("relative σ (%)")
ax.legend(loc="upper left")

```

**Total running time of the script:** (0 minutes 0.077 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
