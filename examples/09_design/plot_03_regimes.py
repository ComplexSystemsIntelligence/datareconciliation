"""
Designing for several operating regimes
=======================================

A meter set that is excellent in one operating regime can be poor in another.
When the uncertainty of a meter is a percentage of its reading, the precision
of the reconciled values depends on the flows, and the flows change with the
regime. Dörgő, Haragovics and Abonyi (2019) proposed to evaluate every candidate
set in every regime and to optimise the worst case.

The teaching plant runs in two regimes: normal operation (recycle 80 kg/h,
purge 8 kg/h) and a high-recycle regime used for off-specification feed
(recycle 240 kg/h, purge 30 kg/h). All meters have a 2 percent uncertainty, and
the purge itself cannot be metered (it is a two-phase stream), so it must be
computed from three meters on the other streams. The example finds the best
three meters for the purge in each regime and for the worst case of both.
"""

# %%
import itertools

import numpy as np
import pandas as pd

from datareconciliation import evaluate_sensor_set
from datareconciliation.benchmarks import teaching_plant

# [snippet:regimes]
net, x_normal = teaching_plant()
B, names = net.incidence(), net.stream_names
x_high = pd.Series(
    {
        "F1": 100.0,
        "F2": 340.0,
        "F3": 340.0,
        "F4": 70.0,
        "F5": 270.0,
        "F6": 240.0,
        "F7": 30.0,
    }
)
assert net.is_consistent(x_high.to_numpy())
sig = {
    "normal": 0.02 * x_normal.to_numpy(),
    "high recycle": 0.02 * x_high.to_numpy(),
}
key = [names.index("F7")]
rows = []
for s in itertools.combinations(range(6), 3):  # no meter on F7 itself
    sd = {
        r: evaluate_sensor_set(B, s, sg, key=key)["max_sd_key"]
        for r, sg in sig.items()
    }
    rows.append(
        {
            "meters": ", ".join(names[i] for i in s),
            **sd,
            "worst case": max(sd.values()),
        }
    )
df = pd.DataFrame(rows)
df = df[np.isfinite(df["worst case"])]
for crit in ["normal", "high recycle", "worst case"]:
    best = df.loc[df[crit].idxmin()]
    print(
        f"best for {crit:12s}: {best['meters']:16s}  sd(F7) normal "
        f"{best['normal']:.2f}, "
        f"high recycle {best['high recycle']:.2f} kg/h"
    )
# [/snippet:regimes]
