"""
Observability and redundancy: the heat exchanger with a bypass
==============================================================

Narasimhan and Jordache (1999) open their book with a small flow process: a
stream is split between a heat exchanger and a bypass valve and mixed again.
Their Examples 1-2, 3-1 and 3-2 measure different subsets of the six flows and
ask which of the others can be computed and which measurements can be
checked. The example classifies the three cases of the book and reconciles
the published measurements in each.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import plot_network, use_style

use_style()

# [snippet:cases]
from datareconciliation import classify, reconcile_linear
from datareconciliation.benchmarks import heat_exchanger_bypass

net, data = heat_exchanger_bypass()
A, names = net.incidence(), net.stream_names
cases = {"case 1": ["F1", "F2", "F5", "F6"],
         "case 2": ["F1", "F2"],
         "case 3": ["F1", "F6"]}
for case, meters in cases.items():
    c = classify(A, meters, names)
    m = np.isin(names, meters)
    res = reconcile_linear(A, data["measured"].to_numpy(), np.ones(6),
                           measured=m, names=names)
    print(f"{case}: meters {' '.join(meters)}")
    print("   ", c.to_dict())
    print("    estimates:", " ".join(f"{v:.3f}" for v in res.x_hat))
# [/snippet:cases]

# %%
# The three cases, streams coloured by class.
fig, axes = plt.subplots(1, 3, figsize=(7.4, 2.0))
for ax, (case, meters) in zip(axes, cases.items()):
    c = classify(A, meters, names)
    plot_network(net, measured=meters, classes=c.to_dict(), ax=ax,
                 fontsize=7)
    ax.set_title(case + ": " + " ".join(meters), fontsize=8)
plt.show()
