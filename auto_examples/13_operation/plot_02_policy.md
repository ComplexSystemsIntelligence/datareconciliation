> A data-driven model in operation needs maintenance decisions: when is it retrained, and when are its inputs at fault? Reconciliation answers the second question.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/13_operation/plot_02_policy.html

# Instruments first: a maintenance policy for a model in operation

A data-driven model in operation needs maintenance decisions: when is it retrained, and when are its inputs at fault? Reconciliation answers the second question. The inferential purity model of chapter 11 runs for 60 days on the teaching plant. Two things happen: on day 20 the recycle meter F6 starts reading 8 kg/h too high (an instrument fault), and on day 40 the catalyst is replaced, which shifts the purity by 0.6 percentage points at the same recycle ratio (a process change). The laboratory measures the purity once a day.

A policy evaluated every day combines two indicators: the share of hourly samples in the last two days that fail the global balance test, and the mean laboratory error of the last eight days, compared with the validation error of the model (a bias of more than 2.5 times the validation RMSE). Balance violations call for an instrument check, and retraining is postponed while they last, since inputs that violate the balances are not trustworthy training data; a laboratory bias with clean balances calls for retraining.

![plot 02 policy](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_02_policy_001.png)

```
validation RMSE 0.106 %
                   min  max  count
action
check_instruments   20   30     11
none                 0   43     33
retrain             44   59     16

```

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)
from sklearn.pipeline import [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)
from sklearn.preprocessing import [FunctionTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.FunctionTransformer.html#sklearn.preprocessing.FunctionTransformer), [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)

from datareconciliation import (
    ReconcilingTransformer,
    global_test,
    reconcile_linear,
)
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.lifecycle import [RetrainPolicy](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.RetrainPolicy.html#datareconciliation.lifecycle.RetrainPolicy)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(40)
net, _ = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
B = net.incidence()
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])

def hour(ratio, day):
    feed = 100 + 6 * rng.standard_normal()
    recycle, purge = ratio * feed, 0.08 * feed
    x = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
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
        - 6.0 * [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(-3.0 * (ratio - 0.5))
        - (0.6 if day >= 40 else 0.0)
    )
    return y, purity

train = [hour(rng.uniform(0.5, 1.1), 0) for _ in range(400)]
Ytr = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([t[0] for t in train])
lab_tr = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([t[1] for t in train]) + rng.normal(0, 0.1, 400)
ratio = [FunctionTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.FunctionTransformer.html#sklearn.preprocessing.FunctionTransformer)(lambda Y: (Y[:, 5] / Y[:, 0])[:, None])
model = [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(
    ReconcilingTransformer(B, sigma),
    ratio,
    [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)(3),
    [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)(1e-6),
).fit(Ytr, lab_tr)
val = [hour(rng.uniform(0.6, 1.0), 0) for _ in range(200)]
rmse_val = float(
    [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(
        [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
            (
                model.predict([np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([v[0] for v in val]))
                - [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([v[1] for v in val])
            )
            ** 2
        )
    )
)
print("validation RMSE %.3f %%" % rmse_val)
policy = [RetrainPolicy](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.RetrainPolicy.html#datareconciliation.lifecycle.RetrainPolicy)(
    max_violation_rate=0.2, max_lab_bias=2.5, min_lab_samples=8
)
log, viol, lab_err = , , 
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
        [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(viol[-48:]), [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(lab_err[-8:]), rmse_val
    )
    log.append(
        {
            "day": day,
            "violations": [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(viol[-48:]),
            "lab_bias": [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(lab_err[-8:]),
            "action": d.action,
        }
    )
log = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(log)
print(log.groupby("action")["day"].agg(["min", "max", "count"]))
fig, axs = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(6.2, 3.6), sharex=True)
axs[0].plot(
    log["day"], 100 * log["violations"], color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], lw=1.3
)
axs[0].axhline(20, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], ls="--", lw=1)
axs[0].set_ylabel("balance violations (%)")
axs[1].plot(
    log["day"], log["lab_bias"] / rmse_val, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], lw=1.3
)
axs[1].axhline(2.5, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], ls="--", lw=1)
axs[1].axhline(-2.5, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], ls="--", lw=1)
axs[1].set_ylabel("lab bias / RMSE")
axs[1].set_xlabel("day")
for ax in axs:
    for _, rr in log.iterrows():
        if rr["action"] != "none":
            ax.axvspan(
                rr["day"] - 0.5,
                rr["day"] + 0.5,
                color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"]
                if rr["action"] == "check_instruments"
                else [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["green"],
                alpha=0.15,
                lw=0,
            )

```

**Total running time of the script:** (0 minutes 0.595 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
