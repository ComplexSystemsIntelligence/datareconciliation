> Continuous adaptation (previous example) changes the model with every laboratory value.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_03_lifecycle.html

# Retraining under control: policy, registry and shadow operation

Continuous adaptation (previous example) changes the model with every laboratory value. Many plants prefer discrete, documented versions: a model is retrained when a rule says so, the new version runs in the shadow of the production model on the same inputs, and it is promoted only when the laboratory confirms that it is better. Every version has a model card in a registry, so every prediction can be traced to the model that made it.

The melt-index reactor is run for 60 days with two step changes that the online meters do not see: a new catalyst batch on day 25 lowers `lnMI` by 0.15, and a change of the comonomer supplier on day 45 raises it by 0.10. Version 1 is trained on the first 15 days. Once a day a [`RetrainPolicy`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.RetrainPolicy.html#datareconciliation.lifecycle.RetrainPolicy) reviews the laboratory errors of the last two days. When it asks for retraining, a candidate is recalibrated: its intercept is re-estimated from the laboratory values of the last day, the kinetic coefficients are kept. The candidate shadows the production model for two days and replaces it if a paired test on the new laboratory values favours it.

```Python
import tempfile

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from sklearn.linear_model import [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)

from datareconciliation.benchmarks import [simulate_polymer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_polymer.html#datareconciliation.benchmarks.simulate_polymer)
from datareconciliation.lifecycle import (
    [ModelCard](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.ModelCard.html#datareconciliation.lifecycle.ModelCard),
    [ModelRegistry](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.ModelRegistry.html#datareconciliation.lifecycle.ModelRegistry),
    [RetrainPolicy](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.RetrainPolicy.html#datareconciliation.lifecycle.RetrainPolicy),
)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import [ShadowDeployment](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ShadowDeployment.html#datareconciliation.softsensors.ShadowDeployment), [mixing_filter](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.mixing_filter.html#datareconciliation.softsensors.mixing_filter)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()

shift = lambda t: (
    [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(t > 25 * 24, -0.15, 0.0) + [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(t > 45 * 24, 0.10, 0.0)
)
df = [simulate_polymer](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_polymer.html#datareconciliation.benchmarks.simulate_polymer)(
    days=60, grade_order=[0, 1, 2, 4, 3] * 5, seed=5, shift=shift
)
F = [mixing_filter](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.mixing_filter.html#datareconciliation.softsensors.mixing_filter)(
    [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
        [
            [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(len(df)),
            [np.log](https://numpy.org/doc/stable/reference/generated/numpy.log.html#numpy.log)(df["r_meas"].clip(0.01)),
            1 / df["T_meas"],
        ]
    ),
    60.0 / df["P"].to_numpy(),
    0.1,
)
lab = df["lnMI_lab"].to_numpy()
day = df.index.to_numpy() / 24
labelled = [np.flatnonzero](https://numpy.org/doc/stable/reference/generated/numpy.flatnonzero.html#numpy.flatnonzero)(~[np.isnan](https://numpy.org/doc/stable/reference/generated/numpy.isnan.html#numpy.isnan)(lab))

registry = [ModelRegistry](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.ModelRegistry.html#datareconciliation.lifecycle.ModelRegistry)([tempfile.mkdtemp](https://docs.python.org/3/library/tempfile.html#tempfile.mkdtemp)())
policy = [RetrainPolicy](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.RetrainPolicy.html#datareconciliation.lifecycle.RetrainPolicy)(max_lab_bias=2.0, min_lab_samples=8)

def train(d0, d1, base=None):
    """A new version: full fit, or (with ``base``) recalibration of the intercept only."""
    idx = labelled[(day[labelled] >= d0) & (day[labelled] < d1)]
    model = [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)(fit_intercept=False)
    if base is None:
        model.fit(F[idx], lab[idx])
    else:
        model.coef_ = base.coef_.copy()
        model.coef_[0] = [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(
            lab[idx] - F[idx, 1:] @ base.coef_[1:]
        )  # column 0 holds the ones
        model.intercept_, model.n_features_in_ = 0.0, F.shape[1]
    rmse = float([np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)((model.predict(F[idx]) - lab[idx]) ** 2)))
    card = [ModelCard](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.lifecycle.ModelCard.html#datareconciliation.lifecycle.ModelCard)(
        name="melt-index",
        version=0,
        target="ln MI",
        inputs=["ln r", "1/T", "tau (reconciled)"],
        training_data=f"days {d0:.0f}-{d1:.0f}",
        training_period=(str(d0), str(d1)),
        metrics={"rmse_fit": rmse},
        reconciliation={"constraint": "E = P + V"},
        intended_use="melt index between laboratory samples",
        limitations="grades 0-4 only",
    )
    return model, registry.register(model, card), rmse
model, card, rmse_val = train(0, 15)
registry.promote(
    "melt-index", card.version, "production", "initial version"
)
events, shadow, shadow_end, records = , None, None, 
cand_card = None
for d in range(16, 60):
    recent = labelled[(day[labelled] >= d - 2) & (day[labelled] < d)]
    for i in labelled[
        (day[labelled] >= d - 1) & (day[labelled] < d)
    ]:  # the last day's results
        records.append(
            {
                "day": day[i],
                "error": lab[i] - model.predict(F[i : i + 1])[0],
                "version": card.version,
            }
        )
    if (
        shadow is not None and d >= shadow_end
    ):  # end of the shadow period: compare
        idx = labelled[
            (day[labelled] >= shadow_end - 2)
            & (day[labelled] < shadow_end)
        ]
        shadow.predict(F[idx], lab[idx])
        v = shadow.verdict()
        if v["promote"]:  # the policy keeps the error scale of v1;
            registry.promote(
                "melt-index",
                cand_card.version,
                "production",
                f"shadow: RMSE {v['rmse_challenger']:.3f} vs "
                f"{v['rmse_champion']:.3f}, p={v['p']:.3g}",
            )
            model, card = (
                shadow.challenger,
                cand_card,
            )  # the new error stays on its card
        events.append(
            (
                d,
                f"v{cand_card.version} {'promoted' if v['promote'] else 'rejected'}",
            )
        )
        shadow = None
        continue
    if shadow is None:
        decision = policy.evaluate(
            0.0, lab[recent] - model.predict(F[recent]), rmse_val
        )
        if decision.action == "retrain":
            cand, cand_card, _ = train(d - 1, d, base=model)
            registry.promote(
                "melt-index",
                cand_card.version,
                "shadow",
                "; ".join(decision.reasons),
            )
            shadow, shadow_end = [ShadowDeployment](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ShadowDeployment.html#datareconciliation.softsensors.ShadowDeployment)(model, cand), d + 2
            events.append((d, f"retrain: v{cand_card.version} in shadow"))
for d, e in events:
    print(f"day {d}: {e}")
print(
    registry.versions("melt-index")
    .sort_values("version")[["version", "stage", "metric_rmse_fit"]]
    .round(3)
    .to_string(index=False)
)

```

```
day 26: retrain: v2 in shadow
day 28: v2 promoted
day 47: retrain: v3 in shadow
day 49: v3 promoted
 version      stage  metric_rmse_fit
       1   archived            0.039
       2   archived            0.070
       3 production            0.036

```

```Python
rec = [pd.DataFrame](https://pandas.pydata.org/docs/reference/api/pandas.DataFrame.html#pandas.DataFrame)(records)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.2, 3.0))
versions = sorted(rec["version"].unique())
cols = [
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)[c]
    for c in ("gray", "blue", "green", "orange", "purple", "sky", "verm")
]
for v, c in zip(versions, cols):
    r = rec[rec["version"] == v]
    ax.plot(
        r["day"],
        r["error"],
        "o",
        ms=3,
        color=c,
        label=f"v{v} in production",
    )
for d, e in events:
    ax.axvline(
        d,
        color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"] if "promoted" in e else "#9CA3AF",
        lw=0.8,
        ls="-" if "promoted" in e else ":",
    )
ax.axhline(0, color="#111827", lw=0.6)
ax.set_xlabel("day")
ax.set_ylabel("laboratory - prediction (ln MI)")
ax.legend(
    ncol=4, loc="lower center", bbox_to_anchor=(0.5, 1.0), fontsize=7.5
)
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 03 lifecycle](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_03_lifecycle_001.png)

**Total running time of the script:** (0 minutes 0.168 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
