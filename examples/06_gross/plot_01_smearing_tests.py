"""
A biased meter: smearing and the statistical tests
==================================================

Least squares assumes zero-mean errors. When one meter is biased, reconciliation
does not leave the bias where it is: it spreads it over every meter that shares
a balance with the faulty one. This is called *smearing*. The statistical tests
work on the same quantities and turn the spread back into evidence.

The steam network of the book has twelve flow meters (S4, S6, S8 and S16 are
not measured) with standard deviations of 2.5 percent of the flow. The boiler
steam meter S3 reads 12 t/h too high, about four standard deviations. The
example shows the adjustments of all meters and the three classical tests:

* the global test: one chi-square statistic for all balances,
* the nodal test: one standardised residual per projected balance,
* the measurement test: one standardised adjustment per meter.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import global_test, measurement_test, reconcile
from datareconciliation.benchmarks import make_measurements, steam_network
from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:bias]
net, x_true = steam_network()
meters = [
    s for s in net.stream_names if s not in ("S4", "S6", "S8", "S16")
]
sigma = (0.025 * x_true).clip(lower=0.5)
y = make_measurements(
    x_true, sigma.to_numpy(), seed=3, bias={"S3": 12.0}
).iloc[0]
res = reconcile(net, {s: y[s] for s in meters}, sigma[meters].to_dict())
print(global_test(res))
mt = measurement_test(res)
mt.index = meters
print(mt[["adjustment", "z"]].round(2).T)
# [/snippet:bias]

# %%
# The global test rejects. The adjustments are spread over the meters around the
# boiler and the headers, but the standardised adjustment of S3 is the largest.

fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.7), sharey=True)
pos = np.arange(len(meters))
adj_sig = res.adjustment[net.mask(meters)] / sigma[meters].to_numpy()
axs[0].barh(
    pos,
    adj_sig,
    color=[
        PALETTE["verm"] if m == "S3" else PALETTE["gray"] for m in meters
    ],
)
axs[0].set_xlabel("adjustment / σ")
axs[0].set_title("smearing", loc="left")
axs[1].barh(
    pos,
    np.abs(mt["z"]),
    color=[
        PALETTE["verm"] if m == "S3" else PALETTE["blue"] for m in meters
    ],
)
axs[1].axvline(
    mt["critical"].iloc[0], color=PALETTE["gray"], ls="--", lw=1
)
axs[1].set_xlabel("|measurement test statistic|")
axs[1].set_title("measurement test", loc="left")
axs[0].set_yticks(pos, meters)
axs[0].invert_yaxis()
