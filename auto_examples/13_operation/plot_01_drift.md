> A meter that drifts slowly is the hardest fault to see. Every single sample is consistent with the noise; the measurement test of any one reconciliation rarely exceeds its critical value.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/13_operation/plot_01_drift.html

# Catching a slow drift: monitoring the reconciliation over time

A meter that drifts slowly is the hardest fault to see. Every single sample is consistent with the noise; the measurement test of any one reconciliation rarely exceeds its critical value. Over many samples, however, the standardised adjustment of the drifting meter has a mean that moves away from zero, and a cumulative-sum (CUSUM) chart of it detects the shift long before the per-sample test does.

The teaching plant is reconciled every hour for 30 days with its five meters (F1, F2, F3, F4, F6). From day 10 the reactor-feed meter F2 drifts upwards by 0.3 kg/h per day. The example compares the per-sample measurement test with a CUSUM chart of the standardised adjustment of F2.

![plot 01 drift](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_drift_001.png)

```
per-sample test flags F2 in 10.4 % of the hours after day 10
CUSUM alarm on day 15.3, when the drift was 1.60 kg/h (0.64 sigma of the meter)

<matplotlib.legend.Legend object at 0x7f930d9d9280>

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import cusum, measurement_test, reconcile
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(30)
net, x = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
meters = ["F1", "F2", "F3", "F4", "F6"]
sig = {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6}
hours = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(30 * 24)
drift = [np.clip](https://numpy.org/doc/stable/reference/generated/numpy.clip.html#numpy.clip)(hours / 24 - 10, 0, None) * 0.3  # kg/h, from day 10
z, flagged = , 
for h, d in zip(hours, drift):
    y = {
        s: x[s] + rng.normal(0, sig[s]) + (d if s == "F2" else 0.0)
        for s in meters
    }
    mt = measurement_test(reconcile(net, y, sig))
    mt.index = meters
    z.append(mt.loc["F2", "z"])
    flagged.append(bool(mt.loc["F2", "suspect"]))
z = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(z)
chart = cusum(z, mu0=0.0, sigma=1.0, k=0.5, h=5.0)
first = hours[chart["alarm"].to_numpy()][0] / 24
print(
    "per-sample test flags F2 in %.1f %% of the hours after day 10"
    % (100 * [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(flagged)[hours >= 240]))
)
print(
    "CUSUM alarm on day %.1f, when the drift was %.2f kg/h (%.2f sigma of "
    "the meter)"
    % (first, (first - 10) * 0.3, (first - 10) * 0.3 / 2.5)
)
fig, axs = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(6.2, 3.6), sharex=True)
axs[0].plot(hours / 24, z, ".", ms=2, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"])
axs[0].axhline(0, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["ink"], lw=0.6)
axs[0].set_ylabel("measurement test z(F2)")
axs[1].plot(
    hours / 24,
    chart["c_plus"],
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    lw=1.2,
    label="CUSUM C+",
)
axs[1].axhline(
    5.0, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], ls="--", lw=1, label="limit h = 5"
)
axs[1].axvline(10, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], ls=":", lw=1)
axs[1].set_ylabel("CUSUM")
axs[1].set_xlabel("day")
axs[1].legend(loc="upper left")

```

**Total running time of the script:** (0 minutes 0.566 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
