> The teaching plant converts a reactant A into a product B (an isomerisation, so the total mass is conserved).

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_01_bilinear.html

# Component balances: a bilinear reconciliation problem

The teaching plant converts a reactant A into a product B (an isomerisation, so the total mass is conserved). Composition analysers measure the mass fraction of A in the reactor feed (w2), the reactor effluent (w3), the product (w4) and the bottoms (w5); the fresh feed is pure A, and the splitter does not change the composition, so the recycle and the purge have the composition of the bottoms.

The component flow of A in stream j is `F_j*w_j`, the product of two measured variables, so the component balances are *bilinear*:

- mixer: F1 * 1 + F6 * w5 - F2 * w2 = 0

- reactor: F2 * w2 - F3 * w3 - xi = 0 (xi: amount of A converted)

- separator: F3 * w3 - F4 * w4 - F5 * w5 = 0

Together with the four total mass balances these are seven equations in twelve variables: seven flows, four mass fractions and the extent of reaction `xi`, which is not measured. The example reconciles one set of measurements and compares the precision of the flows with that of the flow-only reconciliation of chapter 4: the composition measurements add redundancy that also sharpens the flows.

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation import reconcile, reconcile_nonlinear
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(21)
names = [
    "F1",
    "F2",
    "F3",
    "F4",
    "F5",
    "F6",
    "F7",
    "w2",
    "w3",
    "w4",
    "w5",
    "xi",
]
net, flows = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
B = net.incidence()

def balances(z):
    F, (w2, w3, w4, w5, xi) = z[:7], z[7:]
    F1, F2, F3, F4, F5, F6, F7 = F
    return [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)(
        [
            B @ F,  # total mass, 4 equations
            [
                F1 * 1.0 + F6 * w5 - F2 * w2,  # A in the mixer
                F2 * w2 - F3 * w3 - xi,  # A in the reactor
                F3 * w3 - F4 * w4 - F5 * w5,
            ],
        ]
    )  # A in the separator

z_true = [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[flows.to_numpy(), 156 / 180, 66.2 / 180, 0.05, 0.70, 89.8]
assert [np.allclose](https://numpy.org/doc/stable/reference/generated/numpy.allclose.html#numpy.allclose)(balances(z_true), 0)
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [
        1.5,
        2.5,
        2.5,
        1.2,
        [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan),
        1.6,
        [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan),
        0.01,
        0.01,
        0.005,
        0.01,
        [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan),
    ]
)
measured = [np.isfinite](https://numpy.org/doc/stable/reference/generated/numpy.isfinite.html#numpy.isfinite)(sigma)
y = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(
    measured, z_true + rng.normal(0, [np.nan_to_num](https://numpy.org/doc/stable/reference/generated/numpy.nan_to_num.html#numpy.nan_to_num)(sigma)), [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)
)
x0 = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(measured, y, [0, 0, 0, 0, 85.0, 0, 10.0, 0, 0, 0, 0, 80.0])
res = reconcile_nonlinear(
    balances,
    y,
    sigma,
    x0,
    measured=measured,
    names=names,
    bounds=[(0, None)] * 7 + [(0, 1)] * 4 + [(0, None)],
)
table = res.to_frame()[
    ["measured", "sigma", "reconciled", "sigma_hat", "status"]
]
table.insert(0, "true", z_true)
print(table.round(3))
print(
    "largest constraint violation:", res.info["max_constraint_violation"]
)

```

```
             true  measured  sigma  reconciled  sigma_hat      status
variable
F1        100.000   100.538  1.500     100.457      1.254   redundant
F2        180.000   183.777  2.500     179.619      1.344   redundant
F3        180.000   175.534  2.500     179.619      1.344   redundant
F4         92.000    94.024  1.200      93.903      1.124   redundant
F5         88.000       NaN    NaN      85.716      1.680  observable
F6         80.000    78.720  1.600      79.162      1.290   redundant
F7          8.000       NaN    NaN       6.554      1.656  observable
w2          0.867     0.856  0.010       0.868      0.004   redundant
w3          0.368     0.366  0.010       0.363      0.006   redundant
w4          0.050     0.054  0.005       0.054      0.005   redundant
w5          0.700     0.706  0.010       0.701      0.009   redundant
xi         89.800       NaN    NaN      90.744      0.917  observable
largest constraint violation: 2.842170943040401e-14

```

## Flow precision with and without the composition measurements

```Python
flow_only = reconcile(
    net,
    {s: y[i] for i, s in enumerate(names[:7]) if measured[i]},
    {s: sigma[i] for i, s in enumerate(names[:7]) if measured[i]},
)
cmp_ = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
    {
        "flows only": flow_only.std_hat,
        "flows + compositions": res.std_hat[:7],
    },
    index=names[:7],
)
print(cmp_.round(2))
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.7))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(7)
ax.bar(
    pos - 0.2,
    cmp_["flows only"],
    0.4,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    label="flow balances only",
)
ax.bar(
    pos + 0.2,
    cmp_["flows + compositions"],
    0.4,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="+ component balances",
)
ax.set_xticks(pos, names[:7])
ax.set_ylabel("σ of estimate (kg/h)")
ax.legend(loc="upper left")

```

![plot 01 bilinear](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_bilinear_001.png)

```
    flows only  flows + compositions
F1        1.27                  1.25
F2        1.38                  1.34
F3        1.38                  1.34
F4        1.20                  1.12
F5        1.83                  1.68
F6        1.32                  1.29
F7        1.75                  1.66

<matplotlib.legend.Legend object at 0x7f93350c3e60>

```

**Total running time of the script:** (0 minutes 0.083 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
