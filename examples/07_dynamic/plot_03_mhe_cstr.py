"""
Moving-horizon estimation of a nonlinear reactor
================================================

The exothermic CSTR of Seborg et al. is the standard nonlinear test case of
state estimation. Its temperature is measured every 0.1 minutes; its
concentration only by an analyser every two minutes, with a larger error. The
feed concentration, a disturbance, drops by 25 percent after 6 minutes and is
not measured: it is estimated as a third, random-walk state.

Two estimators reconcile the measurements with the model:

* the extended Kalman filter (EKF), which linearises the model at every step
  and clips estimates that leave their bounds;
* moving-horizon estimation (MHE), which solves a bounded least-squares problem
  over the last 15 samples and keeps the concentrations within their physical
  limits as constraints.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy.integrate import solve_ivp

from datareconciliation import ExtendedKalmanFilter, MovingHorizonEstimator
from datareconciliation.benchmarks import CSTR, simulate_cstr
from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:setup]
dt = 0.1
plant = CSTR()
sim = simulate_cstr(
    t_end=20.0,
    dt=dt,
    CAf=lambda t: 1.0 if t < 6 else 0.75,
    Tc=300.0,
    noise={"T": 0.5, "CA": 0.03},
    seed=4,
)
analyser = np.arange(len(sim)) % 20 == 0  # concentration every 2 minutes
Y = np.column_stack(
    [sim["T_meas"], np.where(analyser, sim["CA_meas"], np.nan)]
)


def f(x):  # x = (CA, T, CAf): one sampling interval
    sol = solve_ivp(
        plant.rhs,
        (0, dt),
        x[:2],
        args=(x[2], 350.0, 300.0),
        rtol=1e-6,
        atol=1e-8,
    )
    return np.r_[sol.y[:, -1], x[2]]


def h(x):
    return np.array([x[1], x[0]])


Q, R = np.diag([1e-6, 1e-3, 2e-4]), np.diag([0.5**2, 0.03**2])
x0, P0 = np.array([0.6, 345.0, 0.9]), np.diag([0.05, 4.0, 0.05])
lo, hi = np.array([0.0, 250.0, 0.0]), np.array([2.0, 450.0, 2.0])
ekf = ExtendedKalmanFilter(
    f, h, Q, R, x0.copy(), P0.copy(), lower=lo, upper=hi
)
e = ekf.run(Y, names=["CA", "T", "CAf"])
mhe = MovingHorizonEstimator(
    f, h, Q, R, x0, P0, horizon=15, lower=lo, upper=hi
)
m = mhe.run(Y, names=["CA", "T", "CAf"])
for name, est in [("EKF", e), ("MHE", m)]:
    print(
        f"{name}: RMS error CA {np.sqrt(np.mean((est['CA'] - sim['CA']) ** 2)):.4f} mol/L,"
        f" CAf {np.sqrt(np.mean((est['CAf'] - sim['CAf']) ** 2)):.4f} mol/L"
    )
# [/snippet:setup]

fig, axs = plt.subplots(2, 1, figsize=(6.2, 3.8), sharex=True)
axs[0].plot(
    sim["t"], sim["CA"], color=PALETTE["verm"], ls="--", lw=1, label="true"
)
axs[0].plot(
    sim["t"][analyser],
    sim["CA_meas"][analyser],
    "o",
    color=PALETTE["gray"],
    ms=3,
    label="analyser",
)
axs[0].plot(
    sim["t"], e["CA"], color=PALETTE["orange"], lw=1.1, label="EKF"
)
axs[0].plot(sim["t"], m["CA"], color=PALETTE["blue"], lw=1.3, label="MHE")
axs[0].set_ylabel("CA (mol/L)")
axs[0].legend(ncols=4, fontsize=7, loc="upper right")
axs[1].plot(sim["t"], sim["CAf"], color=PALETTE["verm"], ls="--", lw=1)
axs[1].plot(sim["t"], e["CAf"], color=PALETTE["orange"], lw=1.1)
axs[1].plot(sim["t"], m["CAf"], color=PALETTE["blue"], lw=1.3)
axs[1].set_ylabel("feed CAf (mol/L)")
axs[1].set_xlabel("time (min)")
