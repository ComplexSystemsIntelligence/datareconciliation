"""
Making the predictions of a model obey the balances
===================================================

A multi-output model that predicts all flows of a plant knows nothing about the
balances, and its predictions do not close them. Projecting the predictions onto
the constraints is reconciliation with the predictions as measurements; Chen,
Constante Flores and Li (2024) built the same projection into the last layer of
a neural network (KKT-hPINN). If the true values satisfy the constraints, the
projection can only reduce the error of every prediction, in the metric of the
projection.

The example trains a k-nearest-neighbour model to predict the seven flows of the
teaching plant from three setpoints (feed, recycle, purge fraction), with noisy
measured flows as targets, and compares the predictions before and after the
projection.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from sklearn.neighbors import KNeighborsRegressor

from datareconciliation import ConstraintProjector
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(12)

# [snippet:project]
net, _ = teaching_plant()
B = net.incidence()
sigma = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])


def plant(n):
    S = np.column_stack(
        [
            rng.uniform(90, 110, n),
            rng.uniform(60, 100, n),
            rng.uniform(0.05, 0.11, n),
        ]
    )
    feed, recycle, purge = S[:, 0], S[:, 1], S[:, 2] * S[:, 0]
    X = np.column_stack(
        [
            feed,
            feed + recycle,
            feed + recycle,
            feed - purge,
            recycle + purge,
            recycle,
            purge,
        ]
    )
    return S, X, X + rng.normal(0, sigma, X.shape)


S_tr, _, Y_tr = plant(300)
S_te, X_te, _ = plant(300)
knn = KNeighborsRegressor(10).fit(S_tr, Y_tr)
proj = ConstraintProjector(KNeighborsRegressor(10), B, W=sigma**2).fit(
    S_tr, Y_tr
)
P0, P1 = knn.predict(S_te), proj.predict(S_te)
for name, P in [("k-NN", P0), ("k-NN + projection", P1)]:
    print(
        f"{name:18s}: RMSE per flow "
        f"{np.sqrt(np.mean((P - X_te) ** 2, axis=0)).round(2)},"
        f" largest imbalance {np.abs(P @ B.T).max():.2f} kg/h"
    )
w0 = np.sum(((P0 - X_te) / sigma) ** 2, axis=1)
w1 = np.sum(((P1 - X_te) / sigma) ** 2, axis=1)
print(
    "weighted error increased by the projection in %d of %d test points"
    % ((w1 > w0 + 1e-9).sum(), len(w0))
)
# [/snippet:project]

fig, ax = plt.subplots(figsize=(6.0, 2.6))
pos = np.arange(7)
ax.bar(
    pos - 0.2,
    np.sqrt(np.mean((P0 - X_te) ** 2, axis=0)),
    0.4,
    color=PALETTE["gray"],
    label="k-NN",
)
ax.bar(
    pos + 0.2,
    np.sqrt(np.mean((P1 - X_te) ** 2, axis=0)),
    0.4,
    color=PALETTE["blue"],
    label="k-NN + projection",
)
ax.set_xticks(pos, net.stream_names)
ax.set_ylabel("test RMSE (kg/h)")
ax.legend()
