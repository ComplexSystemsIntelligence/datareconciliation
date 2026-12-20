> The outlet concentration of the CSTR of chapter 7 is to be inferred from the feed rate q, the feed concentration CAf and the reactor temperature T, all measured online. The steady-state component balance is known,

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_01_cstr.html

# Serial and parallel hybrids: extrapolating with a balance

The outlet concentration of the CSTR of chapter 7 is to be inferred from the feed rate `q`, the feed concentration `CAf` and the reactor temperature `T`, all measured online. The steady-state component balance is known,

CA = (q/V) CAf / (q/V + k(T)),

but the rate constant `k(T)` is not. Training data cover reactor temperatures from 335 to 352 K; the model is then used at 352 to 375 K, where the reactor runs hotter after a change of catalyst load.

Four soft sensors are compared:

- a *data-driven* cubic regression on (q, CAf, T);

- *boosted trees* on the same inputs;

- a *parallel* hybrid: the balance with a textbook rate constant that is 40 % too low, plus a quadratic correction learned from its residuals;

- a *serial* hybrid: the balance with `lnk` learned as a linear function of `1/T` – the Arrhenius form – from rate constants back-calculated from the training data.

```Python
import matplotlib.pyplot as plt
import numpy as np
from sklearn.ensemble import [HistGradientBoostingRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html#sklearn.ensemble.HistGradientBoostingRegressor)
from sklearn.linear_model import [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression), [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)
from sklearn.pipeline import [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)
from sklearn.preprocessing import (
    [FunctionTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.FunctionTransformer.html#sklearn.preprocessing.FunctionTransformer),
    [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures),
    [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html#sklearn.preprocessing.StandardScaler),
)

from datareconciliation.benchmarks import [CSTR](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.CSTR.html#datareconciliation.benchmarks.CSTR)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.softsensors import (
    [ParallelHybrid](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ParallelHybrid.html#datareconciliation.softsensors.ParallelHybrid),
    [SerialHybrid](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.SerialHybrid.html#datareconciliation.softsensors.SerialHybrid),
    [regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics),
)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(160)
cstr = [CSTR](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.CSTR.html#datareconciliation.benchmarks.CSTR)()
V = cstr.V

def k_true(T):
    return cstr.k0 * [np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(-cstr.E_R / T)

def sample(n, T_lo, T_hi):
    q, CAf, T = (
        rng.uniform(80, 120, n),
        rng.uniform(0.9, 1.1, n),
        rng.uniform(T_lo, T_hi, n),
    )
    CA = q / V * CAf / (q / V + k_true(T))
    X = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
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
def balance(X, k):  # the known part: CA = (q/V) CAf / (q/V + k)
    return X[:, 0] / V * X[:, 1] / (X[:, 0] / V + k)

def rate_from_data(X, CA):  # the balance solved for k
    return X[:, 0] / V * (X[:, 1] - CA) / [np.clip](https://numpy.org/doc/stable/reference/generated/numpy.clip.html#numpy.clip)(CA, 1e-3, None)

textbook = lambda X: balance(
    X, 0.6 * k_true(X[:, 2])
)  # a first-principles model with a wrong k0
models = {
    "data-driven (cubic)": [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(
        [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html#sklearn.preprocessing.StandardScaler)(), [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)(3), [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)(1e-3)
    ),
    "boosted trees": [HistGradientBoostingRegressor](https://scikit-learn.org/stable/modules/generated/sklearn.ensemble.HistGradientBoostingRegressor.html#sklearn.ensemble.HistGradientBoostingRegressor)(random_state=0),
    "parallel hybrid": [ParallelHybrid](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ParallelHybrid.html#datareconciliation.softsensors.ParallelHybrid)(
        textbook,
        [make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(
            [StandardScaler](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.StandardScaler.html#sklearn.preprocessing.StandardScaler)(), [PolynomialFeatures](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.PolynomialFeatures.html#sklearn.preprocessing.PolynomialFeatures)(2), [Ridge](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.Ridge.html#sklearn.linear_model.Ridge)(1e-3)
        ),
    ),
    "serial hybrid": [SerialHybrid](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.SerialHybrid.html#datareconciliation.softsensors.SerialHybrid)(
        balance,
        rate_from_data,
        inputs=[2],
        estimator=[make_pipeline](https://scikit-learn.org/stable/modules/generated/sklearn.pipeline.make_pipeline.html#sklearn.pipeline.make_pipeline)(
            [FunctionTransformer](https://scikit-learn.org/stable/modules/generated/sklearn.preprocessing.FunctionTransformer.html#sklearn.preprocessing.FunctionTransformer)(lambda T: 1 / T), [LinearRegression](https://scikit-learn.org/stable/modules/generated/sklearn.linear_model.LinearRegression.html#sklearn.linear_model.LinearRegression)()
        ),
        transform=[np.log](https://numpy.org/doc/stable/reference/generated/numpy.log.html#numpy.log),
        inverse_transform=[np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp),
    ),
}
print(f"{'model':22s} {'RMSE train':>10s} {'RMSE 352-375 K':>15s}")
print(
    f"{'textbook k only':22s} "
    f"{[regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(lab_tr, textbook(X_tr))['RMSE']:10.4f} "
    f"{[regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(CA_te, textbook(X_te))['RMSE']:15.4f}"
)
for name, m in models.items():
    m.fit(X_tr, lab_tr)
    print(
        f"{name:22s} {[regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(lab_tr, m.predict(X_tr))['RMSE']:10.4f} "
        f"{[regression_metrics](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.regression_metrics.html#datareconciliation.softsensors.regression_metrics)(CA_te, m.predict(X_te))['RMSE']:15.4f}"
    )
arr = models["serial hybrid"].estimator_[-1]
print(
    f"learned Arrhenius law: k0 = {[np.exp](https://numpy.org/doc/stable/reference/generated/numpy.exp.html#numpy.exp)(arr.intercept_):.3g} 1/min, E/R = "
    f"{-arr.coef_[0]:.0f} K "
    f"(true {cstr.k0:.3g}, {cstr.E_R:.0f})"
)

```

```
model                  RMSE train  RMSE 352-375 K
textbook k only            0.1126          0.1108
data-driven (cubic)        0.0102          0.0451
boosted trees              0.0070          0.2054
parallel hybrid            0.0103          0.0082
serial hybrid              0.0105          0.0033
learned Arrhenius law: k0 = 7.03e+10 1/min, E/R = 8742 K (true 7.2e+10, 8750)

```

Predictions along a temperature sweep at nominal feed, inside and outside the training range.

```Python
T = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(330, 378, 200)
Xs = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([[np.full_like](https://numpy.org/doc/stable/reference/generated/numpy.full_like.html#numpy.full_like)(T, 100.0), [np.ones_like](https://numpy.org/doc/stable/reference/generated/numpy.ones_like.html#numpy.ones_like)(T), T])
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 3.0))
ax.axvspan(335, 352, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], alpha=0.10, lw=0)
ax.text(336, 0.05, "training range", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"])
ax.plot(T, balance(Xs, k_true(T)), color="#111827", lw=2.0, label="true")
cols = [
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"],
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"],
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["green"],
    [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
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
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 01 cstr](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_cstr_001.png)

**Total running time of the script:** (0 minutes 0.127 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
