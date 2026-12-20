> Two examples of the literature, reconciled with their published data. The first is the heat exchanger with a bypass of Narasimhan and Jordache (1999, Table 1-1): all six flows measured with equal precision.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_06_classics.html

# Two classical examples reproduced

Two examples of the literature, reconciled with their published data. The first is the heat exchanger with a bypass of Narasimhan and Jordache (1999, Table 1-1): all six flows measured with equal precision. The second is the single unit of Ripps (1965) with four streams of known composition, as reconciled by Crowe, Garcia Campos and Hrymak (1983, Example 1): three component balances, measurements of very different precision, and a gross error that the projection method finds.

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
from datareconciliation import global_test, reconcile_linear
from datareconciliation.benchmarks import [heat_exchanger_bypass](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.heat_exchanger_bypass.html#datareconciliation.benchmarks.heat_exchanger_bypass)

net, data = [heat_exchanger_bypass](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.heat_exchanger_bypass.html#datareconciliation.benchmarks.heat_exchanger_bypass)()
res = reconcile_linear(net.incidence(), data["measured"].to_numpy(),
                       [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(6), names=net.stream_names)
tab = data.assign(reconciled=res.x_hat, sd=res.std_hat).round(2)
print(tab.T.to_string())
from datareconciliation import measurement_test
from datareconciliation.benchmarks import [ripps_example](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.ripps_example.html#datareconciliation.benchmarks.ripps_example)

B, d = [ripps_example](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.ripps_example.html#datareconciliation.benchmarks.ripps_example)()
y, s = d["measured"].to_numpy(), d["sigma"].to_numpy()
full = reconcile_linear(B, y, s, names=list(d.index))
g = global_test(full)
print(f"global test {g['statistic']:.2f} (critical {g['critical']:.2f})")
print("measurement test:", measurement_test(full)["z"].round(2).to_list())
for j in range(4):                    # delete one measurement at a time
    m = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(4) != j
    r = reconcile_linear(B, y, s, measured=m, names=list(d.index))
    print(f"x{j + 1} deleted: global test "
          f"{global_test(r)['statistic']:.2f} "
          f"(critical {global_test(r)['critical']:.2f}),"
          f" estimates {[np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(r.x_hat, 4)}")

```

```
                F1     F2     F3     F4     F5      F6
true        100.00  64.00  36.00  64.00  36.00  100.00
measured    101.91  64.45  34.65  64.20  36.44   98.88
reconciled  100.22  64.50  35.72  64.50  35.72  100.22
sd            0.58   0.58   0.58   0.58   0.58    0.58
global test 8.36 (critical 7.81)
measurement test: [1.03, -2.73, 2.63, 0.13]
x1 deleted: global test 7.30 (critical 5.99), estimates [0.1674 4.8552 1.172  3.8507]
x2 deleted: global test 0.91 (critical 5.99), estimates [0.1751 5.0767 1.2254 4.0263]
x3 deleted: global test 1.46 (critical 5.99), estimates [0.1656 4.8028 1.1593 3.8091]
x4 deleted: global test 8.34 (critical 5.99), estimates [0.1675 4.8582 1.1727 3.8531]

```

Ripps’ example: measurements, all-measured estimates, the estimates with x2 deleted, and Ripps’ true values, relative to the true values.

```Python
r2 = reconcile_linear(B, y, s, measured=[np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(4) != 1)
true = d["true"].to_numpy()
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.5))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(4)
for k, (vals, lab, col) in enumerate([
        (y, "measured", [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"]),
        (full.x_hat, "reconciled, all measured", [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"]),
        (r2.x_hat, "reconciled, x2 deleted", [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"])]):
    ax.bar(pos + (k - 1) * 0.26, 100 * (vals / true - 1), 0.26,
           color=col, label=lab)
ax.axhline(0, color="black", lw=0.8)
ax.set_xticks(pos, ["x1", "x2", "x3", "x4"])
ax.set_ylabel("deviation from true value (%)")
ax.legend(fontsize=7, loc="upper right")
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 06 classics](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_06_classics_001.png)

**Total running time of the script:** (0 minutes 0.074 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
