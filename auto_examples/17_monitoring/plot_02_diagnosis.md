> An alarm says that something changed; the contributions of the variables to the statistic say where to look. For Q, the contribution of a variable is its squared residual from the PCA model;

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_02_diagnosis.html

# From an alarm to a cause: contributions

An alarm says that something changed; the contributions of the variables to the statistic say where to look. For Q, the contribution of a variable is its squared residual from the PCA model; for T^2, the share of the statistic that passes through the variable.

In fault 4 of the Tennessee Eastman process the inlet temperature of the reactor cooling water steps up. The temperature controller compensates by opening the cooling-water valve, so the reactor temperature itself barely moves: the fault shows up in the cooling-water flow (XMV(10)) and, briefly, in the reactor temperature (XMEAS(9)). The example shows the two statistics and the mean contributions over the faulty period.

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import PCAMonitor
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import [load_tep](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_tep.html#datareconciliation.softsensors.load_tep)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
normal = [load_tep](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_tep.html#datareconciliation.softsensors.load_tep)(0)
monitor = PCAMonitor(n_components=9, alpha=0.01).fit(normal.to_numpy())
fault = [load_tep](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_tep.html#datareconciliation.softsensors.load_tep)(4, "test")
s = monitor.statistics(fault.to_numpy())
cq = monitor.q_contributions(fault.to_numpy())[160:].mean(0)
ct = monitor.t2_contributions(fault.to_numpy())[160:].mean(0)
top = [np.argsort](https://numpy.org/doc/stable/reference/generated/numpy.argsort.html#numpy.argsort)(cq)[::-1][:3]
print(
    "largest Q contributions:",
    ", ".join(f"{fault.columns[i]} ({cq[i] / cq.sum():.0%})" for i in top),
)
print("largest T2 contribution:", fault.columns[[np.argmax](https://numpy.org/doc/stable/reference/generated/numpy.argmax.html#numpy.argmax)(np.abs(ct))])

```

```
largest Q contributions: XMV(10) (45%), XMEAS(9) (4%), XMEAS(21) (3%)
largest T2 contribution: XMV(10)

```

```Python
fig = [plt.figure](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.figure.html#matplotlib.pyplot.figure)(figsize=(6.2, 4.2))
gs = fig.add_gridspec(2, 2, height_ratios=[1, 1.1])
a1, a2 = fig.add_subplot(gs[0, 0]), fig.add_subplot(gs[0, 1])
for a, col, lim, lab in [
    (a1, "T2", "T2_limit", r"$T^2$"),
    (a2, "Q", "Q_limit", "Q"),
]:
    a.semilogy(s[col], color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], lw=0.7)
    a.axhline(s[lim].iloc[0], color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], ls="--", lw=0.9)
    a.axvline(160, color="#111827", ls=":", lw=0.9)
    a.set_title(lab)
    a.set_xlabel("sample (3 min)")
a3 = fig.add_subplot(gs[1, :])
x = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(cq))
colors = [[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"] if i in top else [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["sky"] for i in x]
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
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![$T^2$, Q](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_02_diagnosis_001.png)

**Total running time of the script:** (0 minutes 0.262 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
