"""
Accumulation: reconciling a storage tank with a Kalman filter
=============================================================

A storage tank receives a feed and supplies a consumer; the inflow, the outflow
and the level (converted to the mass in the tank) are measured every minute.
The tank balance ``M[k+1] = M[k] + dt (F_in[k] - F_out[k])`` is a dynamic
constraint: the flows need not be equal, their difference must match the change
of the inventory.

The Kalman filter treats the inventory and the two flows as states, the flows as
random walks (they change, but slowly), and reconciles every new measurement
with the prediction of the balance. The example compares the estimated flows with
the raw measurements and with steady-state reconciliation, which forces the two
flows to be equal and is wrong whenever the level moves.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import KalmanFilter, reconcile_linear
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(9)

# [snippet:tank]
dt = 1 / 60  # h (one-minute samples)
n = 360
t = np.arange(n) * dt
F_in = 50 + 8 * (t > 2) - 5 * (t > 4)  # t/h, two step changes
F_out = 50 + 3 * np.sin(2 * np.pi * t / 3)  # consumer demand
M = 40 + np.concatenate([[0], np.cumsum((F_in - F_out)[:-1] * dt)])
sd = np.array([0.4, 2.0, 2.0])  # inventory (t), inflow and outflow (t/h)
Y = np.column_stack([M, F_in, F_out]) + rng.normal(0, sd, (n, 3))

kf = KalmanFilter(
    F=np.array([[1, dt, -dt], [0, 1, 0], [0, 0, 1]]),
    H=np.eye(3),
    Q=np.diag([1e-6, 0.5, 0.5]),
    R=np.diag(sd**2),
    x=Y[0],
    P=np.diag(sd**2),
)
est = kf.run(Y).iloc[:, :3].to_numpy()
ss = np.array(
    [
        reconcile_linear(np.array([[1.0, -1.0]]), y[1:], sd[1:]).x_hat
        for y in Y
    ]
)
for name, j in [("inflow", 1), ("outflow", 2)]:
    true = (F_in, F_out)[j - 1]
    print(
        f"{name:8s} RMS error  raw "
        f"{np.sqrt(np.mean((Y[:, j] - true) ** 2)):.2f}"
        f"  steady-state {np.sqrt(np.mean((ss[:, j - 1] - true) ** 2)):.2f}"
        f"  Kalman {np.sqrt(np.mean((est[:, j] - true) ** 2)):.2f} t/h"
    )
# [/snippet:tank]

fig, axs = plt.subplots(2, 1, figsize=(6.2, 3.8), sharex=True)
for ax, j, true, name in [
    (axs[0], 1, F_in, "inflow"),
    (axs[1], 2, F_out, "outflow"),
]:
    ax.plot(t, Y[:, j], color=PALETTE["gray"], lw=0.5, label="measured")
    ax.plot(
        t,
        ss[:, j - 1],
        color=PALETTE["orange"],
        lw=0.8,
        label="steady-state reconciliation",
    )
    ax.plot(
        t, est[:, j], color=PALETTE["blue"], lw=1.3, label="Kalman filter"
    )
    ax.plot(t, true, color=PALETTE["verm"], lw=1.0, ls="--", label="true")
    ax.set_ylabel(f"{name} (t/h)")
axs[0].legend(loc="upper left", ncols=2, fontsize=7)
axs[1].set_xlabel("time (h)")
