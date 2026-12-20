> The Tennessee Eastman process (Downs and Vogel, 1993) is the standard benchmark of statistical process monitoring.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_01_tep.html

# Fault detection on the Tennessee Eastman process

The Tennessee Eastman process (Downs and Vogel, 1993) is the standard benchmark of statistical process monitoring. The data of Braatz and co-workers contain 500 samples of normal operation for training and, for each of 21 faults, a test record of 960 samples (3-min sampling) with the fault introduced after sample 160.

A PCA model with nine components is fitted to the normal data; Hotelling’s T^2 watches the variation inside the model plane, the squared prediction error Q the variation across it. The example reports, for every fault, the share of faulty samples flagged by either statistic, and the false-alarm rate on the first 160 samples and on the normal test record.

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation import PCAMonitor
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import [TEP_FAULTS](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.TEP_FAULTS.html#datareconciliation.softsensors.TEP_FAULTS), [load_tep](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_tep.html#datareconciliation.softsensors.load_tep)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
normal = [load_tep](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_tep.html#datareconciliation.softsensors.load_tep)(0)  # 500 x 52
monitor = PCAMonitor(n_components=9, alpha=0.01).fit(normal.to_numpy())
s0 = monitor.statistics([load_tep](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_tep.html#datareconciliation.softsensors.load_tep)(0, "test").to_numpy())
a0 = s0.alarm.to_numpy()
episodes = int([np.sum](https://numpy.org/doc/stable/reference/generated/numpy.sum.html#numpy.sum)(a0[1:] & ~a0[:-1]) + a0[0])
print(
    f"normal test record: false alarms T2 {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(s0.T2 > s0.T2_limit):.1%}, "
    f"Q {[np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(s0.Q > s0.Q_limit):.1%}, either {a0.mean():.1%} in "
    f"{episodes} episodes"
)

def detection_delay(alarm, onset=160, run=3):
    """Minutes from the onset to the first of ``run`` consecutive alarms (3-min samples)."""
    for k in range(onset, len(alarm) - run + 1):
        if alarm[k : k + run].all():
            return 3 * (k - onset)
    return [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)

rows = {}
for f in range(1, 22):
    s = monitor.statistics([load_tep](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.load_tep.html#datareconciliation.softsensors.load_tep)(f, "test").to_numpy())
    after = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(s)) >= 160
    t2, q, alarm = (
        (s.T2 > s.T2_limit).to_numpy(),
        (s.Q > s.Q_limit).to_numpy(),
        s.alarm.to_numpy(),
    )
    rows[f] = {
        "T2": t2[after].mean(),
        "Q": q[after].mean(),
        "either": alarm[after].mean(),
        "false alarms": alarm[~after].mean(),
        "delay (min)": detection_delay(alarm),
    }
detection = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(rows).T
print(detection.round(2))

```

```
normal test record: false alarms T2 2.1%, Q 5.2%, either 7.2% in 44 episodes
      T2     Q  either  false alarms  delay (min)
1   0.99  1.00    1.00          0.06          6.0
2   0.98  0.99    0.99          0.06         30.0
3   0.03  0.08    0.11          0.09        144.0
4   0.10  1.00    1.00          0.06          0.0
5   0.26  0.33    0.37          0.06          0.0
6   0.99  1.00    1.00          0.01          0.0
7   0.58  1.00    1.00          0.01          0.0
8   0.97  0.98    0.98          0.06         51.0
9   0.03  0.06    0.10          0.13         12.0
10  0.42  0.53    0.63          0.03        105.0
11  0.29  0.74    0.76          0.05         15.0
12  0.97  0.99    0.99          0.04          6.0
13  0.94  0.96    0.96          0.03        105.0
14  0.86  1.00    1.00          0.04          0.0
15  0.06  0.11    0.16          0.02       1722.0
16  0.24  0.47    0.56          0.17         54.0
17  0.76  0.94    0.94          0.01         72.0
18  0.89  0.91    0.91          0.07        234.0
19  0.01  0.34    0.35          0.03         81.0
20  0.33  0.58    0.63          0.03        243.0
21  0.29  0.52    0.52          0.06        762.0

```

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.2, 2.8))
x = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(1, 22)
ax.bar(
    x - 0.2, detection["T2"], 0.4, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], label=r"$T^2$"
)
ax.bar(x + 0.2, detection["Q"], 0.4, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"], label="Q")
ax.set_xticks(x)
ax.set_xlabel("fault")
ax.set_ylabel("detection rate")
ax.set_ylim(0, 1.05)
ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
for f in (3, 9, 15):
    ax.annotate(
        [TEP_FAULTS](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.TEP_FAULTS.html#datareconciliation.softsensors.TEP_FAULTS)[f].split(" (")[0],
        (f, max(detection.loc[f, ["T2", "Q"]]) + 0.03),
        fontsize=6.5,
        rotation=90,
        ha="center",
        va="bottom",
        color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    )
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 01 tep](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_tep_001.png)

**Total running time of the script:** (0 minutes 4.225 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
