"""
Several gross errors: elimination, compensation and equivalent sets
===================================================================

Narasimhan and Jordache (1999, Examples 7-9 and 8-1 to 8-3) put three gross
errors, +5, +4 and -3 units, into the meters of streams 1, 2 and 5 of the
heat exchanger with a bypass. The example applies the two serial strategies
of the book -- serial elimination, which deletes the suspect measurement, and
serial compensation, which corrects it by the estimated bias -- and lists the
equivalency classes that explain why the third error cannot be found.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:multiple]
from datareconciliation import (equivalency_classes, serial_compensation,
                                serial_elimination)
from datareconciliation.benchmarks import heat_exchanger_bypass

net, data = heat_exchanger_bypass()
A, names = net.incidence(), net.stream_names
y = np.array([106.91, 68.45, 34.65, 64.20, 33.44, 98.88])   # Table 8-1
elim = serial_elimination(A, y, np.ones(6), names=names)
comp = serial_compensation(A, y, np.ones(6), names=names)
print("serial elimination:\n", elim.history.round(3).to_string(index=False))
print("serial compensation:\n", comp.history.round(3).to_string(index=False))
print("final estimates (compensation):", np.round(comp.result.x_hat, 2))
for cls in equivalency_classes(A, names=names):
    print("equivalent:", " ~ ".join("{" + ",".join(c) + "}" for c in cls))
# [/snippet:multiple]

# %%
# Global test statistic at each stage of the two strategies.
fig, ax = plt.subplots(figsize=(5.6, 2.5))
h1, h2 = elim.history, comp.history
st = np.arange(1, len(h1) + 1)
ax.plot(st, h1["global_statistic"], "o-", color=PALETTE["blue"],
        label="serial elimination")
ax.plot(np.arange(1, len(h2) + 1), h2["global_statistic"], "s--",
        color=PALETTE["orange"], label="serial compensation")
ax.plot(st, h1["critical"], ":", color="black", lw=1,
        label="5 % critical value")
for k, lab in enumerate(["F1 found", "F2 found", "stop"]):
    ax.annotate(lab, (st[k], h1["global_statistic"].iloc[k]),
                xytext=(6, 4), textcoords="offset points", fontsize=7)
ax.set_yscale("log")
ax.set_xticks(st, [f"stage {k}" for k in st])
ax.set_ylabel("global test statistic")
ax.legend(fontsize=7, loc="upper right")
plt.show()
