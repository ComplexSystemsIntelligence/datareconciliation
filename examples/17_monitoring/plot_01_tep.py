"""
Fault detection on the Tennessee Eastman process
================================================

The Tennessee Eastman process (Downs and Vogel, 1993) is the standard
benchmark of statistical process monitoring. The data of Braatz and
co-workers contain 500 samples of normal operation for training and, for each
of 21 faults, a test record of 960 samples (3-min sampling) with the fault
introduced after sample 160.

A PCA model with nine components is fitted to the normal data; Hotelling's
T^2 watches the variation inside the model plane, the squared prediction error
Q the variation across it. The example reports, for every fault, the share of
faulty samples flagged by either statistic, and the false-alarm rate on the
first 160 samples and on the normal test record.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from datareconciliation import PCAMonitor
from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.softsensors import TEP_FAULTS, load_tep

use_style()

# [snippet:monitor]
normal = load_tep(0)  # 500 x 52
monitor = PCAMonitor(n_components=9, alpha=0.01).fit(normal.to_numpy())
s0 = monitor.statistics(load_tep(0, "test").to_numpy())
a0 = s0.alarm.to_numpy()
episodes = int(np.sum(a0[1:] & ~a0[:-1]) + a0[0])
print(
    f"normal test record: false alarms T2 {np.mean(s0.T2 > s0.T2_limit):.1%}, "
    f"Q {np.mean(s0.Q > s0.Q_limit):.1%}, either {a0.mean():.1%} in "
    f"{episodes} episodes"
)


def detection_delay(alarm, onset=160, run=3):
    """Minutes from the onset to the first of ``run`` consecutive alarms (3-min samples)."""
    for k in range(onset, len(alarm) - run + 1):
        if alarm[k : k + run].all():
            return 3 * (k - onset)
    return np.nan


rows = {}
for f in range(1, 22):
    s = monitor.statistics(load_tep(f, "test").to_numpy())
    after = np.arange(len(s)) >= 160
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
detection = pd.DataFrame(rows).T
print(detection.round(2))
# [/snippet:monitor]

# %%
fig, ax = plt.subplots(figsize=(6.2, 2.8))
x = np.arange(1, 22)
ax.bar(
    x - 0.2, detection["T2"], 0.4, color=PALETTE["blue"], label=r"$T^2$"
)
ax.bar(x + 0.2, detection["Q"], 0.4, color=PALETTE["orange"], label="Q")
ax.set_xticks(x)
ax.set_xlabel("fault")
ax.set_ylabel("detection rate")
ax.set_ylim(0, 1.05)
ax.legend(ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
for f in (3, 9, 15):
    ax.annotate(
        TEP_FAULTS[f].split(" (")[0],
        (f, max(detection.loc[f, ["T2", "Q"]]) + 0.03),
        fontsize=6.5,
        rotation=90,
        ha="center",
        va="bottom",
        color=PALETTE["gray"],
    )
plt.show()
