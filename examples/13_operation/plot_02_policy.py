"""
Instruments first: a maintenance policy for a model in operation
================================================================

A data-driven model in operation needs maintenance decisions: when is it
retrained, and when are its inputs at fault? Reconciliation answers the second
question. The inferential purity model of chapter 11 runs for 60 days on the
teaching plant. Two things happen: on day 20 the recycle meter F6 starts reading
8 kg/h too high (an instrument fault), and on day 40 the catalyst is replaced,
which shifts the purity by 0.6 percentage points at the same recycle ratio (a
process change). The laboratory measures the purity once a day.

A policy evaluated every day combines two indicators: the share of hourly
samples in the last two days that fail the global balance test, and the mean
laboratory error of the last eight days, compared with the validation error of
the model (a bias of more than 2.5 times the validation RMSE). Balance violations call for an
instrument check, and retraining is postponed while they last, since inputs that
violate the balances are not trustworthy training data; a laboratory bias with
clean balances calls for retraining.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, PolynomialFeatures

from datareconciliation import (
    ReconcilingTransformer,
    global_test,
    reconcile_linear,
)
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.lifecycle import RetrainPolicy
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(40)

# [snippet:service]
net, _ = teaching_plant()
B = net.incidence()
sigma = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])


def hour(ratio, day):
    feed = 100 + 6 * rng.standard_normal()
    recycle, purge = ratio * feed, 0.08 * feed
    x = np.array(
        [
            feed,
            feed + recycle,
            feed + recycle,
            feed - purge,
            recycle + purge,
            recycle,
            purge,
        ]
    )
    y = x + rng.normal(0, sigma)
    if day >= 20 and day < 30:
        y[5] += 8.0  # recycle meter fault, repaired on day 30
    purity = (
        99.5
        - 6.0 * np.exp(-3.0 * (ratio - 0.5))
        - (0.6 if day >= 40 else 0.0)
    )
    return y, purity


train = [hour(rng.uniform(0.5, 1.1), 0) for _ in range(400)]
Ytr = np.array([t[0] for t in train])
lab_tr = np.array([t[1] for t in train]) + rng.normal(0, 0.1, 400)
ratio = FunctionTransformer(lambda Y: (Y[:, 5] / Y[:, 0])[:, None])
model = make_pipeline(
    ReconcilingTransformer(B, sigma),
    ratio,
    PolynomialFeatures(3),
    Ridge(1e-6),
).fit(Ytr, lab_tr)
val = [hour(rng.uniform(0.6, 1.0), 0) for _ in range(200)]
rmse_val = float(
    np.sqrt(
        np.mean(
            (
                model.predict(np.array([v[0] for v in val]))
                - np.array([v[1] for v in val])
            )
            ** 2
        )
    )
)
print("validation RMSE %.3f %%" % rmse_val)
policy = RetrainPolicy(
    max_violation_rate=0.2, max_lab_bias=2.5, min_lab_samples=8
)
log, viol, lab_err = [], [], []
for day in range(60):
    r = rng.uniform(0.6, 1.0)
    samples = [
        hour(r + 0.02 * rng.standard_normal(), day) for _ in range(24)
    ]
    viol += [
        global_test(reconcile_linear(B, y, sigma))["gross_error"]
        for y, _ in samples
    ]
    y, purity = samples[12]
    lab_err.append(purity + rng.normal(0, 0.1) - model.predict(y[None])[0])
    d = policy.evaluate(
        np.mean(viol[-48:]), np.array(lab_err[-8:]), rmse_val
    )
    log.append(
        {
            "day": day,
            "violations": np.mean(viol[-48:]),
            "lab_bias": np.mean(lab_err[-8:]),
            "action": d.action,
        }
    )
log = pd.DataFrame(log)
print(log.groupby("action")["day"].agg(["min", "max", "count"]))
# [/snippet:service]

fig, axs = plt.subplots(2, 1, figsize=(6.2, 3.6), sharex=True)
axs[0].plot(
    log["day"], 100 * log["violations"], color=PALETTE["verm"], lw=1.3
)
axs[0].axhline(20, color=PALETTE["gray"], ls="--", lw=1)
axs[0].set_ylabel("balance violations (%)")
axs[1].plot(
    log["day"], log["lab_bias"] / rmse_val, color=PALETTE["blue"], lw=1.3
)
axs[1].axhline(2.5, color=PALETTE["gray"], ls="--", lw=1)
axs[1].axhline(-2.5, color=PALETTE["gray"], ls="--", lw=1)
axs[1].set_ylabel("lab bias / RMSE")
axs[1].set_xlabel("day")
for ax in axs:
    for _, rr in log.iterrows():
        if rr["action"] != "none":
            ax.axvspan(
                rr["day"] - 0.5,
                rr["day"] + 0.5,
                color=PALETTE["orange"]
                if rr["action"] == "check_instruments"
                else PALETTE["green"],
                alpha=0.15,
                lw=0,
            )
