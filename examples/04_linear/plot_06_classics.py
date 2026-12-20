"""
Two classical examples reproduced
=================================

Two examples of the literature, reconciled with their published data. The
first is the heat exchanger with a bypass of Narasimhan and Jordache (1999,
Table 1-1): all six flows measured with equal precision. The second is the
single unit of Ripps (1965) with four streams of known composition, as
reconciled by Crowe, Garcia Campos and Hrymak (1983, Example 1): three
component balances, measurements of very different precision, and a gross
error that the projection method finds.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:bypass]
from datareconciliation import global_test, reconcile_linear
from datareconciliation.benchmarks import heat_exchanger_bypass

net, data = heat_exchanger_bypass()
res = reconcile_linear(net.incidence(), data["measured"].to_numpy(),
                       np.ones(6), names=net.stream_names)
tab = data.assign(reconciled=res.x_hat, sd=res.std_hat).round(2)
print(tab.T.to_string())
# [/snippet:bypass]

# [snippet:ripps]
from datareconciliation import measurement_test
from datareconciliation.benchmarks import ripps_example

B, d = ripps_example()
y, s = d["measured"].to_numpy(), d["sigma"].to_numpy()
full = reconcile_linear(B, y, s, names=list(d.index))
g = global_test(full)
print(f"global test {g['statistic']:.2f} (critical {g['critical']:.2f})")
print("measurement test:", measurement_test(full)["z"].round(2).to_list())
for j in range(4):                    # delete one measurement at a time
    m = np.arange(4) != j
    r = reconcile_linear(B, y, s, measured=m, names=list(d.index))
    print(f"x{j + 1} deleted: global test "
          f"{global_test(r)['statistic']:.2f} "
          f"(critical {global_test(r)['critical']:.2f}),"
          f" estimates {np.round(r.x_hat, 4)}")
# [/snippet:ripps]

# %%
# Ripps' example: measurements, all-measured estimates, the estimates with
# x2 deleted, and Ripps' true values, relative to the true values.
r2 = reconcile_linear(B, y, s, measured=np.arange(4) != 1)
true = d["true"].to_numpy()
fig, ax = plt.subplots(figsize=(6.0, 2.5))
pos = np.arange(4)
for k, (vals, lab, col) in enumerate([
        (y, "measured", PALETTE["gray"]),
        (full.x_hat, "reconciled, all measured", PALETTE["orange"]),
        (r2.x_hat, "reconciled, x2 deleted", PALETTE["blue"])]):
    ax.bar(pos + (k - 1) * 0.26, 100 * (vals / true - 1), 0.26,
           color=col, label=lab)
ax.axhline(0, color="black", lw=0.8)
ax.set_xticks(pos, ["x1", "x2", "x3", "x4"])
ax.set_ylabel("deviation from true value (%)")
ax.legend(fontsize=7, loc="upper right")
plt.show()
