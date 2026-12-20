# 2 Measurements, errors and the assumptions behind reconciliation

> Reconciliation corrects measurements, so it needs a model of how measurements go wrong.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html

## Chapter 2
Measurements, errors and the assumptions behind reconciliation

Reconciliation corrects measurements, so it needs a model of how measurements go wrong. This chapter separates the components of a measurement error by their cause, states the statistical model that reconciliation assumes, lists every assumption of that model together with the chapter that deals with its failure, and shows how the error variances, the weights of the whole method, are obtained from instrument data and from the plant data themselves.

| Question | What does a measured value tell us about the true value, and how much should it be trusted? |
|---|---|
| Given | Instrument specifications, calibration records, historical data of the plant |
| Assumptions | — |
| Result | An error modely=x+𝜀with a covariance matrixΣ; a list of the assumptions that the later chapters rely on |
| In the package | estimate_variances, benchmarks.make_measurements |
|  |

### 2.1 What a measurement says

A flow meter on the fresh feed of a plant shows 103.4kg∕h. The number is the result of a chain: a primary element (an orifice plate, a vortex shedder, a Coriolis tube) responds to the flow, a transmitter converts the response into a signal, the control system converts the signal into engineering units, and the historian stores the result with some resolution and some delay. Each link adds an error. The value that the meter is meant to show, the true flow x, is never known; what is known is the measured value y and some knowledge about the error 𝜀=y−x.

The Guide to the Expression of Uncertainty in Measurement (GUM) gives the vocabulary used throughout this book [[17](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@gum2008)]. The standard uncertainty of a measurement is the standard deviation σ of the probability distribution that describes what we know about its error. An expanded uncertaintyU=kσ with a coverage factor k, usually 2, defines an interval that contains the true value with high probability (about 95 percent for a normal distribution). Instrument data sheets state accuracy in many ways: as a percentage of the reading, as a percentage of the span, as a maximum permissible error. These have to be converted into standard uncertainties before they can be used as weights; a maximum permissible error ±e with no further information, for example, is read as a uniform distribution, whose standard deviation is e∕3 [[17](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@gum2008)]. The German guideline VDI 2048, which prescribes data reconciliation for acceptance tests of power plants, works with the same quantities [[7](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@vdi2048)].

### 2.2 The components of an error

Errors differ in their cause, and the cause decides the remedy. Figure [2.1] shows the classification used in this book.

![Figure 2.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web2x.svg)

Figure 2.1. The components of a measurement error, their typical causes and the part of the book that deals with them. Reconciliation by weighted least squares is designed for the random component; the other two must be detected or modelled.

Random errors come from the noise of the sensor and the electronics, from turbulence at the primary element, from quantisation. They change from sample to sample, average out over time, and are well described by a zero-mean distribution with a standard deviation that the instrument specification and the plant data can supply.

Systematic errors persist. A wrongly calibrated transmitter reads too high by the same amount day after day; an orifice plate whose edge wears reads increasingly wrong; a thermocouple in a poorly insulated well reads systematically low. Averaging does not remove a systematic error, because every sample has it. A constant offset is called a bias, a slowly growing one a drift.

Gross errors are large deviations caused by something going wrong: a failed sensor, a signal frozen at its last value, a transmitter at the end of its range, a spike from an electrical disturbance, a wrong unit or a wrong range in the configuration. A biased meter is often also called a gross error when the bias is large compared with the random error; the distinction is one of size, and the tests of chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) treat both.



Example 2.1 The components of a measurement error

Task. Build a simulated measurement of the fresh feed of the teaching plant from the components of fig. [2.1]: the true flow steps from 100 to 108kg∕h at 20 hours; the meter adds noise with a standard deviation of 1.5kg∕h, a constant bias of 3kg∕h, a drift of 0.25kg∕h per hour after 30 hours, three spikes and a frozen period of four hours.

Computation.

