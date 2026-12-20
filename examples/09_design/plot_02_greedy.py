"""
Greedy placement on the steam network: forward and backward
===========================================================

Exhaustive enumeration grows as 2^n; the steam network with sixteen streams
already has 65,536 sensor sets. Greedy algorithms give good designs at a
fraction of the effort. Forward selection adds meters one at a time, always the
one that improves the design most per unit cost. Backward elimination starts
from the fully instrumented network and removes meters one at a time, always the
one whose loss hurts least. The example compares both, for the mean standard
deviation of all sixteen flows, with 300 random sets of each size.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import (
    backward_elimination,
    evaluate_sensor_set,
    greedy_placement,
)
from datareconciliation.benchmarks import steam_network
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(0)

# [snippet:greedy]
net, x = steam_network()
B, names = net.incidence(), net.stream_names
sigma = (0.025 * x).clip(lower=0.5).to_numpy()
steps = greedy_placement(B, sigma)
back = backward_elimination(B, sigma)
fwd = steps.set_index("n_sensors")["mean_sd_key"].rename("forward")
bwd = back.set_index("n_sensors")["mean_sd_key"].rename("backward")
cmp_ = fwd.to_frame().join(bwd)
print(cmp_.loc[7:].round(3).T.to_string())
seven = back.set_index("n_sensors").loc[7, "sensors"]
print("backward design with 7 meters:", [names[i] for i in seven])
# [/snippet:greedy]

rand = {}
best_random = {}
for k in range(7, 17):
    vals = []
    for _ in range(300):
        s = rng.choice(16, k, replace=False)
        ev = evaluate_sensor_set(B, s, sigma)
        if np.isfinite(ev["mean_sd_key"]):
            vals.append(ev["mean_sd_key"])
    rand[k] = vals
    best_random[k] = min(vals)
print("best random:", {k: round(v, 3) for k, v in best_random.items()})
fig, ax = plt.subplots(figsize=(6.0, 2.8))
ax.boxplot(
    [rand[k] for k in rand],
    positions=list(rand),
    widths=0.5,
    showfliers=False,
)
ok = np.isfinite(steps["mean_sd_key"])
ax.plot(
    steps["n_sensors"][ok],
    steps["mean_sd_key"][ok],
    "-o",
    color=PALETTE["orange"],
    ms=4,
    label="forward",
)
ax.plot(
    back["n_sensors"],
    back["mean_sd_key"],
    "-s",
    color=PALETTE["blue"],
    ms=4,
    label="backward",
)
ax.set_xlabel("number of meters")
ax.set_ylabel("mean σ of all flows (t/h)")
ax.legend(loc="upper right")
