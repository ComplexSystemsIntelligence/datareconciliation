> The example puts the pieces of the book together on the teaching plant. The purity of the product is measured in the laboratory three times a day; a soft sensor predicts it every hour from the seven flow meters. The chain is:

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/19_deployment/plot_01_runtime.html

# A complete case: from the flowsheet to a soft sensor in operation

The example puts the pieces of the book together on the teaching plant. The purity of the product is measured in the laboratory three times a day; a soft sensor predicts it every hour from the seven flow meters. The chain is:

1. the flowsheet gives the balances (chapter 3);

2. reconciliation cleans the inputs, in training and in operation (chapters 4 and 11);

3. a model of the purity is trained on reconciled data and wrapped in split-conformal intervals (chapters 11 and 15);

4. a PCA model of the reconciled training inputs is its applicability domain (chapter 17);

5. a [`SoftSensorRuntime`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.SoftSensorRuntime.html#datareconciliation.softsensors.SoftSensorRuntime) reads the meters from a historian, writes the prediction, its interval and its validity flag back as tags, and a daily review applies the maintenance policy (chapters 13 and 18).

Thirty days are replayed from a recorded historian. On days 8 to 12 the recycle meter reads 8 kg/h high; on day 18 a new catalyst lowers the purity by 0.6 percentage points; from day 24 the plant runs at recycle ratios around 1.4, above the training range of 0.5 to 1.1.

```Python
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)
from sklearn.pipeline import [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)
from sklearn.preprocessing import [FunctionTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.FunctionTransformer.html#sklearn.preprocessing.FunctionTransformer), [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)

from datareconciliation import (
    ConformalRegressor,
    ReconcilingTransformer,
    global_test,
    reconcile_linear,
)
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.lifecycle import [RetrainPolicy](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.RetrainPolicy.html#datareconciliation.lifecycle.RetrainPolicy), [SoftSensorService](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.SoftSensorService.html#datareconciliation.lifecycle.SoftSensorService)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import (
    [ApplicabilityDomain](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ApplicabilityDomain.html#datareconciliation.softsensors.ApplicabilityDomain),
    Historian,
    [SoftSensorRuntime](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.SoftSensorRuntime.html#datareconciliation.softsensors.SoftSensorRuntime),
)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(19)

net, _ = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
A, tags = net.incidence(), list(net.streams)
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])

def flows(feed, ratio):
    rec, purge = ratio * feed, 0.08 * feed
    return [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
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

def purity(ratio, t=None):
    p = 99.5 - 6.0 * [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(-3.0 * (ratio - 0.5))
    return p if t is None else p - 0.6 * (t >= 18 * 24)
n = 800  # historical data for development
feed, ratio = 100 + 6 * rng.standard_normal(n), rng.uniform(0.5, 1.1, n)
hist = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(
    flows(feed, ratio) + rng.normal(0, sigma, (n, 7)), columns=tags
)
lab_hist = purity(ratio) + rng.normal(0, 0.1, n)
reconciler = ReconcilingTransformer(A, sigma).fit(hist)
Xr = reconciler.transform(hist.to_numpy())
model = ConformalRegressor(
    [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(
        [FunctionTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.FunctionTransformer.html#sklearn.preprocessing.FunctionTransformer)(lambda X: (X[:, 5] / X[:, 0])[:, None]),
        [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)(3),
        [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)(1e-6),
    ),
    alpha=0.1,
).fit(Xr, lab_hist)
domain = [ApplicabilityDomain](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ApplicabilityDomain.html#datareconciliation.softsensors.ApplicabilityDomain)(n_components=2, alpha=0.01).fit(Xr)
feed_v, ratio_v = (
    100 + 6 * rng.standard_normal(300),
    rng.uniform(0.5, 1.1, 300),
)  # a separate validation set
Yv = flows(feed_v, ratio_v) + rng.normal(0, sigma, (300, 7))
rmse_val = float(
    [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(
        [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
            (
                model.predict(reconciler.transform(Yv))
                - purity(ratio_v)
                - rng.normal(0, 0.1, 300)
            )
            ** 2
        )
    )
)
service = [SoftSensorService](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.SoftSensorService.html#datareconciliation.lifecycle.SoftSensorService)(
    model,
    hist,
    rmse_val,
    policy=[RetrainPolicy](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.RetrainPolicy.html#datareconciliation.lifecycle.RetrainPolicy)(max_lab_bias=2.0, min_lab_samples=5),
    reconciler=reconciler,
    balance_check=lambda y: global_test(reconcile_linear(A, y, sigma))[
        "gross_error"
    ],
)
class Recalibrated:
    """A new model version: the old model with its offset re-estimated from the laboratory."""

    def __init__(self, base, offset):
        self.base, self.offset = base, offset

    def predict(self, X):
        return self.base.predict(X) + self.offset

    def predict_interval(self, X):
        p, lo, hi = self.base.predict_interval(X)
        return p + self.offset, lo + self.offset, hi + self.offset

hours = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(30 * 24)
r_t = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(
    hours < 24 * 24,
    0.8 + 0.15 * [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)(2 * [np.pi](https://numpy.org/doc/stable/reference/constants.html#numpy.pi) * hours / 50),
    1.4 + 0.05 * [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)(hours / 7),
)
truth = flows(100 + 2 * [np.sin](https://numpy.org/doc/stable/reference/generated/numpy.sin.html#numpy.sin)(2 * [np.pi](https://numpy.org/doc/stable/reference/constants.html#numpy.pi) * hours / 37), r_t)
Y = truth + rng.normal(0, sigma, truth.shape)
Y[(hours >= 8 * 24) & (hours < 12 * 24), 5] += 8.0  # recycle meter fault
record = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(Y, columns=tags, index=hours)
true_purity = purity(r_t, hours)
lab = [pd.Series](https://pandas.pydata.org/docs/reference/api/pandas.Series.html#pandas.Series)([np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan), index=hours)
lab.iloc[::8] = true_purity[::8] + rng.normal(0, 0.1, len(hours[::8]))
historian = Historian.from_frame(record.assign(QI_lab=lab))
runtime = [SoftSensorRuntime](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.SoftSensorRuntime.html#datareconciliation.softsensors.SoftSensorRuntime)(
    service,
    historian,
    tags,
    lab_tag="QI_lab",
    name="QI101",
    validity=lambda x: domain.inside(reconciler.transform(x)),
)

decisions, last_action = , 0
for day in range(1, 31):
    historian.advance(day * 24 - 1)  # a day of data has arrived
    runtime.poll()
    hours_since = day * 24 - last_action
    if hours_since < 24:
        continue  # judge a new version on its own data
    d = service.review(window=min(48, hours_since))
    if d.action == "none":
        continue
    decisions.append((day, d.action, "; ".join(d.reasons)))
    if (
        d.action == "retrain" and "LAB_BIAS" in d.codes
    ):  # a stable code, not the wording
        f = service.frame().iloc[-48:]
        service.model = Recalibrated(
            service.model, float((f["lab"] - f["prediction"]).mean())
        )
        decisions[-1] = (day, "recalibrate", decisions[-1][2])
    last_action = day * 24
out = historian.read(
    ["QI101", "QI101.lo", "QI101.hi", "QI101.valid"], start=-1
)
for day, action, why in decisions:
    print(f"day {day:2d}: {action:17s} {why}")

```

```
day  9: check_instruments balance violations in 54% of recent samples
day 10: check_instruments balance violations in 88% of recent samples
day 11: check_instruments balance violations in 96% of recent samples
day 12: check_instruments balance violations in 92% of recent samples
day 19: retrain           interval coverage fell to 50%
day 21: recalibrate       laboratory bias of -4.36 validation RMSE; interval coverage fell to 0%
day 25: retrain           50% of recent inputs outside the training range; interval coverage fell to 67%
day 26: retrain           100% of recent inputs outside the training range
day 27: retrain           100% of recent inputs outside the training range
day 28: retrain           100% of recent inputs outside the training range
day 29: retrain           79% of recent inputs outside the training range
day 30: retrain           100% of recent inputs outside the training range

```

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(
    2,
    1,
    figsize=(6.2, 4.0),
    sharex=True,
    gridspec_kw={"height_ratios": [2.3, 1]},
)
d = hours / 24
ax[0].fill_between(
    d,
    out["QI101.lo"],
    out["QI101.hi"],
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["sky"],
    alpha=0.35,
    lw=0,
    label="90 % interval",
)
ax[0].plot(d, true_purity, color="#111827", lw=1.4, label="true purity")
ax[0].plot(
    d, out["QI101"], color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], lw=0.9, label="soft sensor"
)
ax[0].plot(
    d[lab.notna()],
    lab.dropna(),
    "o",
    ms=2.5,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"],
    label="laboratory",
)
invalid = out["QI101.valid"].to_numpy() < 0.5
ax[0].plot(
    d[invalid],
    out["QI101"][invalid],
    ".",
    ms=2.5,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"],
    label="outside domain",
)
ax[0].set_ylabel("purity (%)")
ax[0].legend(
    ncol=3, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7.5
)
viol = (
    service.frame()["violation"]
    .astype(float)
    .rolling(24, min_periods=1)
    .mean()
)
ax[1].plot(d, viol.to_numpy(), color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], lw=1.0)
ax[1].set_ylabel("balance\nviolations (24 h)")
ax[1].set_xlabel("day")
for day, action, _ in decisions:
    c = {
        "check_instruments": [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"],
        "recalibrate": [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["green"],
    }.get(action, [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"])
    for a in ax:
        a.axvline(day, color=c, lw=0.8, ls=":")
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 01 runtime](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_runtime_001.png)

**Total running time of the script:** (0 minutes 1.917 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
