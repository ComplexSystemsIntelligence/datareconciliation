"""
Estimating the error variances: direct and indirect methods
===========================================================

Reconciliation weights every measurement by the inverse of its error variance,
so the variances must be known. The *direct* method takes the sample variance of
each signal during a period that looks steady. It overestimates the variance
whenever the true value moves, because it cannot tell process variation from
measurement noise. The *indirect* method of Almasy and Mah (1984) uses the
balance residuals ``r = A y`` instead: the true values satisfy the balances, so
they cancel from the residuals, and only the measurement errors remain.

The example measures all seven streams of the teaching plant for 500 samples
while the throughput and the recycle ratio vary slowly, and compares the two
estimates with the true standard deviations.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import estimate_variances
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(7)

# [snippet:data]
net, x0 = teaching_plant()
A = net.incidence()
N = 500
k = np.arange(N)
feed = 100 + 6 * np.sin(2 * np.pi * k / 250)  # fresh feed varies +-6 %
recycle = 80 + 5 * np.sin(
    2 * np.pi * k / 170 + 1.0
)  # recycle varies independently
purge = 0.08 * feed  # 8 % of the feed is purged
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
)  # F1..F7, every balance closes
sigma = np.array(
    [1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4]
)  # true standard deviations
Y = X + rng.normal(0, sigma, X.shape)
assert np.allclose(X @ A.T, 0)
# [/snippet:data]

# [snippet:estimate]
direct = Y.std(axis=0, ddof=1)
indirect = np.sqrt(estimate_variances(A, Y))
for name, s, d, i in zip(net.stream_names, sigma, direct, indirect):
    print(f"{name}: true {s:.2f}  direct {d:.2f}  indirect {i:.2f}")
# [/snippet:estimate]

# %%
# The direct estimates are several times too large for the streams whose true
# value moves; the indirect estimates are close to the truth for every stream.

fig, ax = plt.subplots(figsize=(6.0, 2.8))
pos = np.arange(len(sigma))
ax.bar(
    pos - 0.2,
    direct / sigma,
    0.4,
    color=PALETTE["gray"],
    label="direct (sample standard deviation)",
)
ax.bar(
    pos + 0.2,
    indirect / sigma,
    0.4,
    color=PALETTE["blue"],
    label="indirect (balance residuals)",
)
ax.axhline(1, color=PALETTE["verm"], lw=1, ls="--")
ax.set_xticks(pos, net.stream_names)
ax.set_ylabel("estimate / true σ")
ax.legend(loc="upper right")
