# 15 Reconciliation before and beside the soft sensor

> The previous chapter treated the inputs of a soft sensor as given. They are measurements, with random errors, biases and occasional failures, and every one of these reaches the prediction.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html

## Chapter 15
Reconciliation before and beside the soft sensor

The previous chapter treated the inputs of a soft sensor as given. They are measurements, with random errors, biases and occasional failures, and every one of these reaches the prediction. This chapter places reconciliation in front of the model and beside it. In front, it cleans the inputs and reduces their uncertainty; the law of propagation of uncertainty tells by how much the prediction gains. Beside the model, the balance statistics say whether the inputs can be trusted at all, and serial elimination keeps a soft sensor running through the failure of one of its meters. The running example is the purity soft sensor of the teaching plant, introduced in section [11.3](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10700011.3).

| Question | What does reconciliation of the inputs do for the prediction of a soft sensor, and how is it used in operation? |
|---|---|
| Given | A soft sensor whose inputs are linked by balances; the measurement covariance of its inputs |
| Assumptions | Input errors are random with known covariance, except for occasional gross errors |
| Result | The uncertainty of each prediction caused by its inputs; predictions that survive a failed meter; a flag for predictions made from inconsistent inputs |
| In the package | ReconcilingTransformer, propagate, ConformalRegressor, serial_elimination, global_test |
|  |

### 15.1 Three services of reconciliation

Figure [15.1] shows what a reconciliation layer offers a soft sensor. It replaces the raw measurements y by the reconciled values x^, which satisfy the balances and have a smaller covariance Σ^; it computes the global test statistic and the standardised adjustments of every sample; and, when the test fails, it identifies the suspect meters and recomputes the reconciled values without them. The model receives the first; the second and third decide what its prediction is worth.

![Figure 15.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web27x.svg)

Figure 15.1. Reconciliation in front of and beside a soft sensor: the reconciled values and their covariance feed the model, the test statistics and the identified suspects decide whether its prediction is valid.

The same reconciliation must be used in training and in operation. A model trained on reconciled data and fed with raw data in operation, or the reverse, sees inputs with a different error structure and is biased in ways no validation detects. In scikit-learn the reconciler is the first step of the pipeline (section [11.3](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10700011.3)), so that the two cannot drift apart. Farsang and co-workers used reconciliation in this way, with constraints estimated by PCA where no balance model existed, in the development of a melt-index soft sensor of an industrial polymerisation plant [[71](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@farsang2015mfi)].

### 15.2 How input uncertainty reaches the prediction

A prediction q^=f(x) computed from inputs with error covariance Σx inherits an uncertainty from them. To first order, by the law of propagation of uncertainty of the GUM [[17](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@gum2008)],

| u2(q^)≈JΣxJT,J=∂f∂x\|x, | (15.1) |
|---|---|

and the contribution of input j to the variance is Jj(ΣxJT)j. With raw inputs Σx=Σ, the measurement covariance; with reconciled inputs Σx=Σ^, the posterior covariance of reconciliation ([4.4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-38003r4)), which is never larger. For a nonlinear model the linearisation is checked by Monte Carlo: inputs are sampled from N(x,Σx) and the spread of the predictions is computed. propagate does both.



Example 15.1 Uncertainty of the purity prediction

Task. Propagate the uncertainty of the input flows into the prediction of the purity model of example [11.2](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-107001r2), with raw and with reconciled flows, linearised and by Monte Carlo, and split the variance into the contributions of the inputs.

Computation.

```
S_raw = np.diag(sigma**2)
grid = np.linspace(0.5, 1.1, 13)
u = {"raw": , "reconciled": , "raw MC": , "reconciled MC": }
for r0 in grid:
    x0 = flows(np.array([100.0]), np.array([r0]))[0]
    post = reconcile_linear(A, x0, sigma)  # posterior covariance at x0
    S_rec = post.cov_hat
    a = propagate(
        raw.predict, x0, S_raw, n_mc=4000
    )  # f(y) with raw inputs
    b = propagate(
        raw.predict, x0, S_rec, n_mc=4000
    )  # f(x_hat): same model, reconciled inputs
    u["raw"].append(a["u_lin"])
    u["raw MC"].append(a["u_mc"])
    u["reconciled"].append(b["u_lin"])
    u["reconciled MC"].append(b["u_mc"])
x_mid = flows(np.array([100.0]), np.array([0.8]))[0]
share = propagate(raw.predict, x_mid, S_raw)
print(
    f"at R = 0.8: u_raw = {share[’u_lin’]:.3f} %, shares F1 "
    f"{share[’share_0’]:.0%}, F6 {share[’share_5’]:.0%}"
)
print(
    f"           u_reconciled = {u[’reconciled’][6]:.3f} %  (ratio "
    f"{u[’raw’][6] / u[’reconciled’][6]:.1f})"
)

```

