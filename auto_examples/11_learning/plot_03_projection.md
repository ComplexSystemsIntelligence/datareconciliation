> A multi-output model that predicts all flows of a plant knows nothing about the balances, and its predictions do not close them.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/11_learning/plot_03_projection.html

# Making the predictions of a model obey the balances

A multi-output model that predicts all flows of a plant knows nothing about the balances, and its predictions do not close them. Projecting the predictions onto the constraints is reconciliation with the predictions as measurements; Chen, Constante Flores and Li (2024) built the same projection into the last layer of a neural network (KKT-hPINN). If the true values satisfy the constraints, the projection can only reduce the error of every prediction, in the metric of the projection.

The example trains a k-nearest-neighbour model to predict the seven flows of the teaching plant from three setpoints (feed, recycle, purge fraction), with noisy measured flows as targets, and compares the predictions before and after the projection.

![plot 03 projection](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_03_projection_001.png)

```
k-NN              : RMSE per flow [0.85 1.15 1.15 2.05 2.08 0.8  1.89], largest imbalance 3.04 kg/h
k-NN + projection : RMSE per flow [0.74 0.98 0.98 2.04 2.02 0.74 1.89], largest imbalance 0.00 kg/h
weighted error increased by the projection in 0 of 300 test points

<matplotlib.legend.Legend object at 0x7f930d116ba0>

```

```Python
import matplotlib.pyplot as plt
import numpy as np
from sklearn.neighbors import [KNeighborsRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsRegressor.html#sklearn.neighbors.KNeighborsRegressor)

from datareconciliation import ConstraintProjector
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(12)
net, _ = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
B = net.incidence()
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])

def plant(n):
    S = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
        [
            rng.uniform(90, 110, n),
            rng.uniform(60, 100, n),
            rng.uniform(0.05, 0.11, n),
        ]
    )
    feed, recycle, purge = S[:, 0], S[:, 1], S[:, 2] * S[:, 0]
    X = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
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
knn = [KNeighborsRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsRegressor.html#sklearn.neighbors.KNeighborsRegressor)(10).fit(S_tr, Y_tr)
proj = ConstraintProjector([KNeighborsRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.neighbors.KNeighborsRegressor.html#sklearn.neighbors.KNeighborsRegressor)(10), B, W=sigma**2).fit(
    S_tr, Y_tr
)
P0, P1 = knn.predict(S_te), proj.predict(S_te)
for name, P in [("k-NN", P0), ("k-NN + projection", P1)]:
    print(
        f"{name:18s}: RMSE per flow "
        f"{[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((P - X_te) ** 2, axis=0)).round(2)},"
        f" largest imbalance {np.abs(P @ B.T).max():.2f} kg/h"
    )
w0 = [np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)(((P0 - X_te) / sigma) ** 2, axis=1)
w1 = [np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)(((P1 - X_te) / sigma) ** 2, axis=1)
print(
    "weighted error increased by the projection in %d of %d test points"
    % ((w1 > w0 + 1e-9).sum(), len(w0))
)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.6))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(7)
ax.bar(
    pos - 0.2,
    [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((P0 - X_te) ** 2, axis=0)),
    0.4,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    label="k-NN",
)
ax.bar(
    pos + 0.2,
    [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((P1 - X_te) ** 2, axis=0)),
    0.4,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="k-NN + projection",
)
ax.set_xticks(pos, net.stream_names)
ax.set_ylabel("test RMSE (kg/h)")
ax.legend()

```

**Total running time of the script:** (0 minutes 0.091 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
