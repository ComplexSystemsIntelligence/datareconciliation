"""
Component balances: a bilinear reconciliation problem
=====================================================

The teaching plant converts a reactant A into a product B (an isomerisation, so
the total mass is conserved). Composition analysers measure the mass fraction of
A in the reactor feed (w2), the reactor effluent (w3), the product (w4) and the
bottoms (w5); the fresh feed is pure A, and the splitter does not change the
composition, so the recycle and the purge have the composition of the bottoms.

The component flow of A in stream j is ``F_j * w_j``, the product of two
measured variables, so the component balances are *bilinear*:

* mixer:      F1 * 1  + F6 * w5 - F2 * w2 = 0
* reactor:    F2 * w2 - F3 * w3 - xi      = 0     (xi: amount of A converted)
* separator:  F3 * w3 - F4 * w4 - F5 * w5 = 0

Together with the four total mass balances these are seven equations in twelve
variables: seven flows, four mass fractions and the extent of reaction ``xi``,
which is not measured. The example reconciles one set of measurements and
compares the precision of the flows with that of the flow-only reconciliation of
chapter 4: the composition measurements add redundancy that also sharpens the
flows.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation import reconcile, reconcile_nonlinear
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(21)

# [snippet:model]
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
net, flows = teaching_plant()
B = net.incidence()


def balances(z):
    F, (w2, w3, w4, w5, xi) = z[:7], z[7:]
    F1, F2, F3, F4, F5, F6, F7 = F
    return np.concatenate(
        [
            B @ F,  # total mass, 4 equations
            [
                F1 * 1.0 + F6 * w5 - F2 * w2,  # A in the mixer
                F2 * w2 - F3 * w3 - xi,  # A in the reactor
                F3 * w3 - F4 * w4 - F5 * w5,
            ],
        ]
    )  # A in the separator


z_true = np.r_[flows.to_numpy(), 156 / 180, 66.2 / 180, 0.05, 0.70, 89.8]
assert np.allclose(balances(z_true), 0)
# [/snippet:model]

# [snippet:reconcile]
sigma = np.array(
    [
        1.5,
        2.5,
        2.5,
        1.2,
        np.nan,
        1.6,
        np.nan,
        0.01,
        0.01,
        0.005,
        0.01,
        np.nan,
    ]
)
measured = np.isfinite(sigma)
y = np.where(
    measured, z_true + rng.normal(0, np.nan_to_num(sigma)), np.nan
)
x0 = np.where(measured, y, [0, 0, 0, 0, 85.0, 0, 10.0, 0, 0, 0, 0, 80.0])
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
# [/snippet:reconcile]

# %%
# Flow precision with and without the composition measurements
# ------------------------------------------------------------

# [snippet:compare]
flow_only = reconcile(
    net,
    {s: y[i] for i, s in enumerate(names[:7]) if measured[i]},
    {s: sigma[i] for i, s in enumerate(names[:7]) if measured[i]},
)
cmp_ = pd.DataFrame(
    {
        "flows only": flow_only.std_hat,
        "flows + compositions": res.std_hat[:7],
    },
    index=names[:7],
)
print(cmp_.round(2))
# [/snippet:compare]

fig, ax = plt.subplots(figsize=(6.0, 2.7))
pos = np.arange(7)
ax.bar(
    pos - 0.2,
    cmp_["flows only"],
    0.4,
    color=PALETTE["gray"],
    label="flow balances only",
)
ax.bar(
    pos + 0.2,
    cmp_["flows + compositions"],
    0.4,
    color=PALETTE["blue"],
    label="+ component balances",
)
ax.set_xticks(pos, names[:7])
ax.set_ylabel("σ of estimate (kg/h)")
ax.legend(loc="upper left")
