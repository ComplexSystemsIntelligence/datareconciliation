"""
Reconciling a plant with unmeasured flows
=========================================

Five of the seven streams of the teaching plant carry a flow meter (F1, F2, F3,
F4, F6); the bottoms F5 and the purge F7 do not. Reconciliation proceeds in
three steps (Crowe, Garcia Campos and Hrymak, 1983):

1. project the balances onto the space orthogonal to the columns of the
   unmeasured flows, which eliminates them,
2. reconcile the measured flows against the projected balances,
3. compute the unmeasured flows from the reconciled ones.

The example shows the projected balances, the reconciled values and their
standard deviations, and draws the result on the flowsheet.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation import project, reconcile
from datareconciliation.benchmarks import make_measurements, teaching_plant
from datareconciliation.plotting import plot_network, use_style

use_style()

# [snippet:setup]
net, x_true = teaching_plant()
meters = ["F1", "F2", "F3", "F4", "F6"]
sigma = {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6}
y = make_measurements(
    x_true, [sigma.get(s, 1.0) for s in net.stream_names], seed=4
).iloc[0]
print(y[meters].round(2).to_dict())
# [/snippet:setup]

# [snippet:project]
P = project(net.incidence(), net.mask(meters))
print(pd.DataFrame(P.G, columns=meters).round(3))
# [/snippet:project]

# %%
# Two projected balances remain: two degrees of redundancy. The QR
# decomposition returns an orthonormal basis of the space spanned by the mixer
# balance F1 + F6 - F2 = 0 and the reactor balance F2 - F3 = 0, so each row is a
# linear combination of the two (the first row is their sum). The separator and splitter balances
# contain the unmeasured F5 and F7 and disappear in the projection; they are used
# afterwards to compute F5 and F7.

# [snippet:reconcile]
res = reconcile(net, {s: y[s] for s in meters}, sigma)
print(
    res.to_frame()[
        ["measured", "sigma", "reconciled", "sigma_hat", "status"]
    ].round(2)
)
print("balances closed:", np.allclose(net.incidence() @ res.x_hat, 0))
# [/snippet:reconcile]

fig, ax = plt.subplots(figsize=(6.4, 3.0))
plot_network(
    net,
    values=pd.Series(res.x_hat, index=net.stream_names),
    fmt="{:.1f}",
    measured=meters,
    ax=ax,
)
