# 16 Hybrid soft sensors

> A data-driven soft sensor knows nothing about the process except what its training data show; outside them it guesses.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/16-hybrid-soft-sensors.html

## Chapter 16
Hybrid soft sensors

A data-driven soft sensor knows nothing about the process except what its training data show; outside them it guesses. A first-principles model knows the balances but rarely the kinetics, the efficiencies and the correlations that make it accurate. Hybrid, or semi-mechanistic, soft sensors combine the two: the balances provide the structure, data supply the parts that theory cannot. This chapter introduces the two classical structures, parallel and serial, shows on the CSTR why the serial structure extrapolates, and develops a melt-index soft sensor in which reconciled flows set the residence time of the known mixing dynamics. State estimators, the dynamic form of the same idea, close the chapter.

| Question | How do balances and data-driven models combine into a soft sensor that remains valid outside its training data? |
|---|---|
| Given | A balance model with unknown parts (rates, correlations, efficiencies); data with laboratory values of the target |
| Assumptions | The balance structure is right; the unknown parts depend on measured variables in a way that data can learn |
| Result | A hybrid model; the learned unknown parts as interpretable functions; predictions that respect the balances |
| In the package | SerialHybrid, ParallelHybrid, mixing_filter |
|  |

### 16.1 Two ways to combine knowledge and data

Hybrid modelling has a long history in process systems engineering [[92](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@psichogios1992), [93](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@thompson1994), [94](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@vonstosch2014)]. Figure [16.1] shows its two basic structures. In the parallel structure a first-principles model f(x) makes a prediction and a data-driven model g(x) learns its residual,

| q^=f(x)+g(x). | (16.1) |
|---|---|

The first-principles model carries the extrapolation; the correction is trusted only where it was trained. In the serial structure the data-driven model supplies a quantity 𝜃 that the first-principles model needs but cannot compute, and the first-principles model turns it into the prediction,

| q^=f(x,𝜃),𝜃=g(x). | (16.2) |
|---|---|

The unknown quantity is usually a rate, a kinetic constant, a transfer coefficient or an efficiency, and g often depends on few variables (a rate constant on the temperature). The difficulty of the serial structure is that 𝜃 is not measured. When f can be inverted, 𝜃=f−1(x,q) gives training targets for g from the laboratory values; otherwise the parameters of g are fitted through f, which is a nonlinear regression [[92](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@psichogios1992)].

![Figure 16.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web28x.svg)

Figure 16.1. Parallel and serial hybrid models. In the parallel structure the data-driven part corrects the prediction of the first-principles model; in the serial structure it supplies a quantity that the first-principles model needs.

Recent work adds a third flavour: physics-informed learning, in which a flexible model is fitted with the residuals of the governing equations as an extra penalty [[73](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@raissi2019)], or with linear balances imposed as hard constraints [[72](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@chen2024hpinn)]. The penalty version is a soft-constraint relative of the serial structure, in which the balances hold exactly. Bikmukhametov and Jäschke showed on virtual flow metering of oil wells that features derived from first principles make data-driven models both more accurate and easier to explain, at the price of modelling effort [[95](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@bikmukhametov2020)].

### 16.2 Extrapolation: the CSTR

The outlet concentration of the reactor of chapter [7](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-740007) is to be inferred from the feed rate q, the feed concentration CAf and the reactor temperature T, all measured online. The steady-state component balance is known,

| CA=(q∕V)CAfq∕V+k(T), | (16.3) |
|---|---|

the rate constant k(T) is not. Solving ([16.3]) for k turns every laboratory value into a measured rate constant, and the serial hybrid learns ln ⁡k as a linear function of 1∕T — the Arrhenius form, chosen from chemistry, not from the data. The training data cover reactor temperatures from 335 to 352K; the soft sensor is used from 352 to 375K.



Example 16.1 Hybrid soft sensors outside the training range

Task. Train a cubic regression, gradient-boosted trees, a parallel hybrid (balance plus learned correction) and a serial hybrid (balance with a learned Arrhenius law) on simulated laboratory values from reactor temperatures of 335–352K, and test them from 352 to 375K.

Computation.

```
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
print(f"{’model’:22s} {’RMSE train’:>10s} {’RMSE 352-375 K’:>15s}")
print(
    f"{’textbook k only’:22s} "
    f"{regression_metrics(lab_tr, textbook(X_tr))[’RMSE’]:10.4f} "
    f"{regression_metrics(CA_te, textbook(X_te))[’RMSE’]:15.4f}"
)
for name, m in models.items():
    m.fit(X_tr, lab_tr)
    print(
        f"{name:22s} {regression_metrics(lab_tr, m.predict(X_tr))[’RMSE’]:10.4f} "
        f"{regression_metrics(CA_te, m.predict(X_te))[’RMSE’]:15.4f}"
    )
arr = models["serial hybrid"].estimator_[-1]
print(
    f"learned Arrhenius law: k0 = {np.exp(arr.intercept_):.3g} 1/min, E/R = "
    f"{-arr.coef_[0]:.0f} K "
    f"(true {cstr.k0:.3g}, {cstr.E_R:.0f})"
)

```

