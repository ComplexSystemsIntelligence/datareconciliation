"""
A failing meter and three soft sensors
======================================

The purity soft sensor of the teaching plant reads the recycle ratio
``F6 / F1``. Between hours 80 and 140 the recycle meter F6 reads 8 kg/h too
high. Three versions of the same model run through the event:

* on the *raw* flows -- the bias goes straight into the prediction;
* on *reconciled* flows -- the balances spread the bias over the meters, so it
  is diluted, not removed;
* on flows reconciled after *serial elimination* of gross errors -- the
  suspect meter is dropped and its flow is computed from the balances.

The global test statistic, computed beside the model, marks every hour in
which the inputs contradict the balances.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, PolynomialFeatures

from datareconciliation import (
    global_test,
    reconcile_linear,
    serial_elimination,
)
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(16)

net, _ = teaching_plant()
A = net.incidence()
names = list(net.streams)
sigma = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])


def flows(feed, ratio):
    rec, purge = ratio * feed, 0.08 * feed
    return np.column_stack(
        [
            feed,
            feed + rec,
            feed + rec,
            feed - purge,
            rec + purge,
            rec,
            purge,
        ]
    )


def purity(ratio):
    return 99.5 - 6.0 * np.exp(-3.0 * (ratio - 0.5))


# the model: trained on clean, reconciled data (chapter 11)
n = 600
feed, ratio = 100 + 6 * rng.standard_normal(n), rng.uniform(0.5, 1.1, n)
X_train = np.vstack(
    [
        reconcile_linear(A, y, sigma).x_hat
        for y in flows(feed, ratio) + rng.normal(0, sigma, (n, 7))
    ]
)
model = make_pipeline(
    FunctionTransformer(lambda X: (X[:, 5] / X[:, 0])[:, None]),
    PolynomialFeatures(3),
    Ridge(1e-6),
).fit(X_train, purity(ratio) + rng.normal(0, 0.1, n))

# [snippet:event]
hours = np.arange(200)
ratio_t = 0.8 + 0.12 * np.sin(2 * np.pi * hours / 60)
truth = flows(100 + 2 * np.sin(2 * np.pi * hours / 37), ratio_t)
Y = truth + rng.normal(0, sigma, truth.shape)
fault = (hours >= 80) & (hours < 140)
Y[fault, 5] += 8.0  # recycle meter F6 reads high
pred = {"raw": [], "reconciled": [], "after serial elimination": []}
gamma, suspect = [], []
for y in Y:
    res = reconcile_linear(A, y, sigma)
    g = global_test(res)
    rep = serial_elimination(A, y, sigma, names=names)
    pred["raw"].append(model.predict(y[None])[0])
    pred["reconciled"].append(model.predict(res.x_hat[None])[0])
    pred["after serial elimination"].append(
        model.predict(rep.result.x_hat[None])[0]
    )
    gamma.append(g["statistic"])
    suspect.append(",".join(rep.suspects))
crit = g["critical"]
true_purity = purity(ratio_t)
for k, p in pred.items():
    e = np.asarray(p) - true_purity
    print(
        f"{k:25s}: RMSE {np.sqrt(np.mean(e[~fault] ** 2)):.3f} % (normal), "
        f"{np.sqrt(np.mean(e[fault] ** 2)):.3f} % (meter fault)"
    )
flag = np.asarray(gamma) > crit
print(
    f"global test: {flag[fault].mean():.0%} of fault hours flagged, "
    f"{flag[~fault].mean():.0%} of normal hours"
)
print(
    "F6 named as the suspect in",
    f"{np.mean(['F6' in s for s in np.asarray(suspect)[fault]]):.0%} of "
    f"fault hours",
)
# [/snippet:event]

# %%
fig, ax = plt.subplots(
    2,
    1,
    figsize=(6.2, 3.8),
    sharex=True,
    gridspec_kw={"height_ratios": [2.2, 1]},
)
ax[0].plot(
    hours, true_purity, color="#111827", lw=1.6, label="true purity"
)
cols = {
    "raw": PALETTE["verm"],
    "reconciled": PALETTE["orange"],
    "after serial elimination": PALETTE["blue"],
}
for k, p in pred.items():
    ax[0].plot(hours, p, color=cols[k], lw=1.0, label=k)
ax[0].set_ylabel("purity (%)")
ax[0].legend(ncol=2, loc="lower center", bbox_to_anchor=(0.5, 1.0))
ax[1].semilogy(hours, gamma, color=PALETTE["gray"], lw=0.9)
ax[1].axhline(crit, color=PALETTE["verm"], ls="--", lw=0.9)
ax[1].set_ylabel("global test")
ax[1].set_xlabel("hour")
for a in ax:
    a.axvspan(80, 140, color=PALETTE["verm"], alpha=0.07, lw=0)
plt.show()
