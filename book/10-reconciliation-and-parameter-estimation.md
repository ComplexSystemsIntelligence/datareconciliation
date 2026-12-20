# 10 Reconciliation and parameter estimation

> So far the model was given and the measurements were the suspects. In practice models have parameters — heat-transfer coefficients, reaction rates, efficiencies, split fractions — that are estimated from the same noisy data that…

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/10-reconciliation-and-parameter-estimation.html

## Chapter 10
Reconciliation and parameter estimation

So far the model was given and the measurements were the suspects. In practice models have parameters — heat-transfer coefficients, reaction rates, efficiencies, split fractions — that are estimated from the same noisy data that reconciliation corrects. This chapter brings the two tasks together. It shows that a parameter is simply an unmeasured variable of the reconciliation problem, that ordinary regression on noisy inputs gives biased parameters while the errors-in-variables formulation, which is reconciliation of all samples at once, does not, and how a drifting parameter is tracked over months of operation. It ends with the loop in which reconciliation and model identification improve each other.

| Question | How are the parameters of a model estimated from data that need reconciliation themselves? |
|---|---|
| Given | Measurements of one or many steady states; a modelf(x,u,𝜃)=0with unknown parameters𝜃 |
| Assumptions | The structure of the model is right; the parameters are constant over the data used (or drift slowly) |
| Result | Parameter estimates with their uncertainty; reconciled data; a parameter trend |
| In the package | reconcile_nonlinear, errors_in_variables, MovingHorizonEstimator |
|  |

### 10.1 Parameters are unmeasured variables

A model parameter 𝜃 enters the constraints f(x,u,𝜃)=0 in the same way as an unmeasured variable: it is not in the objective, and its value is whatever the constraints and the reconciled measurements require. All the machinery of the previous chapters applies. A parameter is observable when the constraints determine it; estimating it consumes one degree of redundancy, exactly like an unmeasured flow; and its uncertainty follows from the linearised covariance ([4.6](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-40003r6)). Reconciling the measurements and estimating the parameters in one problem is known as simultaneous data reconciliation and parameter estimation [[41](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@tjoa1991), [42](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@ozyurt2004)]. The extent of reaction ξ of section [5.2](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-490005.2) was already such a parameter.

The heat exchanger. The heat exchanger of section [5.3](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-510005.3) has a parameter that no instrument measures: the product UA of its heat-transfer coefficient and its area. It links the duty to the logarithmic mean temperature difference,

mh[h(Th,in)−h(Th,out)]=UA⋅ΔTlm,(10.1)ΔTlm=(Th,in−Tc,out)−(Th,out−Tc,in)ln ⁡[(Th,in−Tc,out)∕(Th,out−Tc,in)].

With the energy balance ([5.3](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-51001r3)), two constraints link six measured variables and one parameter: UA is observable, and one degree of redundancy remains to correct the measurements. The naive estimate divides the measured duty by the measured temperature difference. The reconciled estimate first makes the six measurements consistent with the energy balance and then reads off UA.



Example 10.1 Estimating UA with reconciliation

Task. Estimate the UA of the heat exchanger from 300 simulated samples of one steady state, once naively from the oil-side duty and the measured temperatures, and once by reconciling the six measurements with the energy balance and the rate equation ([10.1]) together.

Computation.

```
UA_true = 3.2  # kW/K
x = steady_state(UA_true)
sigma = np.array([0.04, 0.5, 0.5, 0.04, 0.5, 0.5])
Y = x + rng.normal(0, sigma, (300, 6))
naive = np.array(
    [
        y[0] * (h_oil(y[1]) - h_oil(y[2])) / lmtd(*y[[1, 2, 4, 5]])
        for y in Y
    ]
)
rec, rec_sd = , 
for y in Y:
    r = reconcile_nonlinear(
        exchanger,
        np.r_[y, np.nan],
        np.r_[sigma, np.nan],
        np.r_[y, 3.0],
        measured=np.r_[np.ones(6, bool), False],
    )
    rec.append(r.x_hat[6])
    rec_sd.append(r.std_hat[6])
print("true UA %.2f kW/K" % UA_true)
print("naive:      mean %.3f  sd %.3f" % (np.mean(naive), np.std(naive)))
print(
    "reconciled: mean %.3f  sd %.3f  (predicted sd %.3f)"
    % (np.mean(rec), np.std(rec), np.mean(rec_sd))
)

```

Example 10_identification/plot_01_drpe_ua:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/10_identification/plot_01_drpe_ua.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/10_identification/plot_01_drpe_ua.ipynb)

