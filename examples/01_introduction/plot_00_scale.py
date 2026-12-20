"""
A bathroom scale and a suitcase
===============================

Before a trip you weigh yourself on the bathroom scale, then the suitcase on
a hand-held luggage scale, and finally yourself holding the suitcase on the
bathroom scale again. The three readings should satisfy one obvious law: you
plus the suitcase weigh as much as you with the suitcase. They do not quite.

The example reconciles the three readings: it finds the three weights that
obey the law and are closest to the readings, each reading counted with the
precision of its scale.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import PALETTE, use_style

use_style()

# [snippet:scale]
from datareconciliation import global_test, reconcile_linear

y = np.array([72.4, 18.9, 90.1])     # you, suitcase, you + suitcase (kg)
sigma = np.array([0.3, 0.6, 0.3])    # bathroom scale, luggage scale
A = np.array([[1.0, 1.0, -1.0]])     # m_you + m_case - m_both = 0

res = reconcile_linear(A, y, sigma, names=["you", "case", "both"])
print("imbalance:", round(float(A[0] @ y), 2), "kg")
print(res.to_frame()[["measured", "reconciled", "sigma_hat"]].round(2))
print("global test:", {k: round(v, 2) if isinstance(v, float) else v
                       for k, v in global_test(res).items()})
# [/snippet:scale]

# %%
# Readings and reconciled weights with their standard deviations, one panel
# per weight so that the corrections are visible on a common scale of 3 kg.
names = ["you", "suitcase", "you + suitcase"]
fig, axes = plt.subplots(1, 3, figsize=(6.4, 2.3))
for j, ax in enumerate(axes):
    ax.errorbar(0, y[j], yerr=sigma[j], fmt="o", color=PALETTE["gray"],
                capsize=3, label="reading")
    ax.errorbar(1, res.x_hat[j], yerr=res.std_hat[j], fmt="o",
                color=PALETTE["blue"], capsize=3, label="reconciled")
    mid = 0.5 * (y[j] + res.x_hat[j])
    ax.set_ylim(mid - 1.5, mid + 1.5)
    ax.set_xlim(-0.6, 1.6)
    ax.set_xticks([0, 1], ["reading", "reconciled"])
    ax.set_title(names[j], fontsize=9)
axes[0].set_ylabel("weight (kg)")
fig.tight_layout()
plt.show()
