> Five of the seven streams of the teaching plant carry a flow meter (F1, F2, F3, F4, F6); the bottoms F5 and the purge F7 do not. Reconciliation proceeds in three steps (Crowe, Garcia Campos and Hrymak, 1983):

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_02_partially_measured.html

# Reconciling a plant with unmeasured flows

Five of the seven streams of the teaching plant carry a flow meter (F1, F2, F3, F4, F6); the bottoms F5 and the purge F7 do not. Reconciliation proceeds in three steps (Crowe, Garcia Campos and Hrymak, 1983):

1. project the balances onto the space orthogonal to the columns of the unmeasured flows, which eliminates them,

2. reconcile the measured flows against the projected balances,

3. compute the unmeasured flows from the reconciled ones.

The example shows the projected balances, the reconciled values and their standard deviations, and draws the result on the flowsheet.

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation import project, reconcile
from datareconciliation.benchmarks import [make_measurements](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.make_measurements.html#datareconciliation.benchmarks.make_measurements), [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [plot_network](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_network.html#datareconciliation.plotting.plot_network), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
net, x_true = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
meters = ["F1", "F2", "F3", "F4", "F6"]
sigma = {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6}
y = [make_measurements](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.make_measurements.html#datareconciliation.benchmarks.make_measurements)(
    x_true, [sigma.get(s, 1.0) for s in net.stream_names], seed=4
).iloc[0]
print(y[meters].round(2).to_dict())
P = project(net.incidence(), net.mask(meters))
print([pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(P.G, columns=meters).round(3))

```

```
{'F1': 99.02, 'F2': 179.56, 'F3': 184.16, 'F4': 92.79, 'F6': 79.99}
      F1     F2     F3   F4     F6
0  0.707 -0.000 -0.707 -0.0  0.707
1 -0.707  1.414 -0.707  0.0 -0.707

```

Two projected balances remain: two degrees of redundancy. The QR decomposition returns an orthonormal basis of the space spanned by the mixer balance F1 + F6 - F2 = 0 and the reactor balance F2 - F3 = 0, so each row is a linear combination of the two (the first row is their sum). The separator and splitter balances contain the unmeasured F5 and F7 and disappear in the projection; they are used afterwards to compute F5 and F7.

```Python
res = reconcile(net, {s: y[s] for s in meters}, sigma)
print(
    res.to_frame()[
        ["measured", "sigma", "reconciled", "sigma_hat", "status"]
    ].round(2)
)
print("balances closed:", [np.allclose](https://numpy.org/doc/stable/reference/generated/numpy.allclose.html#numpy.allclose)(net.incidence() @ res.x_hat, 0))
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.4, 3.0))
[plot_network](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_network.html#datareconciliation.plotting.plot_network)(
    net,
    values=[pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)(res.x_hat, index=net.stream_names),
    fmt="{:.1f}",
    measured=meters,
    ax=ax,
)

```

![plot 02 partially measured](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_02_partially_measured_001.png)

```
          measured  sigma  reconciled  sigma_hat        status
variable
F1           99.02    1.5       99.83       1.27     redundant
F2          179.56    2.5      180.74       1.38     redundant
F3          184.16    2.5      180.74       1.38     redundant
F4           92.79    1.2       92.79       1.20  nonredundant
F5             NaN    NaN       87.95       1.83    observable
F6           79.99    1.6       80.91       1.32     redundant
F7             NaN    NaN        7.04       1.75    observable
balances closed: True

<Axes: >

```

**Total running time of the script:** (0 minutes 0.061 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
