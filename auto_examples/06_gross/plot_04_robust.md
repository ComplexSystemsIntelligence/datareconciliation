> Least squares gives every residual a quadratic penalty, so a single large error dominates the solution. Robust M-estimators replace the square by a loss that grows more slowly for large residuals;

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_04_robust.html

# Non-Gaussian errors: robust reconciliation

Least squares gives every residual a quadratic penalty, so a single large error dominates the solution. Robust M-estimators replace the square by a loss that grows more slowly for large residuals; the Huber loss is quadratic near zero and linear beyond a threshold, the Cauchy and the Tukey losses grow even more slowly and practically ignore outliers. They are solved by iteratively reweighted least squares (IRLS): reconcile, down-weight the meters with large standardised adjustments, reconcile again.

The example draws the measurement errors of the steam network from a contaminated distribution: with probability 0.9 a normal error with the meter’s sigma, with probability 0.1 a normal error ten times as large. It compares the mean squared error of the reconciled flows of 300 samples for least squares and three robust estimators.

![plot 04 robust](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_04_robust_001.png)

```
12 meters {'least squares': np.float64(1.0), 'huber': np.float64(0.89), 'cauchy': np.float64(0.91), 'tukey': np.float64(0.98)}
16 meters {'least squares': np.float64(1.0), 'huber': np.float64(0.45), 'cauchy': np.float64(0.45), 'tukey': np.float64(0.52)}

Text(662.8398593750001, 0.5, 'MSE relative to least squares')

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile_linear, reconcile_robust
from datareconciliation.benchmarks import [steam_network](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.steam_network.html#datareconciliation.benchmarks.steam_network)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(17)
net, x_true = [steam_network](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.steam_network.html#datareconciliation.benchmarks.steam_network)()
B = net.incidence()
sigma = (0.025 * x_true).clip(lower=0.5).to_numpy()
x = x_true.to_numpy()
configs = {"12 meters": ("S4", "S6", "S8", "S16"), "16 meters": ()}
mse = {}
for cfg, unmeasured in configs.items():
    mask = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([s not in unmeasured for s in net.stream_names])
    rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(17)
    err = {k:  for k in ["least squares", "huber", "cauchy", "tukey"]}
    for _ in range(300):
        scale = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(rng.random(len(x)) < 0.1, 10.0, 1.0)
        y_m = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(mask, x + rng.normal(0, sigma * scale), [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan))
        err["least squares"].append(
            reconcile_linear(B, y_m, sigma, mask).x_hat - x
        )
        for est in ("huber", "cauchy", "tukey"):
            err[est].append(
                reconcile_robust(B, y_m, sigma, mask, estimator=est).x_hat
                - x
            )
    mse[cfg] = {k: [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([np.square](https://numpy.org/doc/stable/reference/generated/numpy.square.html#numpy.square)(v)) for k, v in err.items()}
    print(
        cfg,
        {
            k: round(v / mse[cfg]["least squares"], 2)
            for k, v in mse[cfg].items()
        },
    )
fig, axs = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(6.4, 2.6))
u = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-6, 6, 300)
c_h, c_c, c_t = 1.345, 2.3849, 4.685
axs[0].plot(u, u**2 / 2, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], label="least squares")
axs[0].plot(
    u,
    [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(np.abs(u) < c_h, u**2 / 2, c_h * np.abs(u) - c_h**2 / 2),
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="Huber",
)
axs[0].plot(
    u,
    c_c**2 / 2 * [np.log1p](https://numpy.org/doc/stable/reference/generated/numpy.log1p.html#numpy.log1p)((u / c_c) ** 2),
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["green"],
    label="Cauchy",
)
axs[0].plot(
    u,
    [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(
        np.abs(u) < c_t,
        c_t**2 / 6 * (1 - (1 - (u / c_t) ** 2) ** 3),
        c_t**2 / 6,
    ),
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"],
    label="Tukey",
)
axs[0].set_ylim(0, 8)
axs[0].set_xlabel("standardised residual")
axs[0].set_ylabel("loss ρ(u)")
axs[0].legend(fontsize=7)
cols = [
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["green"],
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"],
]
for k, (cfg, m) in enumerate(mse.items()):
    vals = [
        m[e] / m["least squares"]
        for e in ["least squares", "huber", "cauchy", "tukey"]
    ]
    axs[1].bar([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(4) * 0.22 + k * 1.1, vals, 0.2, color=cols)
axs[1].set_xticks([0.33, 1.43], list(mse))
axs[1].set_ylabel("MSE relative to least squares")

```

**Total running time of the script:** (0 minutes 4.917 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
