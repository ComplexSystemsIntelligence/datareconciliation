"""
Training a data-driven model on reconciled data
===============================================

An inferential model (a soft sensor) predicts a quality that is measured only
in the laboratory from process variables that are measured online. Here the
purity of the product of the teaching plant depends on the recycle ratio
R = F6 / F1 (an illustrative relation; more recycle means more complete
conversion). The ratio of two noisy flows is a noisy input, and a model trained
on it learns a flattened relation and predicts poorly.

Reconciling the flows before they enter the model, in training and in
operation, gives the model better inputs. The example trains the same
polynomial regression on raw and on reconciled flows (a scikit-learn pipeline
with :class:`~datareconciliation.ReconcilingTransformer`) and compares the
errors on a test period.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import FunctionTransformer, PolynomialFeatures

from datareconciliation import ReconcilingTransformer
from datareconciliation.benchmarks import teaching_plant
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(10)

# [snippet:data]
net, _ = teaching_plant()
B = net.incidence()
sigma = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])


def plant(n):
    feed = 100 + 6 * rng.standard_normal(n)
    ratio = rng.uniform(0.5, 1.1, n)  # recycle / feed
    recycle = ratio * feed
    purge = 0.08 * feed
    X = np.column_stack(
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
    purity = 99.5 - 6.0 * np.exp(
        -3.0 * (ratio - 0.5)
    )  # % of B in the product (illustrative)
    return (
        X + rng.normal(0, sigma, X.shape),
        purity,
        purity + rng.normal(0, 0.1, n),
    )


Y_train, _, lab_train = plant(400)
Y_test, purity_test, _ = plant(400)
ratio = FunctionTransformer(
    lambda Y: (Y[:, 5] / Y[:, 0])[:, None]
)  # R = F6 / F1
# [/snippet:data]

# [snippet:pipelines]
raw = make_pipeline(ratio, PolynomialFeatures(3), Ridge(1e-6)).fit(
    Y_train, lab_train
)
rec = make_pipeline(
    ReconcilingTransformer(B, sigma),
    ratio,
    PolynomialFeatures(3),
    Ridge(1e-6),
).fit(Y_train, lab_train)
for name, model in [("raw flows", raw), ("reconciled flows", rec)]:
    e = model.predict(Y_test) - purity_test
    print(f"{name:17s}: test RMSE {np.sqrt(np.mean(e**2)):.3f} %")
# [/snippet:pipelines]

fig, ax = plt.subplots(figsize=(6.0, 2.8))
r_true = np.linspace(0.5, 1.1, 100)
ax.plot(
    r_true,
    99.5 - 6.0 * np.exp(-3.0 * (r_true - 0.5)),
    color=PALETTE["verm"],
    lw=1.4,
    ls="--",
    label="true relation",
)
ax.scatter(
    Y_test[:, 5] / Y_test[:, 0],
    purity_test,
    s=5,
    color=PALETTE["gray"],
    alpha=0.5,
    label="raw ratio, true purity",
)
one = np.ones(100)
grid = np.column_stack(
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
    color=PALETTE["orange"],
    lw=1.3,
    label="trained on raw flows",
)
ax.plot(
    r_true,
    rec.predict(grid),
    color=PALETTE["blue"],
    lw=1.3,
    label="trained on reconciled flows",
)
ax.set_xlabel("recycle ratio F6 / F1")
ax.set_ylabel("product purity (%)")
ax.legend(fontsize=7)
