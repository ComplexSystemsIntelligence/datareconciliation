"""
Bayesian reconciliation: what the history of the plant knows
============================================================

With meters on the fresh feed and the product only (meter set (a) of chapter
3), the four flows of the recycle loop of the teaching plant are unobservable:
classical reconciliation cannot estimate them at all. Yet the plant has a
history. Over the past months the recycle varied between about 70 and 90 kg/h;
that knowledge is a prior distribution.

Bayesian reconciliation combines the prior, the two measurements and the
balances. The posterior of the loop flows is wide, as it must be, but it is a
proper distribution, and the measured flows are reconciled as before. The
example builds the prior from 500 historical samples (mean and covariance of
the flows reconciled when a temporary recycle meter was installed) and shows
prior and posterior standard deviations.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import (
    classify,
    gaussian_posterior,
    reconcile_linear,
)
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(3)

# [snippet:prior]
net, x_true = teaching_plant()
B, names = net.incidence(), net.stream_names
sigma = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])
# history: a campaign with all seven meters, reconciled sample by sample
feed = 100 + 4 * rng.standard_normal(500)
recycle = 80 + 5 * rng.standard_normal(500)
purge = 0.08 * feed
H = np.column_stack(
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
H_rec = np.array(
    [reconcile_linear(B, h + rng.normal(0, sigma), sigma).x_hat for h in H]
)
prior_mean, prior_cov = H_rec.mean(0), np.cov(H_rec, rowvar=False)

# today: only F1 and F4 are measured
measured = net.mask(["F1", "F4"])
print(classify(B, measured, names).to_dict())
y = np.where(measured, x_true.to_numpy() + rng.normal(0, sigma), np.nan)
mean, cov = gaussian_posterior(
    B, y, sigma, measured, prior_mean, prior_cov
)
for nm, m0, s0, m, s in zip(
    names,
    prior_mean,
    np.sqrt(np.diag(prior_cov)),
    mean,
    np.sqrt(np.diag(cov)),
):
    print(
        f"{nm}: prior {m0:7.2f} +- {s0:5.2f}   posterior {m:7.2f} +- {s:5.2f}"
    )
# [/snippet:prior]

fig, ax = plt.subplots(figsize=(6.0, 2.6))
pos = np.arange(7)
ax.bar(
    pos - 0.2,
    np.sqrt(np.diag(prior_cov)),
    0.4,
    color=PALETTE["gray"],
    label="prior (history)",
)
ax.bar(
    pos + 0.2,
    np.sqrt(np.diag(cov)),
    0.4,
    color=PALETTE["blue"],
    label="posterior (history + F1, F4)",
)
ax.set_xticks(pos, names)
ax.set_ylabel("σ (kg/h)")
ax.legend()
