"""
How much more precise are the reconciled values?
================================================

The covariance of the reconciled values follows from the linear algebra of the
estimator, without any simulation. The example checks it: it reconciles five
thousand independent measurement sets of the teaching plant (meters on F1, F2,
F3, F4, F6) and compares the empirical standard deviations of the estimates
with the theoretical ones. The redundant meters gain precision, the
nonredundant product meter F4 does not, and the unmeasured F5 and F7 are
estimated with a precision that depends on the meters they are computed from.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile
from datareconciliation.benchmarks import make_measurements, teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:mc]
net, x_true = teaching_plant()
meters = ["F1", "F2", "F3", "F4", "F6"]
sigma = {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6}
Y = make_measurements(
    x_true, [sigma.get(s, 1.0) for s in net.stream_names], n=5000, seed=11
)
X = np.array(
    [
        reconcile(net, {s: row[s] for s in meters}, sigma).x_hat
        for _, row in Y.iterrows()
    ]
)
theory = reconcile(net, {s: x_true[s] for s in meters}, sigma).std_hat
for name, emp, th in zip(net.stream_names, X.std(axis=0), theory):
    print(f"{name}: simulated {emp:.3f}  theoretical {th:.3f}")
print(
    "largest bias of the estimates:",
    np.abs(X.mean(0) - x_true.to_numpy()).max().round(3),
)
# [/snippet:mc]

fig, ax = plt.subplots(figsize=(6.0, 2.8))
pos = np.arange(7)
meas = [sigma.get(s, np.nan) for s in net.stream_names]
ax.bar(pos - 0.2, meas, 0.4, color=PALETTE["gray"], label="measured σ")
ax.bar(
    pos + 0.2,
    theory,
    0.4,
    color=PALETTE["blue"],
    label="reconciled σ (theory)",
)
ax.plot(
    pos + 0.2,
    X.std(axis=0),
    "o",
    color=PALETTE["verm"],
    ms=4,
    label="reconciled σ (5000 simulations)",
)
ax.set_xticks(pos, net.stream_names)
ax.set_ylabel("standard deviation (kg/h)")
ax.legend(loc="upper right")