Example 15_beside/plot_01_uncertainty:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/15_beside/plot_01_uncertainty.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/15_beside/plot_01_uncertainty.ipynb)

What we see. The purity model depends on the recycle ratio R=F6∕F1. With raw meters, its prediction at R=0.8 has a standard uncertainty of 0.153 percentage points, of which 64 percent comes from the recycle meter F6 and 36 percent from the feed meter F1. With reconciled flows the uncertainty falls to 0.109 points, by a factor of 1.4 (fig. [15.2]). The factor is set by the redundancy of the two meters: the balances around the mixer, the reactor and the splitter give F1 and F6 independent second estimates from the other five meters. The Monte Carlo points lie on the linearised curves; the model is smooth enough for ([15.1]).

![Figure 15.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/15_beside/plot_01_uncertainty_1.png)

Figure 15.2. Standard uncertainty of the predicted purity caused by the errors of the flow meters, as a function of the recycle ratio, with raw and with reconciled flows: linearised propagation (lines) and Monte Carlo with 4000 samples (circles).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/15_beside/plot_01_uncertainty.ipynb)[Example `plot_01_uncertainty.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/15_beside/plot_01_uncertainty.html)

Lesson. Reconciliation reduces the uncertainty of a prediction by as much as the redundancy around its key inputs allows, before the model is even touched.

The uncertainty propagated from the inputs is only part of the error of a prediction; the model itself is an approximation, and the laboratory values it was fitted to have errors of their own. Split-conformal prediction gives an interval for the total error without assumptions on its distribution: a part of the training data is held out, and the half-width of the interval is an empirical quantile of the absolute errors on it [[91](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@lei2018)]. Under exchangeability the coverage is at least the nominal level.



Example 15.2 Conformal intervals for the total error

Task. Wrap the purity model, trained on raw and on reconciled flows, in split-conformal 90-percent intervals, and check their coverage on new simulated data.

Computation.

```
for name, model in [("raw", raw), ("reconciled", rec)]:
    cp = ConformalRegressor(model, alpha=0.1, calibration_size=0.3).fit(
        Y[:600], lab[:600]
    )
    p, lo, hi = cp.predict_interval(Y[600:])
    cover = np.mean((lab[600:] >= lo) & (lab[600:] <= hi))
    print(
        f"{name:10s}: 90 % interval half-width {cp.q_:.3f} %, coverage on "
        f"new data {cover:.0%}"
    )

```

Example 15_beside/plot_01_uncertainty:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/15_beside/plot_01_uncertainty.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/15_beside/plot_01_uncertainty.ipynb)

What we see. The 90 percent intervals of the purity model are ±0.354 points with raw flows and ±0.305 with reconciled ones, and both cover the new data as promised (93 and 94 percent). The difference is an empirical result: it is consistent with the input uncertainty removed by reconciliation, but by itself it does not isolate it, because the two models were also fitted to differently noisy training inputs. Exchangeability is the weak point of conformal intervals in process applications: drift breaks it, and the coverage falls. That is not a defect but a signal, used in chapters [18](https://complexsystemsintelligence.github.io/datareconciliation/book/18-adaptive-soft-sensors-and-their.html#x22-14600018) and [19](https://complexsystemsintelligence.github.io/datareconciliation/book/19-deployment-and-a-complete-case.html#x23-15200019) as an alarm.

Lesson. Conformal intervals cover the total error without distributional assumptions, as long as the data are exchangeable; when coverage falls, the process has changed.

### 15.3 A failing meter: dilute, identify, eliminate

Reconciliation spreads the adjustment of every sample over all meters in proportion to their variances. A gross error in one meter is therefore diluted, not removed: the reconciled values are better than the raw ones, but still wrong. The tests of chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) detect the inconsistency, and serial elimination identifies the suspect meter and reconciles again without it. In operation the three steps run on every sample.



Example 15.3 A soft sensor through a meter fault

Task. Between hours 80 and 140 of a simulated record the recycle meter F6 reads 8kg∕h too high, five of its standard deviations. Run three versions of the purity model — on raw flows, on reconciled flows, and on flows reconciled after serial elimination — through the fault.

Computation.

```
hours = np.arange(200)
ratio_t = 0.8 + 0.12 * np.sin(2 * np.pi * hours / 60)
truth = flows(100 + 2 * np.sin(2 * np.pi * hours / 37), ratio_t)
Y = truth + rng.normal(0, sigma, truth.shape)
fault = (hours >= 80) & (hours < 140)
Y[fault, 5] += 8.0  # recycle meter F6 reads high
pred = {"raw": , "reconciled": , "after serial elimination": }
gamma, suspect = , 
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
    f"{np.mean([’F6’ in s for s in np.asarray(suspect)[fault]]):.0%} of "
    f"fault hours",
)

