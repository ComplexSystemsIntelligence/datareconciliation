"""
Identifying gross errors: serial elimination and its limits
===========================================================

Detection says that something is wrong; identification says what. Serial
elimination repeats three steps: find the meter with the largest measurement
test statistic, remove it (treat it as unmeasured), reconcile again, until the
global test is passed. The example runs it on three scenarios of the steam
network:

1. a bias in the boiler steam meter S3,
2. a bias in the turbine meter S5, which forms an equivalent set with S9 (two
   meters in series around turbine T2),
3. two simultaneous biases, in S3 and S12.
"""

# %%
import numpy as np
import pandas as pd

from datareconciliation import serial_elimination
from datareconciliation.benchmarks import make_measurements, steam_network

# [snippet:scenarios]
net, x_true = steam_network()
meters = [
    s for s in net.stream_names if s not in ("S4", "S6", "S8", "S16")
]
sigma = (0.025 * x_true).clip(lower=0.5)
scenarios = {
    "S3 +12": {"S3": 12.0},
    "S5 +6": {"S5": 6.0},
    "S3 +12, S12 -6": {"S3": 12.0, "S12": -6.0},
}
rows = []
for name, bias in scenarios.items():
    y = make_measurements(
        x_true, sigma.to_numpy(), seed=3, bias=bias
    ).iloc[0]
    rep = serial_elimination(
        net.incidence(),
        y.to_numpy(),
        sigma.to_numpy(),
        measured=net.mask(meters),
        names=net.stream_names,
    )
    rows.append(
        {"scenario": name, "identified": ", ".join(rep.suspects) or "-"}
    )
print(pd.DataFrame(rows).to_string(index=False))
# [/snippet:scenarios]

# %%
# In the second scenario S5 and S9 have identical measurement test statistics:
# their columns in the projected balances are parallel, so the data cannot tell
# which of the two is biased. The algorithm removes one of them (the first in
# the list) and the global test is then passed: the error is detected and
# localised to the pair, not to the meter.

# [snippet:tie]
from datareconciliation import measurement_test, reconcile  # noqa: E402

y = make_measurements(
    x_true, sigma.to_numpy(), seed=3, bias={"S5": 6.0}
).iloc[0]
mt = measurement_test(
    reconcile(net, {s: y[s] for s in meters}, sigma[meters].to_dict())
)
mt.index = meters
print(mt.loc[["S5", "S9"], ["z"]].round(3).T)
# [/snippet:tie]
