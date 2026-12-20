> A storage tank receives a feed and supplies a consumer; the inflow, the outflow and the level (converted to the mass in the tank) are measured every minute.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/07_dynamic/plot_02_inventory_kalman.html

# Accumulation: reconciling a storage tank with a Kalman filter

A storage tank receives a feed and supplies a consumer; the inflow, the outflow and the level (converted to the mass in the tank) are measured every minute. The tank balance `M[k+1]=M[k]+dt(F_in[k]-F_out[k])` is a dynamic constraint: the flows need not be equal, their difference must match the change of the inventory.

The Kalman filter treats the inventory and the two flows as states, the flows as random walks (they change, but slowly), and reconciles every new measurement with the prediction of the balance. The example compares the estimated flows with the raw measurements and with steady-state reconciliation, which forces the two flows to be equal and is wrong whenever the level moves.

![plot 02 inventory kalman](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_02_inventory_kalman_001.png)

```
inflow   RMS error  raw 1.93  steady-state 3.05  Kalman 0.92 t/h
outflow  RMS error  raw 1.97  steady-state 3.15  Kalman 0.82 t/h

Text(0.5, 33.33985937499999, 'time (h)')

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import KalmanFilter, reconcile_linear
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(9)
dt = 1 / 60  # h (one-minute samples)
n = 360
t = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(n) * dt
F_in = 50 + 8 * (t > 2) - 5 * (t > 4)  # t/h, two step changes
F_out = 50 + 3 * [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)(2 * [np.pi](https://numpy.org/doc/stable/reference/constants.html#numpy.pi) * t / 3)  # consumer demand
M = 40 + [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)([[0], [np.cumsum](https://numpy.org/doc/stable/reference/generated/numpy.cumsum.html#numpy.cumsum)((F_in - F_out)[:-1] * dt)])
sd = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([0.4, 2.0, 2.0])  # inventory (t), inflow and outflow (t/h)
Y = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([M, F_in, F_out]) + rng.normal(0, sd, (n, 3))

kf = KalmanFilter(
    F=[np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[1, dt, -dt], [0, 1, 0], [0, 0, 1]]),
    H=[np.eye](https://numpy.org/doc/stable/reference/generated/numpy.eye.html#numpy.eye)(3),
    Q=[np.diag](https://numpy.org/doc/stable/reference/generated/numpy.diag.html#numpy.diag)([1e-6, 0.5, 0.5]),
    R=[np.diag](https://numpy.org/doc/stable/reference/generated/numpy.diag.html#numpy.diag)(sd**2),
    x=Y[0],
    P=[np.diag](https://numpy.org/doc/stable/reference/generated/numpy.diag.html#numpy.diag)(sd**2),
)
est = kf.run(Y).iloc[:, :3].to_numpy()
ss = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [
        reconcile_linear([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[1.0, -1.0]]), y[1:], sd[1:]).x_hat
        for y in Y
    ]
)
for name, j in [("inflow", 1), ("outflow", 2)]:
    true = (F_in, F_out)[j - 1]
    print(
        f"{name:8s} RMS error  raw "
        f"{[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((Y[:, j] - true) ** 2)):.2f}"
        f"  steady-state {[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((ss[:, j - 1] - true) ** 2)):.2f}"
        f"  Kalman {[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((est[:, j] - true) ** 2)):.2f} t/h"
    )
fig, axs = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(6.2, 3.8), sharex=True)
for ax, j, true, name in [
    (axs[0], 1, F_in, "inflow"),
    (axs[1], 2, F_out, "outflow"),
]:
    ax.plot(t, Y[:, j], color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], lw=0.5, label="measured")
    ax.plot(
        t,
        ss[:, j - 1],
        color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"],
        lw=0.8,
        label="steady-state reconciliation",
    )
    ax.plot(
        t, est[:, j], color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], lw=1.3, label="Kalman filter"
    )
    ax.plot(t, true, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], lw=1.0, ls="--", label="true")
    ax.set_ylabel(f"{name} (t/h)")
axs[0].legend(loc="upper left", ncols=2, fontsize=7)
axs[1].set_xlabel("time (h)")

```

**Total running time of the script:** (0 minutes 0.177 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