```

Example 15_beside/plot_02_gross:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/15_beside/plot_02_gross.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/15_beside/plot_02_gross.ipynb)

What we see. Table [15.1] summarises the effect on three versions of the same purity model. With raw flows the error of the prediction grows by a factor of 3.6, to 0.55 points, more than three times the input-induced uncertainty of fig. [15.2]. Reconciliation halves it, to 0.30 points; serial elimination brings it down to 0.18 points, close to the 0.12 points of normal operation. The global test flags 88 percent of the faulty hours and 1 percent of the normal ones, and serial elimination names F6 as the suspect in 87 percent of the faulty hours (fig. [15.3]). 

Table 15.1. Root-mean-square error of the predicted purity (percentage points) in normal operation and while the recycle meter is biased by 8kg∕h.

| inputs of the model | normal operation | meter fault |
|---|---|---|
| raw flows | 0.152 | 0.550 |
| reconciled flows | 0.120 | 0.304 |
| reconciled after serial elimination | 0.120 | 0.176 |

![Figure 15.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/15_beside/plot_02_gross_1.png)

Figure 15.3. The purity soft sensor through a fault of the recycle meter (shaded): predictions with raw flows, reconciled flows and flows reconciled after serial elimination (top), and the global test statistic with its critical value (bottom).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/15_beside/plot_02_gross.ipynb)[Example `plot_02_gross.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/15_beside/plot_02_gross.html)

What we see. Two remarks qualify the result. Elimination works because the faulty meter is redundant: its flow can be computed from the balances without it. A soft sensor whose key input is non-redundant (chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003)) has no such fallback, and the only honest output during a fault of that meter is an invalid flag. And elimination is a repair for the duration of the fault, not a substitute for maintenance: section [13.3](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-12200013.3) turns a persistent suspect into an instrument check, and chapter [18](https://complexsystemsintelligence.github.io/datareconciliation/book/18-adaptive-soft-sensors-and-their.html#x22-14600018) keeps data with balance violations out of retraining.

Lesson. Reconciliation dilutes a gross error; detection and elimination remove it, provided the faulty meter is redundant.

### 15.4 Predictions as measurements

The relation also works in the other direction. When several soft sensors predict quantities that are linked by balances — the flows and compositions of the streams of a separation, the energy flows of a utility system — their predictions can be reconciled like measurements, with the prediction errors as their covariance (section [11.4](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10800011.4)). The reconciled predictions obey the balances and, if the errors of the models are not perfectly correlated, are more accurate than any of them. Hanzelik and co-workers used this principle to combine machine-learning models of a multi-stage process into a hierarchical, balance-consistent prediction [[56](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@hanzelik2024)].

In a nutshell: Reconciliation before and beside the soft sensor

1.
Use the same reconciliation in training and in operation: make it the first step of the model pipeline.

2.
Propagate the input covariance through the model, u2=JΣxJT; with reconciled inputs use the posterior covariance. Check nonlinear models by Monte Carlo.

3.
Wrap the model in conformal intervals for the total error; falling coverage is an alarm.

4.
Run the global test beside the model; on failure, eliminate the suspect meter if it is redundant, flag the prediction if it is not.

Where we go next. Reconciliation brought one piece of first-principles knowledge into the soft sensor, the balances. Chapter [16](https://complexsystemsintelligence.github.io/datareconciliation/book/16-hybrid-soft-sensors.html#x20-13600016) brings more: kinetic and residence-time models whose unknown parts are learned from data.
