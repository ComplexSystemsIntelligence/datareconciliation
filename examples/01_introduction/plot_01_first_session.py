"""
A first session: three meters around a mixer
============================================

Two feeds are mixed; three flow meters measure the two feeds and the mixed
stream. The meters read 61.2, 39.1 and 103.0 kg/h, so the mixer seems to create
2.7 kg/h out of nothing. The balance F1 + F2 = F3 is certainly true; the meters
certainly have errors. Reconciliation finds the values that satisfy the balance
and are as close to the readings as the meters' uncertainties allow, tells how
precise these values are, and tests whether the disagreement is larger than the
meters can explain.
"""

# %%
import matplotlib.pyplot as plt

from datareconciliation import FlowNetwork, global_test, reconcile
from datareconciliation.plotting import plot_reconciliation, use_style

use_style()

# [snippet:session]
net = FlowNetwork({"F1": ("ENV", "M"), "F2": ("ENV", "M"), "F3": ("M", "ENV")},
                  layout={"M": (0.0, 0.0)},
                  routes={"F1": [(-1.6, 0.4), (-0.6, 0.4), (-0.6, 0.0), (0.0, 0.0)],
                          "F2": [(-1.6, -0.4), (-0.6, -0.4), (-0.6, 0.0), (0.0, 0.0)]})
y = {"F1": 61.2, "F2": 39.1, "F3": 103.0}
sigma = {"F1": 1.0, "F2": 1.0, "F3": 1.5}
res = reconcile(net, y, sigma)
print(res.to_frame()[["measured", "sigma", "reconciled", "sigma_hat", "adjustment"]].round(2))
print(global_test(res))
# [/snippet:session]

# %%
# The reconciled values are 61.8, 39.7 and 101.6 kg/h: they close the balance
# exactly. The least precise meter, F3, is corrected most. Every reconciled value
# is more precise than its meter. The imbalance of 2.7 kg/h is 1.3 standard
# deviations of the imbalance, well within what the meters explain.

fig, ax = plt.subplots(figsize=(4.4, 2.6))
plot_reconciliation(res, ax=ax)
ax.set_ylabel("kg/h")
