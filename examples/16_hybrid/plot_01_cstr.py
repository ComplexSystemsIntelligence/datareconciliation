"""
Serial and parallel hybrids: extrapolating with a balance
=========================================================

The outlet concentration of the CSTR of chapter 7 is to be inferred from the
feed rate ``q``, the feed concentration ``CAf`` and the reactor temperature
``T``, all measured online. The steady-state component balance is known,

    CA = (q/V) CAf / (q/V + k(T)),

but the rate constant ``k(T)`` is not. Training data cover reactor
temperatures from 335 to 352 K; the model is then used at 352 to 375 K, where
the reactor runs hotter after a change of catalyst load.

Four soft sensors are compared:

* a *data-driven* cubic regression on (q, CAf, T);
* *boosted trees* on the same inputs;
* a *parallel* hybrid: the balance with a textbook rate constant that is 40 %
  too low, plus a quadratic correction learned from its residuals;
* a *serial* hybrid: the balance with ``ln k`` learned as a linear function
  of ``1/T`` -- the Arrhenius form -- from rate constants back-calculated from
  the training data.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import LinearRegression, Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import (
    FunctionTransformer,
    PolynomialFeatures,
    StandardScaler,
)

from datareconciliation.benchmarks import CSTR
from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.softsensors import (
    ParallelHybrid,
    SerialHybrid,
    regression_metrics,
)

use_style()
rng = np.random.default_rng(160)
cstr = CSTR()
V = cstr.V


def k_true(T):
    return cstr.k0 * np.exp(-cstr.E_R / T)


def sample(n, T_lo, T_hi):
    q, CAf, T = (
        rng.uniform(80, 120, n),
        rng.uniform(0.9, 1.1, n),
        rng.uniform(T_lo, T_hi, n),
    )
    CA = q / V * CAf / (q / V + k_true(T))
    X = np.column_stack(
        [
            q + rng.normal(0, 0.5, n),
            CAf + rng.normal(0, 0.005, n),
            T + rng.normal(0, 0.2, n),
        ]
    )
    return (
        X,
        CA,
        CA + rng.normal(0, 0.01, n),
    )  # inputs, true CA, laboratory CA


X_tr, _, lab_tr = sample(300, 335, 352)
X_te, CA_te, _ = sample(300, 352, 375)


# [snippet:hybrids]
def balance(X, k):  # the known part: CA = (q/V) CAf / (q/V + k)
    return X[:, 0] / V * X[:, 1] / (X[:, 0] / V + k)


def rate_from_data(X, CA):  # the balance solved for k
    return X[:, 0] / V * (X[:, 1] - CA) / np.clip(CA, 1e-3, None)


textbook = lambda X: balance(
    X, 0.6 * k_true(X[:, 2])
)  # a first-principles model with a wrong k0
models = {
    "data-driven (cubic)": make_pipeline(
        StandardScaler(), PolynomialFeatures(3), Ridge(1e-3)
    ),
    "boosted trees": HistGradientBoostingRegressor(random_state=0),
    "parallel hybrid": ParallelHybrid(
        textbook,
        make_pipeline(
            StandardScaler(), PolynomialFeatures(2), Ridge(1e-3)
        ),
    ),
    "serial hybrid": SerialHybrid(
        balance,
        rate_from_data,
        inputs=[2],
        estimator=make_pipeline(
            FunctionTransformer(lambda T: 1 / T), LinearRegression()
        ),
        transform=np.log,
        inverse_transform=np.exp,
    ),
}
print(f"{'model':22s} {'RMSE train':>10s} {'RMSE 352-375 K':>15s}")
print(
    f"{'textbook k only':22s} "
    f"{regression_metrics(lab_tr, textbook(X_tr))['RMSE']:10.4f} "
    f"{regression_metrics(CA_te, textbook(X_te))['RMSE']:15.4f}"
)
for name, m in models.items():
    m.fit(X_tr, lab_tr)
    print(
        f"{name:22s} {regression_metrics(lab_tr, m.predict(X_tr))['RMSE']:10.4f} "
        f"{regression_metrics(CA_te, m.predict(X_te))['RMSE']:15.4f}"
    )
arr = models["serial hybrid"].estimator_[-1]
print(
    f"learned Arrhenius law: k0 = {np.exp(arr.intercept_):.3g} 1/min, E/R = "
    f"{-arr.coef_[0]:.0f} K "
    f"(true {cstr.k0:.3g}, {cstr.E_R:.0f})"
)
# [/snippet:hybrids]

# %%
# Predictions along a temperature sweep at nominal feed, inside and outside
# the training range.
T = np.linspace(330, 378, 200)
Xs = np.column_stack([np.full_like(T, 100.0), np.ones_like(T), T])
fig, ax = plt.subplots(figsize=(6.0, 3.0))
ax.axvspan(335, 352, color=PALETTE["gray"], alpha=0.10, lw=0)
ax.text(336, 0.05, "training range", color=PALETTE["gray"])
ax.plot(T, balance(Xs, k_true(T)), color="#111827", lw=2.0, label="true")
cols = [
    PALETTE["orange"],
    PALETTE["verm"],
    PALETTE["green"],
    PALETTE["blue"],
]
for (name, m), c in zip(models.items(), cols):
    ax.plot(
        T,
        m.predict(Xs),
        color=c,
        lw=1.2,
        ls="--" if "hybrid" not in name else "-",
        label=name,
    )
ax.set_ylim(-0.05, 0.9)
ax.set_xlabel("reactor temperature T (K)")
ax.set_ylabel("outlet concentration CA (mol/L)")
ax.legend(loc="upper right")
plt.show()
