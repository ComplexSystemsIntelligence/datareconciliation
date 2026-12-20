"""
The full posterior of a flow near its bound
===========================================

Chapter 4 reconciled a small purge flow (true value 0.8 kg/h) that the closed
form estimated negative in a third of the samples, and put such estimates on
the bound zero by solving a quadratic program. The bounded point estimate is
biased upwards and tells nothing about its own uncertainty. The Bayesian answer
is the posterior distribution truncated to non-negative flows, sampled here by a
Gibbs sampler on the null space of the balances.

The example shows the posterior of the purge for one set of measurements, and
compares, over 100 sets, three point estimates (the closed form, the bounded
least-squares estimate and the posterior mean) and checks how often the 90 percent
posterior interval contains the true value.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import (
    gaussian_posterior,
    reconcile,
    sample_bounded_posterior,
)
from datareconciliation.benchmarks import make_measurements, teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:posterior]
net, x = teaching_plant()
x = x.copy()
x["F7"], x["F5"], x["F4"] = 0.8, 80.8, 99.2
B, names = net.incidence(), net.stream_names
meters = ["F1", "F2", "F3", "F4", "F6"]
measured = net.mask(meters)
sig = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])
Y = make_measurements(x, sig, n=100, seed=3)
est = {
    "closed form": [],
    "bounded least squares": [],
    "posterior mean": [],
}
covered = []
for k, (_, row) in enumerate(Y.iterrows()):
    y = np.where(measured, row.to_numpy(), np.nan)
    est["closed form"].append(
        reconcile(
            net, {s: row[s] for s in meters}, dict(zip(names, sig))
        ).x_hat[6]
    )
    est["bounded least squares"].append(
        reconcile(
            net,
            {s: row[s] for s in meters},
            dict(zip(names, sig)),
            bounds=(0.0, np.inf),
        ).x_hat[6]
    )
    mean, cov = gaussian_posterior(B, y, sig, measured)
    draws = sample_bounded_posterior(
        mean, cov, B, lower=0.0, n_samples=1500, burn=200, seed=k
    )
    est["posterior mean"].append(draws[:, 6].mean())
    q5, q95 = np.percentile(draws[:, 6], [5, 95])
    covered.append(q5 <= 0.8 <= q95)
    if k == 2:
        example = (
            draws[:, 6],
            est["closed form"][-1],
            est["bounded least squares"][-1],
        )
for name, v in est.items():
    print(
        f"{name:22s}: mean {np.mean(v):5.2f} (true 0.80), RMS error "
        f"{np.sqrt(np.mean((np.array(v) - 0.8) ** 2)):.2f}"
    )
print(
    "90 %% posterior intervals contain the true purge in %d of 100 sets"
    % sum(covered)
)
lo, hi = np.percentile(example[0], [5, 95])
print(
    "sample 3: closed form %.2f, bounded LS %.2f, posterior 90%% interval "
    "[%.2f, %.2f]"
    % (example[1], example[2], lo, hi)
)
# [/snippet:posterior]

fig, ax = plt.subplots(figsize=(6.0, 2.6))
ax.hist(
    example[0],
    bins=50,
    density=True,
    color=PALETTE["sky"],
    alpha=0.8,
    label="posterior samples (F7 ≥ 0)",
)
ax.axvline(example[1], color=PALETTE["gray"], lw=1.4, label="closed form")
ax.axvline(
    example[2],
    color=PALETTE["blue"],
    lw=1.4,
    ls=":",
    label="bounded least squares",
)
ax.axvline(0.8, color=PALETTE["verm"], lw=1.2, ls="--", label="true")
ax.set_xlabel("purge F7 (kg/h)")
ax.set_ylabel("density")
ax.legend(fontsize=7)
