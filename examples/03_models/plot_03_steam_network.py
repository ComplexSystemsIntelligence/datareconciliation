"""
Classifying a larger network: the steam system
==============================================

The steam and condensate network of the book has nine units and sixteen
streams, the size of the classical gross-error studies. Twelve streams carry a
flow meter; the turbine flows S4 and S8, the let-down flow S6 and the
condensate return S16 do not. The example classifies all streams and lists the
equivalent sets.
"""

# %%
import matplotlib.pyplot as plt

from datareconciliation import classify, equivalent_sets
from datareconciliation.benchmarks import steam_network
from datareconciliation.plotting import plot_network, use_style

use_style()

# [snippet:classify]
net, x_true = steam_network()
meters = [
    s for s in net.stream_names if s not in ("S4", "S6", "S8", "S16")
]
c = classify(net.incidence(), meters, net.stream_names)
print(c.counts())
print(
    "unobservable:",
    c.of("unobservable"),
    " nonredundant:",
    c.of("nonredundant"),
)
print(
    "equivalent sets:",
    equivalent_sets(net.incidence(), meters, net.stream_names),
)
# [/snippet:classify]

fig, ax = plt.subplots(figsize=(7.4, 3.6))
plot_network(
    net, measured=meters, classes=c.to_dict(), ax=ax, fontsize=8.5
)
