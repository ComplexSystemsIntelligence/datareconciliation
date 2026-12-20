> Principal component analysis (PCA) and data reconciliation solve the same problem from opposite ends.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_04_pca_view.html

# Reconciliation and principal component analysis

Principal component analysis (PCA) and data reconciliation solve the same problem from opposite ends. The true flows of the teaching plant satisfy four balances, so they move in a three-dimensional subspace of the seven-dimensional space of flows. PCA, given only data, finds that subspace as the span of the leading principal components; the remaining components, those with the smallest variance, span the space of the balances. Projecting a sample onto the principal subspace is reconciliation with equal weights; after scaling every variable by its error standard deviation it is reconciliation with the weights `Sigma^{-1}` (Narasimhan and Shah 2008; Narasimhan and Bhatt 2015).

The example generates 1000 samples of the plant with varying throughput and recycle, scales them by the error standard deviations, and compares

1. the eigenvalues of the covariance: three large, four equal to one (noise),

2. the learned constraint space with the row space of the incidence matrix,

3. the PCA reconstruction with the reconciled values.

![three process directions, four noise, same answer, different route](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_04_pca_view_001.png)

```
eigenvalues: [91.4  32.12  8.62  1.12  1.04  1.    0.94]
largest angle between learned and true constraint spaces: 3.21 degrees
largest difference PCA vs reconciliation (first 200 samples): 0.453 kg/h

Text(0.0, 1.0, 'same answer, different route')

```

```Python
import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import [subspace_angles](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.subspace_angles.html#scipy.linalg.subspace_angles)

from datareconciliation import reconcile_linear
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(5)
net, _ = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
B = net.incidence()
N = 1000
feed = 100 + 8 * rng.standard_normal(N)
recycle = 80 + 6 * rng.standard_normal(N)
split = 0.08 + 0.01 * rng.standard_normal(N)
purge = split * feed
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
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])
Y = X + rng.normal(0, sigma, X.shape)
Z = (Y - Y.mean(0)) / sigma  # scale by the error standard deviations
evals, evecs = [np.linalg.eigh](https://numpy.org/doc/stable/reference/generated/numpy.linalg.eigh.html#numpy.linalg.eigh)([np.cov](https://numpy.org/doc/stable/reference/generated/numpy.cov.html#numpy.cov)(Z, rowvar=False))
evals, evecs = evals[::-1], evecs[:, ::-1]
print("eigenvalues:", evals.round(2))
W_res = evecs[
    :, 3:
]  # four smallest: the learned constraints (scaled space)
A_learned = (
    W_res / sigma[:, None]
).T  # back to the original variables: A_learned @ x = const
angles = [np.degrees](https://numpy.org/doc/stable/reference/generated/numpy.degrees.html#numpy.degrees)([subspace_angles](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.subspace_angles.html#scipy.linalg.subspace_angles)(A_learned.T, B.T))
print(
    "largest angle between learned and true constraint spaces: %.2f degrees"
    % angles.max()
)
W = evecs[:, :3]
Zhat = Z @ W @ W.T  # projection onto the principal subspace
X_pca = Zhat * sigma + Y.mean(0)
X_dr = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([reconcile_linear(B, y, sigma).x_hat for y in Y[:200]])
print(
    "largest difference PCA vs reconciliation (first 200 samples): %.3f kg/h"
    % np.abs(X_pca[:200] - X_dr).max()
)
fig, axs = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(6.4, 2.6))
axs[0].bar(
    range(1, 8), evals, color=[[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"]] * 3 + [[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"]] * 4
)
axs[0].axhline(1, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], ls="--", lw=1)
axs[0].set_yscale("log")
axs[0].set_xlabel("principal component")
axs[0].set_ylabel("eigenvalue (scaled data)")
axs[0].set_title("three process directions, four noise", loc="left")
axs[1].scatter(X_dr[:, 6], X_pca[:200, 6], s=8, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"])
lim = [X_dr[:, 6].min() - 0.5, X_dr[:, 6].max() + 0.5]
axs[1].plot(lim, lim, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], lw=1)
axs[1].set_xlabel("reconciled purge F7 (kg/h)")
axs[1].set_ylabel("PCA reconstruction (kg/h)")
axs[1].set_title("same answer, different route", loc="left")

```

**Total running time of the script:** (0 minutes 0.184 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