```
t = np.arange(0, 48, 0.1)  # hours
x = np.where(
    t < 20, 100.0, 108.0
)  # true flow, kg/h: a load change at 20 h
random = rng.normal(0, 1.5, t.size)  # sigma = 1.5 kg/h
bias = 3.0  # calibration offset
drift = (
    np.clip(t - 30, 0, None) * 0.25
)  # drift of 0.25 kg/h per hour after 30 h
gross = np.zeros_like(t)
gross[[60, 61, 250]] = [14.0, 11.0, -16.0]  # spikes
y = x + random + bias + drift + gross
frozen = (t > 38) & (t < 42)
y[frozen] = y[
    np.argmax(frozen) - 1
]  # the transmitter freezes for four hours

```

Example 02_errors/plot_01_error_types:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/02_errors/plot_01_error_types.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/02_errors/plot_01_error_types.ipynb)

What we see. The point of fig. [2.2] is that the components are not equally visible. The spikes are obvious; the frozen period is visible to an eye that knows to look for a flat line; the bias and the drift are invisible in the signal itself, because there is nothing to compare it with.

![Figure 2.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/02_errors/plot_01_error_types_1.png)

Figure 2.2. A simulated flow measurement built from its components: random error, a constant bias, a drift after 30 hours, and gross errors (spikes and a frozen signal, shaded). The bias and the drift cannot be seen in the signal alone.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/02_errors/plot_01_error_types.ipynb)[Example `plot_01_error_types.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/02_errors/plot_01_error_types.html)

Lesson. Noise and gross errors leave traces in the signal; bias and drift do not. Only redundancy — a second meter, a balance, a laboratory value — reveals them, and that is the role of the model in reconciliation.

### 2.3 The statistical model of reconciliation

Reconciliation describes a set of p simultaneous measurements by the additive model

| y=x+𝜀,𝔼[𝜀]=0,cov⁡(𝜀)=Σ, | (2.1) |
|---|---|

where x holds the true values of the measured variables and Σ is the p×p covariance matrix of the random errors. In most plants the errors of different instruments are independent, so Σ= diag ⁡(σ12,… ⁡,σp2) is diagonal; correlation appears when several values are computed from a shared signal (a temperature used in the compensation of two flow meters, a common analyser that measures several streams through a sample switching system) and must then be included in Σ.

The model needs a second ingredient, the laws that the true values obey. Denoting the unmeasured variables by u, the model of the system is a set of constraints

| f(x,u)=0, | (2.2) |
|---|---|

linear balances Axx+Auu=c in the simplest case. Chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003) shows how they are written down. Given the measurements, reconciliation looks for the values that satisfy the constraints and are as close to the measurements as their uncertainty allows. When the errors are Gaussian, the most probable such values solve

| min⁡x,u(y−x)TΣ−1(y−x)subject tof(x,u)=0, | (2.3) |
|---|---|

which is the weighted least-squares problem behind most of this book. The weights Σ−1 make a precise meter expensive to adjust and an imprecise one cheap.

### 2.4 The assumptions and what happens when they fail

Problem ([2.3]) gives the maximum-likelihood estimate, with all the optimality that this implies, only under a set of assumptions. Every one of them can fail in a real plant, and each failure has a remedy. Table [2.1] lists them; it is also a map of the rest of the book.

Table 2.1. The assumptions behind weighted least-squares reconciliation, what their failure does, and where the book deals with it.

| Assumption | If it fails | Remedy |
|---|---|---|
| A1. The errors have zero mean | a bias is spread over the neighbouring measurements (smearing) | tests, chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) |
| A2. The covarianceΣis known | wrong weights; the statistical tests lose their level | section [2.5], chapter [11](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10400011) |
| A3. The errors are Gaussian | outliers pull the estimate; least squares is no longer efficient | robust estimators, chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) |
| A4. Samples are independent in time | the tests reject too often; information is double counted | chapter [7](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-740007) |
| A5. The model is exact | a leak or an unmodelled stream is blamed on the meters | model errors, chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) |
| A6. The system is at steady state | accumulation is mistaken for imbalance | chapter [7](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-740007) |
| A7. Parameters of the model are known | parameter errors look like measurement errors | chapter [10](https://complexsystemsintelligence.github.io/datareconciliation/book/10-reconciliation-and-parameter-estimation.html#x14-9800010) |
|  |

Two of the assumptions deserve a comment here. Assumption A5, the exact model, is the one most often forgotten. A balance written for a unit with an unmetered drain, a heat balance that ignores the heat loss of an uninsulated pipe, a component balance with an approximate reaction stoichiometry: all are models with errors. Reconciliation treats the model as the truth and the measurements as the suspects, so a model error is silently converted into adjustments of the meters. Section [6.5](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-700006.5) shows how a model error can be given its own uncertainty, so that it competes with the measurement errors on fair terms.

Assumption A3, Gaussian errors, matters for two reasons. The weighted least-squares estimate remains the best linear unbiased estimate whatever the distribution, as long as A1 and A2 hold; but an estimate that is optimal for Gaussian errors can be poor when large deviations are more frequent than the normal distribution allows.



Example 2.2 Normal and heavy-tailed errors

Task. Compare a normal error with a Student-t error of three degrees of freedom scaled to the same standard deviation, and count how often each exceeds three standard deviations.

Computation.

```
n = 100_000
e_norm = rng.normal(0, 1, n)
nu = 3
e_t = rng.standard_t(nu, n) / np.sqrt(nu / (nu - 2))  # unit variance
print(
    "share beyond 3 sigma: normal %.4f, Student-t(3) %.4f"
    % (np.mean(np.abs(e_norm) > 3), np.mean(np.abs(e_t) > 3))
)

```

Example 02_errors/plot_01_error_types:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/02_errors/plot_01_error_types.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/02_errors/plot_01_error_types.ipynb)

What we see. Figure [2.3] shows the two densities. Beyond three standard deviations the normal distribution puts 0.3 percent of the errors; the t distribution with three degrees of freedom puts 1.4 percent, almost five times as many. The squared loss of ([2.3]) gives these rare large errors a dominating influence, which is the motivation of the robust estimators in section [6.4](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-690006.4).

![Figure 2.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/02_errors/plot_01_error_types_2.png)

Figure 2.3. Density of a normal error and of a Student-terror with three degrees of freedom, both with unit standard deviation (logarithmic scale). The heavy tail produces large errors almost five times as often beyond three standard deviations.

Lesson. Two distributions with the same standard deviation can differ fivefold in the frequency of large errors, and the squared loss of reconciliation is ruled by exactly these errors.

### 2.5 Where the variances come from

The covariance matrix Σ is the most important input of reconciliation and usually the least known one. There are three sources, and in practice they are combined.

Instrument specifications. A data sheet gives the accuracy of a new, correctly installed and calibrated instrument. It is a lower bound of the real uncertainty in the plant, which also contains installation effects, the age of the instrument and the conversions in the control system. It is the right starting point for a new plant and for instruments without history.

The direct method. The variance of each signal during a period that looks steady is an estimate of its error variance, provided the true value does not move. This proviso is rarely met: throughput, feed composition and ambient conditions change all the time, and every change of the true value inflates the sample variance. Morad, Svrcek and McKay made the direct method more robust against slow trends [[18](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@morad1999)], but it cannot separate fast process variation from noise.

The indirect method. The balances themselves separate the two. If the true values satisfy Ax=0, then the balance residuals of the measurements,

| r=Ay=Ax+A𝜀=A𝜀, | (2.4) |
|---|---|

contain no process variation at all, only measurement errors, and their covariance is cov ⁡(r)=AΣAT. With a diagonal Σ this is linear in the unknown variances σj2, and the variances can be fitted by least squares to the sample covariance of the residuals. This is the indirect method of Almasy and Mah [[19](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@almasy1984)]; Keller, Zasadzinski and Darouach gave an analytical form [[20](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@keller1992)]. The residual covariance has m(m+1)∕2 distinct elements for m balances, which limits the number of variances that can be identified. The mixer of section [1.2](https://complexsystemsintelligence.github.io/datareconciliation/book/01-where-models-meet-measurements.html#x5-90001.2) is the extreme counterexample: its single balance gives one residual variance, σ12+σ22+σ32, and no amount of data separates the three terms. Only their sum is identifiable. Before trusting estimated variances, check the rank of the linear system that links them to the residual covariance (estimate_variances solves it by least squares and cannot do better than that rank allows).



Example 2.3 Direct and indirect variance estimates

Task. Measure all seven streams of the teaching plant (chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003)) for 500 samples while the fresh feed and the recycle vary slowly by a few percent, as they do in a real plant, and estimate the standard deviation of every meter by the direct and by the indirect method. The data are simulated, so the true standard deviations are known.

Computation.

```
direct = Y.std(axis=0, ddof=1)
indirect = np.sqrt(estimate_variances(A, Y))
for name, s, d, i in zip(net.stream_names, sigma, direct, indirect):
    print(f"{name}: true {s:.2f}  direct {d:.2f}  indirect {i:.2f}")

```

Example 02_errors/plot_02_variance_estimation:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/02_errors/plot_02_variance_estimation.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/02_errors/plot_02_variance_estimation.ipynb)

What we see. The direct estimates are two to three and a half times too large for every stream that carries the variation; only the purge, whose flow varies little, comes out a modest 30 percent too high. The indirect estimates are within about ten percent of the truth for six streams. The seventh, the purge F7, is estimated as zero: its true standard deviation of 0.4kg∕h is small compared with those of the two other streams of the same balance, F5 and F6, and with 500 samples the residual variance of the splitter cannot be split finely enough to see it.

![Figure 2.4](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/02_errors/plot_02_variance_estimation_1.png)

Figure 2.4. Estimated standard deviations of the seven flow meters of the teaching plant divided by the true ones. The direct method mistakes the variation of the throughput for measurement noise; the indirect method uses the balance residuals, from which the true values cancel.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/02_errors/plot_02_variance_estimation.ipynb)[Example `plot_02_variance_estimation.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/02_errors/plot_02_variance_estimation.html)

