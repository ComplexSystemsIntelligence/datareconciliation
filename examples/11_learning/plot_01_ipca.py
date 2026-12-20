"""
Learning the constraints and the error variances from data
==========================================================

Chapter 4 showed that PCA of data scaled by the error standard deviations finds
the balances. In practice the error standard deviations are not known either.
Iterative PCA (IPCA; Narasimhan and Shah 2008) estimates both: it scales the
data by the current standard deviations, takes the eigenvectors of the smallest
eigenvalues as constraints, re-estimates the standard deviations from the
residuals of these constraints with the indirect method, and repeats.

The example gives IPCA and plain (autoscaled) PCA 4000 samples of the teaching
plant whose seven meters have very different precision, and compares the learned
constraints with the true balances, the estimated standard deviations with the
true ones, and the reconciled values with the truth.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import subspace_angles

from datareconciliation import PCAConstraints, reconcile_linear
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(5)

# [snippet:ipca]
net, _ = teaching_plant()
B = net.incidence()
N = 4000
feed = 100 + 8 * rng.standard_normal(N)
recycle = 80 + 6 * rng.standard_normal(N)
purge = (0.08 + 0.01 * rng.standard_normal(N)) * feed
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
sigma = np.array(
    [0.5, 2.5, 2.5, 1.2, 1.8, 5.0, 0.6]
)  # a precise feed meter, a poor recycle meter
Y = X + rng.normal(0, sigma, X.shape)

ipca = PCAConstraints(n_constraints=4).fit(Y)
plain = PCAConstraints(n_constraints=4, iterative=False).fit(Y)
for name, model in [("IPCA", ipca), ("autoscaled PCA", plain)]:
    ang = np.degrees(subspace_angles(model.A_.T, B.T)).max()
    err = np.sqrt(np.mean((model.transform(Y) - X) ** 2))
    print(
        f"{name:15s}: largest angle to the true balances {ang:5.2f} deg, RMS "
        f"error {err:.3f} kg/h"
    )
print("estimated sigma:", ipca.noise_std_.round(2), " true:", sigma)
err_true = np.sqrt(
    np.mean(
        (
            np.array(
                [reconcile_linear(B, y, sigma).x_hat for y in Y[:1000]]
            )
            - X[:1000]
        )
        ** 2
    )
)
print(
    "reconciliation with the true model: RMS error %.3f kg/h; raw data %.3f "
    "kg/h"
    % (err_true, np.sqrt(np.mean((Y - X) ** 2)))
)
# [/snippet:ipca]

fig, ax = plt.subplots(figsize=(6.0, 2.6))
pos = np.arange(7)
ax.bar(pos - 0.2, sigma, 0.4, color=PALETTE["gray"], label="true σ")
ax.bar(
    pos + 0.2,
    ipca.noise_std_,
    0.4,
    color=PALETTE["blue"],
    label="estimated by IPCA",
)
ax.set_xticks(pos, net.stream_names)
ax.set_ylabel("σ (kg/h)")
ax.legend()
