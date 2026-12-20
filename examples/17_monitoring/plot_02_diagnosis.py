"""
From an alarm to a cause: contributions
=======================================

An alarm says that something changed; the contributions of the variables to
the statistic say where to look. For Q, the contribution of a variable is its
squared residual from the PCA model; for T^2, the share of the statistic that
passes through the variable.

In fault 4 of the Tennessee Eastman process the inlet temperature of the
reactor cooling water steps up. The temperature controller compensates by
opening the cooling-water valve, so the reactor temperature itself barely
moves: the fault shows up in the cooling-water flow (XMV(10)) and,
briefly, in the reactor temperature (XMEAS(9)). The example shows the two
statistics and the mean contributions over the faulty period.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import PCAMonitor
from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.softsensors import load_tep

use_style()

# [snippet:contrib]
normal = load_tep(0)
monitor = PCAMonitor(n_components=9, alpha=0.01).fit(normal.to_numpy())
fault = load_tep(4, "test")
s = monitor.statistics(fault.to_numpy())
cq = monitor.q_contributions(fault.to_numpy())[160:].mean(0)
ct = monitor.t2_contributions(fault.to_numpy())[160:].mean(0)
top = np.argsort(cq)[::-1][:3]
print(
    "largest Q contributions:",
    ", ".join(f"{fault.columns[i]} ({cq[i] / cq.sum():.0%})" for i in top),
)
print("largest T2 contribution:", fault.columns[np.argmax(np.abs(ct))])
# [/snippet:contrib]

# %%
fig = plt.figure(figsize=(6.2, 4.2))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.1])
a1, a2 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
for a, col, lim, lab in [
    (a1, "T2", "T2_limit", r"$T^2$"),
    (a2, "Q", "Q_limit", "Q"),
]:
    a.semilogy(s[col], color=PALETTE["gray"], lw=0.7)
    a.axhline(s[lim].iloc[0], color=PALETTE["verm"], ls="--", lw=0.9)
    a.axvline(160, color="#111827", ls=":", lw=0.9)
    a.set_title(lab)
    a.set_xlabel("sample (3 min)")
a3 = fig.add_subplot(gs[1, :])
x = np.arange(len(cq))
colors = [PALETTE["verm"] if i in top else PALETTE["sky"] for i in x]
a3.bar(x, cq / cq.sum(), color=colors)
for i in top:
    a3.annotate(
        fault.columns[i],
        (i, cq[i] / cq.sum()),
        xytext=(4, 0),
        textcoords="offset points",
        fontsize=7.5,
    )
a3.set_xlabel("variable (1-41: XMEAS, 42-52: XMV)")
a3.set_ylabel("share of Q")
a3.set_xticks([0, 10, 20, 30, 40, 50], ["1", "11", "21", "31", "41", "51"])
plt.show()