Example 16_hybrid/plot_01_cstr:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_01_cstr.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/16_hybrid/plot_01_cstr.ipynb)

Table 16.1. Root-mean-square error of four soft sensors of the outlet concentration (mol/L), on the training data and at reactor temperatures above the training range.

| soft sensor | 335–352K | 352–375K |
|---|---|---|
| balance, textbook rate constant | 0.113 | 0.111 |
| data-driven, cubic regression | 0.010 | 0.045 |
| data-driven, boosted trees | 0.007 | 0.205 |
| parallel hybrid | 0.010 | 0.008 |
| serial hybrid | 0.011 | 0.003 |

What we see. All models but the uncorrected balance fit the training data equally well, with errors at the level of the laboratory (0.01mol∕L). Outside the training range they separate (table [16.1] and fig. [16.2]). The trees predict the last value they have seen; the cubic regression bends away; the parallel hybrid, whose balance carries the trend, keeps the error at 0.008; the serial hybrid is the most accurate, 0.003, because it has learned the right function in the right place. Its learned law, k0=7.03⋅10101∕min and E∕R=8742K, is within 2.5 and 0.1 percent of the true values: the data-driven part of a serial hybrid is often a physically meaningful quantity that can be checked against the literature and monitored over time.

![Figure 16.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/16_hybrid/plot_01_cstr_1.png)

Figure 16.2. Outlet concentration of the CSTR along a temperature sweep at nominal feed: the true balance and four soft sensors trained between 335 and 352K(shaded).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/16_hybrid/plot_01_cstr.ipynb)[Example `plot_01_cstr.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_01_cstr.html)

Lesson. Where the data end, structure decides: a hybrid whose learned part has the right form extrapolates, a purely data-driven model does not.

### 16.3 A melt-index soft sensor

The melt index (MI) is the standard quality of polyolefins: the mass of molten polymer extruded through a standard die in ten minutes. It is measured in the laboratory, a few times a shift; operators need it continuously, above all during the transitions between grades, when off-specification polymer is produced. The structure of the soft sensor used here goes back to McAuley and MacGregor’s inference of polyethylene properties [[96](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@mcauley1991)]; the group of the author has worked on melt-index soft sensors for industrial polyolefin plants, both semi-mechanistic [[97](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@feil2004)] and reconciliation-based [[71](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@farsang2015mfi)]. It has two parts.

- The polymer made at time t has an instantaneous melt index that depends on the hydrogen-to-ethylene ratio r and the temperature T of the reactor,

| ln⁡MIi=b0+b1ln⁡r+b2∕T. | (16.4) |
|---|---|

The coefficients are plant-specific and are learned from data.

- The bed is a well-mixed blend of the polymer made over the last few residence times, and the logarithm of the melt index mixes linearly, so that

| τ(t)dln⁡MIdt=ln⁡MIi−ln⁡MI,τ=W∕P, | (16.5) |
|---|---|

with the bed mass W and the discharge rate P. This part is known.

The mixing equation ([16.5]) is linear in ln ⁡MIi, and ([16.4]) is linear in its coefficients. Passing the features [1,ln ⁡r,1∕T] through the mixing filter with the current residence time therefore gives features that enter the laboratory values linearly, and the coefficients follow from ordinary least squares. The serial hybrid needs no nonlinear fitting.

The residence time needs the discharge rate, and the discharge rate of a gas-phase reactor is hard to meter: the polymer leaves in batches through a system of discharge valves, and its rate is often inferred from their cycles. Here it reads 15 percent high. The ethylene feed and the vent are metered well, and the mass balance E=P+V lets reconciliation correct the discharge rate (fig. [16.3]).



Example 16.2 A melt-index soft sensor with a reconciled residence time

Task. Reconcile the discharge rate of a simulated gas-phase polymerisation reactor, whose meter reads 15 percent high, with the balance E=P+V; fit the serial hybrid with the metered and with the reconciled residence time on 30 days with four grades, and test both on the next 30 days, which include a grade never seen in training.

Computation.

```
A = np.array([[1.0, -1.0, -1.0]])  # E - P - V = 0
sigma = np.array(
    [0.15, 1.0, 0.03]
)  # t/h: ethylene, discharge, vent meters
Y = df[["E_meas", "P_meas", "V_meas"]].to_numpy()
r = Y @ A.T  # balance residual of every sample
K = (sigma**2 * A) / (
    A @ (sigma**2 * A).T
)  # WLS gain Sigma A^T (A Sigma A^T)^-1
df["P_rec"] = (Y - r * K)[:, 1]
print(
    f"mean discharge: meter {df.P_meas.mean():.2f}, reconciled "
    f"{df.P_rec.mean():.2f}, "
    f"true {df.P.mean():.2f} t/h"
)

```

Example 16_hybrid/plot_02_melt_index:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_02_melt_index.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/16_hybrid/plot_02_melt_index.ipynb)

![Diagram](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web29x.svg)

Figure 16.3. The melt-index soft sensor: reconciled flows give the residence time of the known mixing dynamics; the instantaneous melt index is learned from the laboratory values through them.What we see. The reconciled discharge rate averages 19.45t∕h against a true 19.38 and a metered 22.28t∕h.

Computation.

```
phi = np.column_stack(
    [np.ones(len(df)), np.log(df["r_meas"].clip(0.01)), 1 / df["T_meas"]]
)
lab = df["lnMI_lab"].to_numpy()
has = ~np.isnan(lab)
pred = {}
for name, P in [
    ("hybrid, metered P", df["P_meas"]),
    ("hybrid, reconciled P", df["P_rec"]),
]:
    F = mixing_filter(
        phi, W / P.to_numpy(), dt
    )  # the known mixing dynamics
    b = (
        LinearRegression(fit_intercept=False)
        .fit(F[has & train], lab[has & train])
        .coef_
    )
    pred[name] = F @ b
    print(f"{name}: ln MI_i = {b[0]:.1f} + {b[1]:.2f} ln r {b[2]:+.0f}/T")
b = (
    LinearRegression(fit_intercept=False)
    .fit(phi[has & train], lab[has & train])
    .coef_
)
pred["static regression"] = (
    phi @ b
)  # the same features without the dynamics
pred["laboratory hold"] = pd.Series(lab, index=df.index).ffill().to_numpy()

```

Example 16_hybrid/plot_02_melt_index:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_02_melt_index.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/16_hybrid/plot_02_melt_index.ipynb)

Table 16.2. Root-mean-square error ofln ⁡MIon the 30 test days and in the first 12 hours of each grade.

| soft sensor | test period | first 12 h of a grade |
|---|---|---|
| laboratory hold (last value) | 0.155 | 0.366 |
| static regression on [1,ln ⁡r,1∕T] | 0.199 | 0.459 |
| hybrid, metered discharge rate | 0.023 | 0.050 |
| hybrid, reconciled discharge rate | 0.007 | 0.006 |

What we see. The static regression, which uses the same features without the mixing dynamics, is worse than holding the last laboratory value; during transitions it is wrong by almost 60 percent of the melt index (e0.46). The hybrid follows the transitions, including those to the new grade (fig. [16.4]). With the metered discharge rate it assumes a residence time 13 percent too short: its transitions run ahead of the true ones, its error in the first twelve hours of a grade is eight times that of the hybrid with the reconciled rate (table [16.2]), and its kinetic coefficients are distorted (b2=−8504 against −8923K with reconciled flows and −9000K in the simulation).

![Figure 16.4](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/16_hybrid/plot_02_melt_index_1.png)

Figure 16.4. The first transition to the new grade and the next change: true and laboratory melt index with four soft sensors (top) and the error of the two hybrids inln ⁡MI(bottom).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/16_hybrid/plot_02_melt_index.ipynb)[Example `plot_02_melt_index.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_02_melt_index.html)

