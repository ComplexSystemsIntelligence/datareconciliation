> An inferential model (a soft sensor) predicts a quality that is measured only in the laboratory from process variables that are measured online.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/11_learning/plot_02_training_data.html

# Training a data-driven model on reconciled data

An inferential model (a soft sensor) predicts a quality that is measured only in the laboratory from process variables that are measured online. Here the purity of the product of the teaching plant depends on the recycle ratio R = F6 / F1 (an illustrative relation; more recycle means more complete conversion). The ratio of two noisy flows is a noisy input, and a model trained on it learns a flattened relation and predicts poorly.

Reconciling the flows before they enter the model, in training and in operation, gives the model better inputs. The example trains the same polynomial regression on raw and on reconciled flows (a scikit-learn pipeline with `ReconcilingTransformer`) and compares the errors on a test period.

![plot 02 training data](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_02_training_data_001.png)

```
raw flows        : test RMSE 0.164 %
reconciled flows : test RMSE 0.116 %

<matplotlib.legend.Legend object at 0x7f930c82e0f0>

```

```Python
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)
from sklearn.pipeline import [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)
from sklearn.preprocessing import [FunctionTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.FunctionTransformer.html#sklearn.preprocessing.FunctionTransformer), [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)

from datareconciliation import ReconcilingTransformer
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(10)
net, _ = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
B = net.incidence()
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])

def plant(n):
    feed = 100 + 6 * rng.standard_normal(n)
    ratio = rng.uniform(0.5, 1.1, n)  # recycle / feed
    recycle = ratio * feed
    purge = 0.08 * feed
    X = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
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
    purity = 99.5 - 6.0 * [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(
        -3.0 * (ratio - 0.5)
    )  # % of B in the product (illustrative)
    return (
        X + rng.normal(0, sigma, X.shape),
        purity,
        purity + rng.normal(0, 0.1, n),
    )

Y_train, _, lab_train = plant(400)
Y_test, purity_test, _ = plant(400)
ratio = [FunctionTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.FunctionTransformer.html#sklearn.preprocessing.FunctionTransformer)(
    lambda Y: (Y[:, 5] / Y[:, 0])[:, None]
)  # R = F6 / F1
raw = [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(ratio, [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)(3), [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)(1e-6)).fit(
    Y_train, lab_train
)
rec = [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(
    ReconcilingTransformer(B, sigma),
    ratio,
    [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)(3),
    [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)(1e-6),
).fit(Y_train, lab_train)
for name, model in [("raw flows", raw), ("reconciled flows", rec)]:
    e = model.predict(Y_test) - purity_test
    print(f"{name:17s}: test RMSE {[np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(e**2)):.3f} %")
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.8))
r_true = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(0.5, 1.1, 100)
ax.plot(
    r_true,
    99.5 - 6.0 * [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(-3.0 * (r_true - 0.5)),
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"],
    lw=1.4,
    ls="--",
    label="true relation",
)
ax.scatter(
    Y_test[:, 5] / Y_test[:, 0],
    purity_test,
    s=5,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    alpha=0.5,
    label="raw ratio, true purity",
)
one = [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(100)
grid = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
    [
        100 * one,
        100 * (1 + r_true),
        100 * (1 + r_true),
        92 * one,
        100 * r_true + 8,
        100 * r_true,
        8 * one,
    ]
)  # noise-free flows at a feed of 100 kg/h
ax.plot(
    r_true,
    raw.predict(grid),
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"],
    lw=1.3,
    label="trained on raw flows",
)
ax.plot(
    r_true,
    rec.predict(grid),
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    lw=1.3,
    label="trained on reconciled flows",
)
ax.set_xlabel("recycle ratio F6 / F1")
ax.set_ylabel("product purity (%)")
ax.legend(fontsize=7)

```

**Total running time of the script:** (0 minutes 0.094 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
