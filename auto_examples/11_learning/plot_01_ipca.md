> Chapter 4 showed that PCA of data scaled by the error standard deviations finds the balances. In practice the error standard deviations are not known either. Iterative PCA (IPCA;

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/11_learning/plot_01_ipca.html

# Learning the constraints and the error variances from data

Chapter 4 showed that PCA of data scaled by the error standard deviations finds the balances. In practice the error standard deviations are not known either. Iterative PCA (IPCA; Narasimhan and Shah 2008) estimates both: it scales the data by the current standard deviations, takes the eigenvectors of the smallest eigenvalues as constraints, re-estimates the standard deviations from the residuals of these constraints with the indirect method, and repeats.

The example gives IPCA and plain (autoscaled) PCA 4000 samples of the teaching plant whose seven meters have very different precision, and compares the learned constraints with the true balances, the estimated standard deviations with the true ones, and the reconciled values with the truth.

![plot 01 ipca](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_ipca_001.png)

```
IPCA           : largest angle to the true balances  6.10 deg, RMS error 1.030 kg/h
autoscaled PCA : largest angle to the true balances  9.64 deg, RMS error 1.516 kg/h
estimated sigma: [0.47 2.48 2.52 1.16 1.79 4.97 0.68]  true: [0.5 2.5 2.5 1.2 1.8 5.  0.6]
reconciliation with the true model: RMS error 1.008 kg/h; raw data 2.465 kg/h

<matplotlib.legend.Legend object at 0x7f930c7a14c0>

```

```Python
import matplotlib.pyplot as plt
import numpy as np
from scipy.linalg import [subspace_angles](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.subspace_angles.html#scipy.linalg.subspace_angles)

from datareconciliation import PCAConstraints, reconcile_linear
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(5)
net, _ = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
B = net.incidence()
N = 4000
feed = 100 + 8 * rng.standard_normal(N)
recycle = 80 + 6 * rng.standard_normal(N)
purge = (0.08 + 0.01 * rng.standard_normal(N)) * feed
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
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [0.5, 2.5, 2.5, 1.2, 1.8, 5.0, 0.6]
)  # a precise feed meter, a poor recycle meter
Y = X + rng.normal(0, sigma, X.shape)

ipca = PCAConstraints(n_constraints=4).fit(Y)
plain = PCAConstraints(n_constraints=4, iterative=False).fit(Y)
for name, model in [("IPCA", ipca), ("autoscaled PCA", plain)]:
    ang = [np.degrees](https://numpy.org/doc/stable/reference/generated/numpy.degrees.html#numpy.degrees)([subspace_angles](https://docs.scipy.org/doc/scipy/reference/generated/scipy.linalg.subspace_angles.html#scipy.linalg.subspace_angles)(model.A_.T, B.T)).max()
    err = [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((model.transform(Y) - X) ** 2))
    print(
        f"{name:15s}: largest angle to the true balances {ang:5.2f} deg, RMS "
        f"error {err:.3f} kg/h"
    )
print("estimated sigma:", ipca.noise_std_.round(2), " true:", sigma)
err_true = [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(
    [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
        (
            [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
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
    % (err_true, [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((Y - X) ** 2)))
)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.6))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(7)
ax.bar(pos - 0.2, sigma, 0.4, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], label="true σ")
ax.bar(
    pos + 0.2,
    ipca.noise_std_,
    0.4,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="estimated by IPCA",
)
ax.set_xticks(pos, net.stream_names)
ax.set_ylabel("σ (kg/h)")
ax.legend()

```

**Total running time of the script:** (0 minutes 0.232 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