Lesson. The direct method confuses process variation with measurement error; the indirect method separates them through the balances, but needs enough data to resolve the smallest variance of a balance, so a lower bound from the instrument specification remains a sensible safeguard.

Chapter [11](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10400011) returns to the problem from a different direction: when neither the variances nor the balances are known, iterative principal component analysis estimates both from data [[21](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan2008)].

### 2.6 Redundancy is information

The simplest case of reconciliation shows why the model is worth having. Two independent thermometers in the same pipe read y1 and y2 with standard deviations σ1 and σ2. The model says that they measure the same temperature, x1−x2=0. Problem ([2.3]) gives the familiar weighted mean

| x^=y1∕σ12+y2∕σ221∕σ12+1∕σ22,1σ^2=1σ12+1σ22, | (2.5) |
|---|---|

whose variance is smaller than either of the two. Two equally good thermometers give a standard deviation 1∕2, about 71 percent, of either one. The difference y1−y2, on the other hand, has nothing to do with the temperature; its variance σ12+σ22 is known, so a difference much larger than σ12+σ22 tells that one of the thermometers is wrong. Precision gained by averaging and errors exposed by inconsistency are the two products of redundancy. A balance around a mixer does the same with three different quantities instead of one, as chapter [1](https://complexsystemsintelligence.github.io/datareconciliation/book/01-where-models-meet-measurements.html#x5-70001) showed, and the next chapters generalise it to any network and any model.

In a nutshell: The error model of reconciliation

- A measurement is y=x+𝜀; the error has random, systematic and gross components with different causes and remedies.
- Reconciliation assumes zero-mean errors with known covariance Σ and exact constraints f(x,u)=0; under Gaussian errors the weighted least-squares problem ([2.3]) gives the maximum-likelihood estimate.
- Seven assumptions (table [2.1]) can fail; each failure has a remedy in a later chapter. The exact model (A5) is the most often forgotten.
- Variances come from specifications (a lower bound), the direct method (inflated by process variation) and the indirect method (balance residuals, free of process variation but data hungry).

Where we go next. With the error model in hand, the other ingredient is the model of the process. Chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003) turns a flowsheet into balance equations and shows that their structure alone — which streams are measured and how the units are connected — decides what can be estimated and what can be checked, before any number is reconciled.