What we see. Over 300 samples of one steady state, both estimates are unbiased, with means of 3.20kW∕K, but the reconciled one has a standard deviation of 0.062kW∕K against 0.077 for the naive one, 20 percent smaller, and the linearised covariance predicts its precision correctly (fig. [10.1]). The gain comes from the water side: the naive estimate uses only the oil-side duty, while reconciliation combines it with the independent water-side duty through the energy balance.

![Figure 10.1](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/10_identification/plot_01_drpe_ua_1.png)

Figure 10.1. Estimates of theUAof the heat exchanger from 300 samples of one steady state: naive (measured duty divided by measured temperature difference, grey) and reconciled withUAas an unknown of the problem (blue). True value dashed.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/10_identification/plot_01_drpe_ua.ipynb)[Example `plot_01_drpe_ua.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/10_identification/plot_01_drpe_ua.html)

Lesson. A parameter is estimated best inside the reconciliation, where every redundant measurement contributes to it, and the linearised covariance tells how precise it is.

### 10.2 Errors in variables

Many parameters are estimated not from one steady state but from many: a kinetic constant from runs at several temperatures, a correlation from operating points across the range. The standard tool is regression, which minimises the errors of the output and treats the inputs as exact. When the inputs are measured with errors comparable to their range, this assumption fails, and the estimated slopes are biased towards zero. For a straight line y=a+bx with input noise of variance σx2, the least-squares slope converges to

| b^OLS→bvar⁡(x)var⁡(x)+σx2, | (10.2) |
|---|---|

the attenuation or regression-dilution bias. The errors-in-variables (EIV) formulation treats every measured variable of every sample as uncertain:

| min⁡𝜃,x1,…⁡,xN∑k=1N(yk−xk)TΣ−1(yk−xk)subject tof(xk,𝜃)=0,k=1,…,N. | (10.3) |
|---|---|

This is data reconciliation of all N samples at once, with the parameters as unmeasured variables shared by every sample [[69](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kim1990)]. For a straight line with known error variances it reduces to Deming regression. The package solves ([10.3]) by profiling: for a given 𝜃 every sample is reconciled on its own, and the sum of the objectives is minimised over 𝜃; the curvature of this profile gives the uncertainty of the parameters.



Example 10.2 Attenuation bias and errors in variables

Task. Estimate the slope of the yield of a reactor against its temperature from fifty simulated steady states in an operating window of six kelvins, with a thermocouple of 1.5K standard deviation and a laboratory yield measured within 0.5 percentage points; compare least squares with the errors-in-variables estimate over 100 data sets.

Computation.

```
a_true, b_true = -120.0, 0.5  # yield (%) = a + b * T (K)
sigma = np.array([1.5, 0.5])  # thermocouple (K), laboratory yield (%)


def model(v, theta):
    T, yld = v
    return np.array([yld - theta[0] - theta[1] * T])


ols, eiv = , 
for rep in range(100):
    T = rng.uniform(397, 403, 50)
    Y = np.column_stack([T, a_true + b_true * T]) + rng.normal(
        0, sigma, (50, 2)
    )
    b_ols, a_ols = np.polyfit(Y[:, 0], Y[:, 1], 1)
    ols.append(b_ols)
    if rep < 20:  # EIV is slower; 20 repetitions suffice for the figure
        eiv.append(
            errors_in_variables(model, Y, sigma, [a_ols, b_ols]).theta[1]
        )
print(
    "true slope %.2f; OLS mean %.3f; EIV mean %.3f"
    % (b_true, np.mean(ols), np.mean(eiv))
)

```

Example 10_identification/plot_02_eiv:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/10_identification/plot_02_eiv.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/10_identification/plot_02_eiv.ipynb)

What we see. The true slope is 0.50 percent per kelvin. Least squares returns 0.28 on average over 100 data sets, a bias of more than 40 percent, close to the predicted attenuation factor of 0.57. The EIV estimate is 0.51, unbiased within its scatter (fig. [10.2]). A reactor optimised with the regression slope would be pushed to temperatures where the yield gain is only half of what the model promises.

![Figure 10.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/10_identification/plot_02_eiv_1.png)

Figure 10.2. Slopes of the yield–temperature relation estimated from data sets of fifty steady states with a noisy thermocouple: ordinary least squares (grey) is biased towards zero; errors in variables (blue) is not. True slope dashed.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/10_identification/plot_02_eiv.ipynb)[Example `plot_02_eiv.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/10_identification/plot_02_eiv.html)

Lesson. The narrow operating window of the example is typical of plants, which are run close to their optimum and rarely explore their range. This is exactly where the attenuation bias is largest, and where models identified from plant data without reconciliation go wrong.

### 10.3 Tracking a drifting parameter

