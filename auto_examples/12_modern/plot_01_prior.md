> With meters on the fresh feed and the product only (meter set (a) of chapter 3), the four flows of the recycle loop of the teaching plant are unobservable: classical reconciliation cannot estimate them at all.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/12_modern/plot_01_prior.html

# Bayesian reconciliation: what the history of the plant knows

With meters on the fresh feed and the product only (meter set (a) of chapter 3), the four flows of the recycle loop of the teaching plant are unobservable: classical reconciliation cannot estimate them at all. Yet the plant has a history. Over the past months the recycle varied between about 70 and 90 kg/h; that knowledge is a prior distribution.

Bayesian reconciliation combines the prior, the two measurements and the balances. The posterior of the loop flows is wide, as it must be, but it is a proper distribution, and the measured flows are reconciled as before. The example builds the prior from 500 historical samples (mean and covariance of the flows reconciled when a temporary recycle meter was installed) and shows prior and posterior standard deviations.

![plot 01 prior](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_prior_001.png)

```
{'F1': 'nonredundant', 'F2': 'unobservable', 'F3': 'unobservable', 'F4': 'nonredundant', 'F5': 'unobservable', 'F6': 'unobservable', 'F7': 'observable'}
F1: prior  100.24 +-  4.04   posterior   98.65 +-  0.98
F2: prior  180.31 +-  6.21   posterior  178.92 +-  5.18
F3: prior  180.31 +-  6.21   posterior  178.92 +-  5.18
F4: prior   92.21 +-  3.71   posterior   90.73 +-  0.89
F5: prior   88.10 +-  5.13   posterior   88.19 +-  5.12
F6: prior   80.07 +-  5.13   posterior   80.27 +-  5.10
F7: prior    8.03 +-  0.51   posterior    7.92 +-  0.39

<matplotlib.legend.Legend object at 0x7f93350a1070>

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import (
    [classify](https://complexsystemsintelligence.github.io/datareconciliation/api/classify.html#module-datareconciliation.classify),
    gaussian_posterior,
    reconcile_linear,
)
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(3)
net, x_true = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
B, names = net.incidence(), net.stream_names
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])
# history: a campaign with all seven meters, reconciled sample by sample
feed = 100 + 4 * rng.standard_normal(500)
recycle = 80 + 5 * rng.standard_normal(500)
purge = 0.08 * feed
H = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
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
H_rec = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [reconcile_linear(B, h + rng.normal(0, sigma), sigma).x_hat for h in H]
)
prior_mean, prior_cov = H_rec.mean(0), [np.cov](https://numpy.org/doc/stable/reference/generated/numpy.cov.html#numpy.cov)(H_rec, rowvar=False)

# today: only F1 and F4 are measured
measured = net.mask(["F1", "F4"])
print([classify](https://complexsystemsintelligence.github.io/datareconciliation/api/classify.html#module-datareconciliation.classify)(B, measured, names).to_dict())
y = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(measured, x_true.to_numpy() + rng.normal(0, sigma), [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan))
mean, cov = gaussian_posterior(
    B, y, sigma, measured, prior_mean, prior_cov
)
for nm, m0, s0, m, s in zip(
    names,
    prior_mean,
    [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.diag](https://numpy.org/doc/stable/reference/generated/numpy.diag.html#numpy.diag)(prior_cov)),
    mean,
    [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.diag](https://numpy.org/doc/stable/reference/generated/numpy.diag.html#numpy.diag)(cov)),
):
    print(
        f"{nm}: prior {m0:7.2f} +- {s0:5.2f}   posterior {m:7.2f} +- {s:5.2f}"
    )
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.6))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(7)
ax.bar(
    pos - 0.2,
    [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.diag](https://numpy.org/doc/stable/reference/generated/numpy.diag.html#numpy.diag)(prior_cov)),
    0.4,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    label="prior (history)",
)
ax.bar(
    pos + 0.2,
    [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.diag](https://numpy.org/doc/stable/reference/generated/numpy.diag.html#numpy.diag)(cov)),
    0.4,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="posterior (history + F1, F4)",
)
ax.set_xticks(pos, names)
ax.set_ylabel("σ (kg/h)")
ax.legend()

```

**Total running time of the script:** (0 minutes 0.118 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
