"""
How large must a gross error be to be found?
============================================

The power of the tests depends on the size of the bias relative to the
uncertainty of the meter and on how strongly the meter is checked by the rest of
the network. The example simulates 400 measurement sets for every bias size and
counts how often the global test detects a gross error and how often the
measurement test points to the right meter, for three meters of the steam
network: the boiler steam S3, the LP user S14 and the let-down outlet S10,
which is nonredundant.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import power_simulation
from datareconciliation.benchmarks import steam_network
from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:power]
net, x_true = steam_network()
meters = [
    s for s in net.stream_names if s not in ("S4", "S6", "S8", "S16")
]
sigma = (0.025 * x_true).clip(lower=0.5).to_numpy()
mask = net.mask(meters)
sizes = np.arange(0, 8.5, 1.0)  # bias in units of the meter's sigma
curves = {}
for s in ["S3", "S14", "S10"]:
    j = net.stream_names.index(s)
    out = [
        power_simulation(
            net.incidence(),
            x_true.to_numpy(),
            sigma,
            mask,
            j,
            k * sigma[j],
            n=400,
            seed=1,
        )
        for k in sizes
    ]
    curves[s] = (
        np.array([o["power_global"] for o in out]),
        np.array([o["correct_identification"] for o in out]),
    )
    print(
        s,
        "detected at 4 sigma: %.2f, identified: %.2f"
        % (curves[s][0][4], curves[s][1][4]),
    )
# [/snippet:power]

fig, axs = plt.subplots(1, 2, figsize=(6.4, 2.7), sharey=True)
for (s, (det, ide)), c in zip(
    curves.items(), [PALETTE["blue"], PALETTE["green"], PALETTE["verm"]]
):
    axs[0].plot(sizes, det, "-o", ms=3, color=c, label=s)
    axs[1].plot(sizes, ide, "-o", ms=3, color=c, label=s)
axs[0].set_title("detected (global test)", loc="left")
axs[1].set_title("identified (measurement test)", loc="left")
for ax in axs:
    ax.set_xlabel("bias / σ of the meter")
axs[0].set_ylabel("share of 400 simulations")
axs[0].legend()
