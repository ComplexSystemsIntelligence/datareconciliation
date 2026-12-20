> The debutanizer data of Fortuna et al. (2007) are the most used open benchmark of soft-sensor research: seven online measurements of a refinery column and the butane (C4) content of its bottom product, measured by a gas…

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_01_debutanizer.html

# The debutanizer column: a soft-sensor problem and its delays

The debutanizer data of Fortuna et al. (2007) are the most used open benchmark of soft-sensor research: seven online measurements of a refinery column and the butane (C4) content of its bottom product, measured by a gas chromatograph that reports with a delay. The providers shifted the analyser values by eight samples so that `y[t]` belongs to the process at time `t`; at time `t` the newest available analyser value is therefore `y[t-8]`.

The example shows the record, splits it in time, and estimates on the training half how strongly and with which delay every input is related to the target. Cross-correlations are computed on differenced series, which removes the slow common trends that make every pair of process variables look correlated.

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import (
    [chronological_split](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.chronological_split.html#datareconciliation.softsensors.chronological_split),
    [cross_correlation_delay](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.cross_correlation_delay.html#datareconciliation.softsensors.cross_correlation_delay),
    [load_debutanizer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_debutanizer.html#datareconciliation.softsensors.load_debutanizer),
)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
X, y = [load_debutanizer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_debutanizer.html#datareconciliation.softsensors.load_debutanizer)()  # 2394 samples, normalised to [0, 1]
train, test = [chronological_split](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.chronological_split.html#datareconciliation.softsensors.chronological_split)(len(y), train=0.5, gap=12)
print(X.shape, f"train {len(train)}, test {len(test)} samples")
print(
    f"target: mean {y.iloc[train].mean():.3f} / {y.iloc[test].mean():.3f}, "
    f"std {y.iloc[train].std():.3f} / {y.iloc[test].std():.3f} (train / test)"
)
delays = {}  # chosen on the training half only: the test half stays untouched
for c in X:
    k, r = [cross_correlation_delay](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.cross_correlation_delay.html#datareconciliation.softsensors.cross_correlation_delay)(
        [np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)(X[c].iloc[train]), [np.diff](https://numpy.org/doc/stable/reference/generated/numpy.diff.html#numpy.diff)(y.iloc[train]), max_lag=20
    )
    delays[c] = (k, r)
    print(f"{c}: strongest correlation {r[k]:+.2f} at lag {k}")

```

```
(2394, 7) train 1197, test 1185 samples
target: mean 0.263 / 0.274, std 0.142 / 0.174 (train / test)
u1: strongest correlation -0.20 at lag 13
u2: strongest correlation -0.04 at lag 14
u3: strongest correlation -0.19 at lag 9
u4: strongest correlation +0.12 at lag 3
u5: strongest correlation -0.37 at lag 11
u6: strongest correlation -0.15 at lag 12
u7: strongest correlation -0.16 at lag 12

```

The record and the split. The test half covers a wider range of the target than the training half: a model has to extrapolate.

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(6.2, 3.6), sharex=True)
ax[0].plot(y.index, y, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], lw=0.8)
ax[0].set_ylabel("C4 content y")
ax[1].plot(
    X.index,
    X["u5"],
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["green"],
    lw=0.8,
    label="u5 tray temperature",
)
ax[1].plot(
    X.index,
    X["u3"],
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"],
    lw=0.8,
    label="u3 reflux flow",
)
ax[1].set_ylabel("inputs")
ax[1].set_xlabel("sample (15 min)")
ax[1].legend(loc="lower center", bbox_to_anchor=(0.5, 0.98), ncol=2)
for a in ax:
    a.axvspan(test[0], len(y), color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], alpha=0.10, lw=0)
ax[0].text(test[0] + 20, 0.93, "test", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"])
ax[0].text(20, 0.93, "training", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"])

```

![plot 01 debutanizer](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_debutanizer_001.png)

```
Text(20, 0.93, 'training')

```

Cross-correlation of the differenced inputs with the differenced target.

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.6))
lags = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(21)
for c, col in zip(
    X,
    [
        [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)[k]
        for k in (
            "blue",
            "verm",
            "orange",
            "sky",
            "green",
            "purple",
            "gray",
        )
    ],
):
    ax.plot(
        lags, delays[c][1], color=col, marker="o", ms=2.5, lw=1.0, label=c
    )
ax.axhline(0, color="#9CA3AF", lw=0.6)
ax.set_xlabel("lag k (samples)")
ax.set_xticks(range(0, 21, 2))
ax.set_ylabel(r"corr($\Delta u[t-k]$, $\Delta y[t]$)")
ax.legend(
    ncol=7,
    loc="lower center",
    bbox_to_anchor=(0.5, 1.0),
    handlelength=1.2,
    columnspacing=0.8,
)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 01 debutanizer](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_debutanizer_002.png)

**Total running time of the script:** (0 minutes 0.401 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
