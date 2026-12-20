> Reconciliation weights every measurement by the inverse of its error variance, so the variances must be known. The direct method takes the sample variance of each signal during a period that looks steady.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/02_errors/plot_02_variance_estimation.html

# Estimating the error variances: direct and indirect methods

Reconciliation weights every measurement by the inverse of its error variance, so the variances must be known. The *direct* method takes the sample variance of each signal during a period that looks steady. It overestimates the variance whenever the true value moves, because it cannot tell process variation from measurement noise. The *indirect* method of Almasy and Mah (1984) uses the balance residuals `r=Ay` instead: the true values satisfy the balances, so they cancel from the residuals, and only the measurement errors remain.

The example measures all seven streams of the teaching plant for 500 samples while the throughput and the recycle ratio vary slowly, and compares the two estimates with the true standard deviations.

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import estimate_variances
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(7)
net, x0 = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
A = net.incidence()
N = 500
k = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(N)
feed = 100 + 6 * [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)(2 * [np.pi](https://numpy.org/doc/stable/reference/constants.html#numpy.pi) * k / 250)  # fresh feed varies +-6 %
recycle = 80 + 5 * [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)(
    2 * [np.pi](https://numpy.org/doc/stable/reference/constants.html#numpy.pi) * k / 170 + 1.0
)  # recycle varies independently
purge = 0.08 * feed  # 8 % of the feed is purged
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
)  # F1..F7, every balance closes
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4]
)  # true standard deviations
Y = X + rng.normal(0, sigma, X.shape)
assert [np.allclose](https://numpy.org/doc/stable/reference/generated/numpy.allclose.html#numpy.allclose)(X @ A.T, 0)
direct = Y.std(axis=0, ddof=1)
indirect = [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(estimate_variances(A, Y))
for name, s, d, i in zip(net.stream_names, sigma, direct, indirect):
    print(f"{name}: true {s:.2f}  direct {d:.2f}  indirect {i:.2f}")

```

```
F1: true 1.50  direct 4.39  indirect 1.33
F2: true 2.50  direct 5.88  indirect 2.62
F3: true 2.50  direct 5.91  indirect 2.43
F4: true 1.20  direct 4.08  indirect 1.17
F5: true 1.80  direct 3.97  indirect 1.76
F6: true 1.60  direct 3.79  indirect 1.57
F7: true 0.40  direct 0.51  indirect 0.00

```

The direct estimates are several times too large for the streams whose true value moves; the indirect estimates are close to the truth for every stream.

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.8))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(sigma))
ax.bar(
    pos - 0.2,
    direct / sigma,
    0.4,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    label="direct (sample standard deviation)",
)
ax.bar(
    pos + 0.2,
    indirect / sigma,
    0.4,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="indirect (balance residuals)",
)
ax.axhline(1, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], lw=1, ls="--")
ax.set_xticks(pos, net.stream_names)
ax.set_ylabel("estimate / true σ")
ax.legend(loc="upper right")

```

![plot 02 variance estimation](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_02_variance_estimation_001.png)

```
<matplotlib.legend.Legend object at 0x7f930fde3a40>

```

**Total running time of the script:** (0 minutes 0.079 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
