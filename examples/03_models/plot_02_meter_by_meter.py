"""
Observability and redundancy, meter by meter
============================================

Which unmeasured flows can be computed and which measured flows can be checked
depends only on where the meters are, not on what they read. The example adds
flow meters to the teaching plant one at a time and classifies every stream:

* a measured stream is *redundant* if the balances and the other measurements
  determine it as well, so that its measurement can be checked and corrected,
  and *nonredundant* otherwise;
* an unmeasured stream is *observable* if the measurements determine it, and
  *unobservable* otherwise.

Both classification methods of the package are used and they agree: the
algebraic one (projection of the balances) and the graph rules of Václavek and
Mah. Two redundant meters whose errors produce the same imbalances form an
*equivalent set*: a gross error in one of them can be detected but not located.
"""

# %%
import matplotlib.pyplot as plt
import pandas as pd

from datareconciliation import classify, classify_graph, equivalent_sets
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import plot_network, use_style

use_style()

# [snippet:sequence]
net, _ = teaching_plant()
B, names = net.incidence(), net.stream_names
steps = [
    ["F1", "F4"],
    ["F1", "F4", "F6"],
    ["F1", "F4", "F6", "F2"],
    ["F1", "F4", "F6", "F2", "F3"],
]
table = {}
for meters in steps:
    c = classify(B, meters, names)
    assert c.to_dict() == classify_graph(net, meters).to_dict()
    table["+".join(meters)] = c.to_dict()
    print(
        ", ".join(meters),
        "-> equivalent sets:",
        equivalent_sets(B, meters, names),
    )
print(pd.DataFrame(table))
# [/snippet:sequence]

# %%
# The four flowsheets show the classification in colour.

fig, axs = plt.subplots(2, 2, figsize=(7.6, 4.8))
for ax, meters in zip(axs.ravel(), steps):
    c = classify(B, meters, names).to_dict()
    plot_network(net, measured=meters, classes=c, ax=ax, fontsize=7)
    ax.set_title("meters: " + ", ".join(meters), fontsize=8)
