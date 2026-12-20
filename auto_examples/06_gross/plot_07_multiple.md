> Narasimhan and Jordache (1999, Examples 7-9 and 8-1 to 8-3) put three gross errors, +5, +4 and -3 units, into the meters of streams 1, 2 and 5 of the heat exchanger with a bypass.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_07_multiple.html

# Several gross errors: elimination, compensation and equivalent sets

Narasimhan and Jordache (1999, Examples 7-9 and 8-1 to 8-3) put three gross errors, +5, +4 and -3 units, into the meters of streams 1, 2 and 5 of the heat exchanger with a bypass. The example applies the two serial strategies of the book – serial elimination, which deletes the suspect measurement, and serial compensation, which corrects it by the estimated bias – and lists the equivalency classes that explain why the third error cannot be found.

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
from datareconciliation import (equivalency_classes, serial_compensation,
                                serial_elimination)
from datareconciliation.benchmarks import [heat_exchanger_bypass](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.heat_exchanger_bypass.html#datareconciliation.benchmarks.heat_exchanger_bypass)

net, data = [heat_exchanger_bypass](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.heat_exchanger_bypass.html#datareconciliation.benchmarks.heat_exchanger_bypass)()
A, names = net.incidence(), net.stream_names
y = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([106.91, 68.45, 34.65, 64.20, 33.44, 98.88])   # Table 8-1
elim = serial_elimination(A, y, [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(6), names=names)
comp = serial_compensation(A, y, [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(6), names=names)
print("serial elimination:\n", elim.history.round(3).to_string(index=False))
print("serial compensation:\n", comp.history.round(3).to_string(index=False))
print("final estimates (compensation):", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(comp.result.x_hat, 2))
for cls in equivalency_classes(A, names=names):
    print("equivalent:", " ~ ".join("{" + ",".join(c) + "}" for c in cls))

```

```
serial elimination:
  step removed  global_statistic  critical  dof
    0                    46.254     9.488    4
    1      F1            10.873     7.815    3
    2      F2             0.893     5.991    2
serial compensation:
  stage  global_statistic  critical  dof identified  magnitude
     1            46.254     9.488    4         F1      7.285
     2            10.873     7.815    3         F2      3.746
     3             1.517     5.991    2                   NaN
final estimates (compensation): [99.  64.7 34.3 64.7 34.3 99. ]
equivalent: {F1,F2,F4} ~ {F1,F2,F6} ~ {F1,F4,F6} ~ {F2,F4,F6} ~ {F1,F2,F4,F6}
equivalent: {F1,F3,F5} ~ {F1,F3,F6} ~ {F1,F5,F6} ~ {F3,F5,F6} ~ {F1,F3,F5,F6}
equivalent: {F2,F3,F4} ~ {F2,F3,F5} ~ {F2,F4,F5} ~ {F3,F4,F5} ~ {F2,F3,F4,F5}

```

Global test statistic at each stage of the two strategies.

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(5.6, 2.5))
h1, h2 = elim.history, comp.history
st = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(1, len(h1) + 1)
ax.plot(st, h1["global_statistic"], "o-", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
        label="serial elimination")
ax.plot([np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(1, len(h2) + 1), h2["global_statistic"], "s--",
        color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"], label="serial compensation")
ax.plot(st, h1["critical"], ":", color="black", lw=1,
        label="5 % critical value")
for k, lab in enumerate(["F1 found", "F2 found", "stop"]):
    ax.annotate(lab, (st[k], h1["global_statistic"].iloc[k]),
                xytext=(6, 4), textcoords="offset points", fontsize=7)
ax.set_yscale("log")
ax.set_xticks(st, [f"stage {k}" for k in st])
ax.set_ylabel("global test statistic")
ax.legend(fontsize=7, loc="upper right")
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 07 multiple](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_07_multiple_001.png)

**Total running time of the script:** (0 minutes 0.102 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