Lesson. The learned part of a hybrid absorbs the errors of the known part; reconciliation keeps the known part right.

### 16.4 State estimators as soft sensors

When a dynamic first-principles model exists, the most complete hybrid is a state estimator: a Kalman filter, an extended Kalman filter or a moving-horizon estimator (sections [7.2](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-760007.2) and [7.3](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-770007.3)) that propagates the model between measurements and corrects it with every online and laboratory value. Unknown kinetic parameters and disturbances become states, estimated together with the quality. The estimator is a soft sensor that uses the laboratory as a measurement rather than as training data, and its covariance gives the uncertainty of every prediction. Its price is a dynamic model good enough to propagate, and tuning of the noise covariances; data-driven parts can supply what the model lacks, as in the semi-mechanistic MI estimator of Feil and co-workers, in which a neural network represents the unknown part of the model inside an extended Kalman filter [[97](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@feil2004)].

In a nutshell: Hybrid soft sensors

1.
Use the balances as the structure and learn only what they lack: in series when an unknown rate or coefficient is needed, in parallel when a known model needs a correction.

2.
Choose the form of the learned part from physics (Arrhenius in 1∕T, power laws in ratios) and check the learned values against the literature.

3.
Keep the known part right: reconcile the flows and holdups that set residence times and throughputs, otherwise the learned part absorbs their errors.

4.
With a dynamic model, a state estimator is the most complete hybrid soft sensor.

Where we go next. A soft sensor, hybrid or not, is only trustworthy where it was trained. Chapter [17](https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html#x21-14100017) gives it an applicability domain and combines process-monitoring statistics with balance statistics to tell an instrument fault from a change of the process.