Parameters are constant only over a limited time. Deposits build up on the tubes of a heat exchanger, a catalyst loses activity, a pump wears. Estimating the parameter repeatedly turns reconciliation into a monitoring tool: Farsang, Németh and Abonyi followed the deactivation of a catalyst by reconciling the data of an industrial reactor with its flowsheeting model over many months [[70](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@farsang2015catalyst)].



Example 10.3 Tracking the fouling of a heat exchanger

Task. Foul the heat exchanger from 3.2 to 2.4kW∕K over four months of simulated operation, with the oil flow varying by 10 percent from day to day, and estimate UA once a day, naively and by reconciliation.

Computation.

```
days = np.arange(120)
UA = 2.4 + 0.8 * np.exp(-days / 45.0)
sigma = np.array([0.04, 0.5, 0.5, 0.04, 0.5, 0.5])
naive, rec, sd = , , 
for ua in UA:
    y = steady_state(
        ua, mh=2.0 * (1 + 0.1 * rng.standard_normal())
    ) + rng.normal(0, sigma)
    naive.append(
        y[0] * (h_oil(y[1]) - h_oil(y[2])) / lmtd(*y[[1, 2, 4, 5]])
    )
    r = reconcile_nonlinear(
        exchanger,
        np.r_[y, np.nan],
        np.r_[sigma, np.nan],
        np.r_[y, 3.0],
        measured=np.r_[np.ones(6, bool), False],
    )
    rec.append(r.x_hat[6])
    sd.append(r.std_hat[6])
naive, rec, sd = map(np.array, (naive, rec, sd))
print(
    "RMS error of the daily estimates: naive %.3f, reconciled %.3f kW/K"
    % (
        np.sqrt(np.mean((naive - UA) ** 2)),
        np.sqrt(np.mean((rec - UA) ** 2)),
    )
)

```

Example 10_identification/plot_03_fouling:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/10_identification/plot_03_fouling.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/10_identification/plot_03_fouling.ipynb)

![Figure 10.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/10_identification/plot_03_fouling_1.png)

Figure 10.3. TheUAof the heat exchanger over four months of fouling, estimated once a day: naive (grey) and reconciled with its standard deviation (blue). The true value is the vermilion line.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/10_identification/plot_03_fouling.ipynb)[Example `plot_03_fouling.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/10_identification/plot_03_fouling.html)

What we see. The reconciled daily estimates have a root-mean-square error of 0.055kW∕K, against 0.074 for the naive ones, and every reconciled estimate comes with its standard deviation, which tells how much a single day’s value can be trusted before a cleaning is scheduled. When the parameter drifts continuously, it can also be estimated recursively as a random-walk state of a Kalman filter or of moving-horizon estimation, as the feed concentration was in section [7.3](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-770007.3); the window of the estimator then sets the trade-off between noise and lag.

Lesson. Repeated reconciliation turns a model parameter into a monitored quantity with an uncertainty attached — the basis of decisions such as when to clean.

### 10.4 The identification loop

Reconciliation needs a model, and model identification needs reconciled data. In practice the two are developed together, in a loop (fig. [10.4]).

![Figure 10.4](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web22x.svg)

Figure 10.4. Reconciliation and model identification improve each other: the reconciled data give unbiased parameters, the updated model gives better reconciliation, and systematic adjustments point at what the model is still missing.

The decisive step is the check. After the parameters have been estimated, the residuals and adjustments of the reconciliation should look like the noise of the meters: the global test should pass at its nominal rate, and no meter should be adjusted systematically in one direction. If they do, the model is adequate for the data. If they do not, the adjustments point at what is missing, as in section [6.5](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-700006.5): a heat loss, a leak, a wrong correlation. The loop then changes the model structure, not just its parameters. This is the sense in which reconciliation is a tool of modelling and not only of data cleaning: it turns the disagreement between a model and the data into a diagnosis of both.

In a nutshell: Reconciliation and parameter estimation

1.
Treat unknown parameters as unmeasured variables; check that they are observable and how much redundancy is left.

2.
One steady state: reconcile with the parameters as unknowns (DRPE) and read off their estimates and covariance.

3.
Many steady states with noisy inputs: use errors in variables ([10.3]), not regression, or the parameters will be biased.

4.
Drifting parameters: repeat the estimation in windows, or estimate them as random-walk states of a filter or of MHE.

5.
Close the loop: test the residuals with the identified model; systematic adjustments call for a change of structure.

Where we go next. Parameter estimation assumed that the structure of the model is known. Chapter [11](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10400011) goes one step further and learns the constraints themselves from data, and shows how reconciled data make the learned models better.
