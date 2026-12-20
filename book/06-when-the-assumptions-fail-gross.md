# 6 When the assumptions fail: gross errors, non-Gaussian errors and model errors

> Weighted least squares is optimal when its assumptions hold, and it fails gracelessly when they do not: a single biased meter is spread over its neighbours, a few large errors pull the whole estimate, and an error of the model is…

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html

## Chapter 6
When the assumptions fail: gross errors, non-Gaussian errors and model errors

Weighted least squares is optimal when its assumptions hold, and it fails gracelessly when they do not: a single biased meter is spread over its neighbours, a few large errors pull the whole estimate, and an error of the model is silently charged to the instruments. This chapter treats the three failures in turn. It first shows the spreading, then the statistical tests that detect and locate gross errors and their limits, then the robust estimators that tolerate non-Gaussian errors, and finally the errors of the model itself: leaks, missing streams and wrong correlations.

| Question | Are the measurements and the model consistent, and if not, which meter or which equation is wrong? |
|---|---|
| Given | A reconciliation result: residualsr, their covarianceV, adjustmentsaand their covarianceW |
| Assumptions | Under the null hypothesis, the assumptions of table [2.1](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-17001r1); under the alternatives, one or a few biases or leaks |
| Result | Test statistics, suspect meters and units, robust estimates, an estimate of the model error |
| In the package | global_test, nodal_test, measurement_test, glr_test, serial_elimination, reconcile_robust, model_cov |
|  |

### 6.1 Smearing: what a biased meter does to its neighbours

Suppose meter j has a bias β: yj=xj+β+𝜀j. The reconciliation ([4.3](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-38002r3)) is linear in y, so the bias enters the estimate through the gain,

| x^=x^0−KAejβ+ejβ,K=ΣATV−1, | (6.1) |
|---|---|

where x^0 is the estimate without the bias and ej the j-th unit vector. The bias is not removed; it is redistributed over every meter that shares a balance with meter j, weighted by their variances. This is called smearing, and it is why reconciliation without a check for gross errors can make good meters look bad.



Example 6.1 A biased boiler steam meter

Task. Twelve meters of the steam network of section [3.7](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-350003.7) have standard deviations of 2.5 percent of the flow; the boiler steam meter S3 reads 12t∕h too high, about four standard deviations. Reconcile one simulated set of measurements, and compare the adjustments with the measurement-test statistics of section [6.2].

Computation.

```
net, x_true = steam_network()
meters = [
    s for s in net.stream_names if s not in ("S4", "S6", "S8", "S16")
]
sigma = (0.025 * x_true).clip(lower=0.5)
y = make_measurements(
    x_true, sigma.to_numpy(), seed=3, bias={"S3": 12.0}
).iloc[0]
res = reconcile(net, {s: y[s] for s in meters}, sigma[meters].to_dict())
print(global_test(res))
mt = measurement_test(res)
mt.index = meters
print(mt[["adjustment", "z"]].round(2).T)

```

Example 06_gross/plot_01_smearing_tests:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_01_smearing_tests.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_01_smearing_tests.ipynb)

What we see. Figure [6.1] shows the adjustments. S3 is adjusted most, by 3.9 standard deviations, but its bias leaks into the others: the deaerator outlet S2 is adjusted by 1.8 standard deviations and the LP and MP users by 0.6 to 0.8. Here the faulty meter still stands out; with a smaller bias or a less precise neighbour, an engineer looking only at the adjustments would suspect several meters.

![Figure 6.1](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/06_gross/plot_01_smearing_tests_1.png)

Figure 6.1. A bias of four standard deviations in the boiler steam meter S3 of the steam network. Left: adjustments in units of the meter’s standard deviation; the bias is spread over the neighbouring meters. Right: the measurement test standardises the adjustments by their own standard deviation and points at S3 (dashed: the critical value).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_01_smearing_tests.ipynb)[Example `plot_01_smearing_tests.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_01_smearing_tests.html)

Lesson. Least squares spreads a bias over every meter that shares a balance with the faulty one. Raw adjustments mislead; standardised ones, as the next section shows, undo most of the smearing.

### 6.2 Statistical tests

Under the assumptions of chapter [2](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-130002) the residuals r=Ay−c of the (projected) constraints are Gaussian with zero mean and covariance V=AΣAT, and the adjustments a=y−x^=ΣATV−1r are Gaussian with covariance W=ΣATV−1AΣ. A gross error shifts their means. Three classical tests look for the shift at three levels of detail [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999), [36](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@mah1982tests), [37](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@tamhane1985)].

The global test. The statistic

| γ=rTV−1r | (6.2) |
|---|---|

is the minimum of the reconciliation objective. Without gross errors it has a χ2 distribution with ν= rank ⁡V degrees of freedom; a value above the (1−α) quantile signals a gross error somewhere. With exact constraints and a regular measurement covariance, rank ⁡V= rank ⁡G, the degree of redundancy; when constraint errors are part of the null model (section [6.5]), V contains their covariance as well and its rank can be larger. The package computes the rank and the pseudo-inverse of V with one shared tolerance, so that ν always matches the statistic. The global test is a general-purpose test for the presence of a gross error; it says nothing about where.

The nodal test. Each standardised residual zr,i=ri∕Vii is standard normal; a large value points at the balance i. For projected constraints the balances are combinations of units, which makes the result harder to read.

The measurement test. Each standardised adjustment

| za,j=ajWjj | (6.3) |
|---|---|

is standard normal for a meter without gross error [[36](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@mah1982tests)]. It is the most natural test for an engineer, since it speaks of meters. With independent measurement errors, the squared standardised adjustment equals the GLR statistic for a bias in that meter (below), so for that alternative it is the likelihood-ratio test; with correlated errors the two differ, and the GLR should be computed from the projected fault signature. With many meters tested at once, the level of each test is corrected (Šidák: α1=1−(1−α)1∕p). The correction assumes independent tests; the measurement tests of one network are correlated, and then it is conservative. In the extreme case of the mixer of section [1.2](https://complexsystemsintelligence.github.io/datareconciliation/book/01-where-models-meet-measurements.html#x5-90001.2), whose three standardised adjustments are identical in absolute value, the overall false-alarm rate is about 1.7 percent instead of 5.

In example [6.1] the global statistic is 19.8 against a critical value of 11.1 for five degrees of freedom: a gross error is present. The measurement test of S3 is 4.18, clearly the largest, while the smeared neighbours S1 and S2 stay at 2.04, just above the uncorrected 5-percent level of 1.96 but well below the Šidák-corrected critical value (fig. [6.1], right). Standardising by the standard deviation of the adjustment, rather than of the meter, undoes most of the smearing. For a given meter variance, Wjj=Σjj−Σ^jj: a larger adjustment variance means a greater reduction of the estimation variance, that is, a meter the network checks more strongly. Such a meter is expected to be adjusted more, and its adjustment is judged against a larger Wjj; a neighbour that only absorbs part of the bias is judged against its own, different scale. Across meters of different precision the informative comparison is Wjj∕Σjj, the share of the meter’s variance that the network can check.

The generalised likelihood ratio. The GLR test of Narasimhan and Mah [[38](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1987glr)] formulates every possible gross error as an alternative hypothesis with a signature vector f: a bias in meter j shifts the residuals by Aejβ, a leak of size ℓ in unit i shifts them by −eiℓ in the balance of that unit. For each hypothesis the magnitude and the likelihood ratio follow in closed form,

| β^=fTV−1rfTV−1f,T=(fTV−1r)2fTV−1f, | (6.4) |
|---|---|

and the hypothesis with the largest T is the most likely explanation. For biases the GLR statistic is the square of the measurement test statistic; its strength is that leaks and other model errors enter the same comparison (section [6.5]).

All four tests can be checked against the worked examples of Narasimhan and Jordache, whose numbers are given to four decimals [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999), ch. 7].



Example 6.2 The four tests on the bypass process

Task. In the heat exchanger with a bypass (example [3.3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-34002r3)) every flow is measured with unit variance, and the meter of stream F2 reads 68.45 instead of 64.45, a bias of 4 units (Examples 7-1 to 7-4 of Narasimhan and Jordache). Compute the reconciled flows, the global test, the nodal tests of the four balances, the measurement tests and the GLR statistics.

Computation.

```
from datareconciliation import (glr_test, global_test, measurement_test,
                                nodal_test, reconcile_linear)
from datareconciliation.benchmarks import heat_exchanger_bypass

net, data = heat_exchanger_bypass()
A, names = net.incidence(), net.stream_names
y = data["measured"].to_numpy().copy()
y[1] = 68.45                                 # stream 2 biased by +4
res = reconcile_linear(A, y, np.ones(6), names=names)
print("reconciled:", np.round(res.x_hat, 2))
print(f"global test: {global_test(res)[’statistic’]:.3f}")
print("nodal tests:", nodal_test(res)["z"].abs().round(4).to_list())
mt = measurement_test(res)
print("measurement tests:", mt["z"].abs().round(4).to_list())
print("GLR:", glr_test(res).set_index("location")["statistic"]
      .reindex(names).round(4).to_list())

```

Example 06_gross/plot_06_classics:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_06_classics.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_06_classics.ipynb)

What we see. All numbers agree with the book: the reconciled flows 100.89, 65.83, 35.05, 65.83, 35.05 and 100.89; the global statistic 16.674, far above the 5-percent value 9.49 for four degrees of freedom; the nodal statistics 0.687, 3.0052, 1.2657 and 1.0161, of which only the heat-exchanger balance exceeds 1.96; the measurement statistics 1.2533, 3.2047, 0.494, 2.0004, 1.6983 and 2.4577. At the uncorrected level the measurement test blames F2, F4 and F6; with the Šidák-corrected critical value 2.63 only F2. The GLR statistics are the squares of the measurement statistics (fig. [6.2]).

![Figure 6.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/06_gross/plot_06_classics_1.png)

Figure 6.2. Squared measurement-test statistics (grey) and GLR statistics (blue) for a bias of 4 units in F2 of the bypass process; the two coincide, as they must with independent errors. Three meters exceed the uncorrected critical value (orange); the smeared F4 and F6 lie with F2 on the cycle F1–F2–F4–F6 through the exchanger.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_06_classics.ipynb)[Example `plot_06_classics.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_06_classics.html)

Lesson. Smearing makes the uncorrected tests blame innocent neighbours; the correction for multiple testing, or the largest statistic alone, points at the biased meter.

### 6.3 Identification and its limits

A test detects; identification decides which meters to blame, and with several gross errors this is a combinatorial problem. Serial elimination [[39](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@rosenberg1987)] is the classical strategy: find the meter with the largest measurement-test statistic, remove its measurement (treat it as unmeasured), reconcile again, and repeat until the global test is passed. Collective strategies test combinations of suspects simultaneously [[40](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@keller1994)], and simultaneous strategies estimate the biases inside the reconciliation problem, at the cost of a mixed-integer or nonconvex program [[41](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@tjoa1991), [42](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@ozyurt2004)].



Example 6.3 Serial elimination on the steam network

Task. Apply serial elimination to three simulated scenarios of the steam network: a bias in the boiler steam meter S3, a bias in the turbine inlet S5, and biases in S3 and in the MP user meter S12.

Computation.

```
net, x_true = steam_network()
meters = [
    s for s in net.stream_names if s not in ("S4", "S6", "S8", "S16")
]
sigma = (0.025 * x_true).clip(lower=0.5)
scenarios = {
    "S3 +12": {"S3": 12.0},
    "S5 +6": {"S5": 6.0},
    "S3 +12, S12 -6": {"S3": 12.0, "S12": -6.0},
}
rows = 
for name, bias in scenarios.items():
    y = make_measurements(
        x_true, sigma.to_numpy(), seed=3, bias=bias
    ).iloc[0]
    rep = serial_elimination(
        net.incidence(),
        y.to_numpy(),
        sigma.to_numpy(),
        measured=net.mask(meters),
        names=net.stream_names,
    )
    rows.append(
        {"scenario": name, "identified": ", ".join(rep.suspects) or "-"}
    )
print(pd.DataFrame(rows).to_string(index=False))

```

Example 06_gross/plot_02_identification:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_02_identification.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_02_identification.ipynb)

What we see. On the steam network serial elimination finds a single bias in S3 at once. It also stops after one meter for a bias in the turbine inlet S5, but this answer deserves a closer look at the test statistics:

Computation.

```
from datareconciliation import measurement_test, reconcile  # noqa: E402

y = make_measurements(
    x_true, sigma.to_numpy(), seed=3, bias={"S5": 6.0}
).iloc[0]
mt = measurement_test(
    reconcile(net, {s: y[s] for s in meters}, sigma[meters].to_dict())
)
mt.index = meters
print(mt.loc[["S5", "S9"], ["z"]].round(3).T)

```

Example 06_gross/plot_02_identification:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_02_identification.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_02_identification.ipynb)

What we see. The measurement-test statistics of S5 and S9 are exactly equal in magnitude, because the two meters are in series around turbine T2 and form an equivalent set (section [3.7](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-350003.7)). No test can tell which of the two is biased; the algorithm removes the first one it meets. The honest report is “S5 or S9”. In the third scenario, with biases in S3 and in the MP user meter S12, serial elimination removes S3 and stops, because the global test is passed after the removal: the smaller second bias, about five standard deviations of S12, is masked. Masking and the opposite effect, swamping, where a good meter is blamed for the bias of its neighbour, are the main limits of all identification strategies.

Lesson. Identification can only be as sharp as the network allows: equivalent meters cannot be told apart, and a large bias can mask a smaller one. An honest report names the set of suspects, not a single meter.

Power. How large must a bias be to be found?



Example 6.4 How large must a bias be?

Task. Estimate by simulation, for three meters of the steam network — the boiler steam S3, the LP user S14 and the let-down outlet S10 — how often a bias of a given size is detected by the global test and correctly identified by the measurement test (400 simulated samples per size).

Computation.

```
net, x_true = steam_network()
meters = [
    s for s in net.stream_names if s not in ("S4", "S6", "S8", "S16")
]
sigma = (0.025 * x_true).clip(lower=0.5).to_numpy()
mask = net.mask(meters)
sizes = np.arange(0, 8.5, 1.0)  # bias in units of the meter’s sigma
curves = {}
for s in ["S3", "S14", "S10"]:
    j = net.stream_names.index(s)
    out = [
        power_simulation(
            net.incidence(),
            x_true.to_numpy(),
            sigma,
            mask,
            j,
            k * sigma[j],
            n=400,
            seed=1,
        )
        for k in sizes
    ]
    curves[s] = (
        np.array([o["power_global"] for o in out]),
        np.array([o["correct_identification"] for o in out]),
    )
    print(
        s,
        "detected at 4 sigma: %.2f, identified: %.2f"
        % (curves[s][0][4], curves[s][1][4]),
    )

```

Example 06_gross/plot_03_power:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_03_power.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_03_power.ipynb)

What we see. A bias of four standard deviations in the boiler steam meter S3 is detected by the global test in 83 percent of the cases and correctly identified by the measurement test in 79 percent. The same relative bias in the LP user meter S14 is detected in 52 percent and identified in only 23 percent, because S14 is in an equivalent set with S15 and the test picks the wrong one half of the time. The let-down outlet S10 is nonredundant: its bias is invisible whatever its size, detected only at the false-alarm rate.

![Figure 6.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/06_gross/plot_03_power_1.png)

Figure 6.3. Share of 400 simulations in which a bias of the given size is detected by the global test (left) and correctly identified by the measurement test (right), for three meters of the steam network.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_03_power.ipynb)[Example `plot_03_power.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_03_power.html)

Lesson. Detectability is a property of the network, decided at design time; chapter [9](https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html#x13-850009) uses it as an objective.

Elimination or compensation. Serial elimination deletes a suspect measurement and so loses its information for the rest of the search. Serial compensation [[38](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1987glr)] keeps it: the GLR test estimates the size β^ of the identified bias, the measurement is corrected by it, yj←yj−β^, and the search continues on the compensated data; the global test, with one degree of freedom less for every compensation, decides when to stop. Compensation keeps the network observable, but it carries an error in an early estimate into all later stages. With several gross errors, both strategies run into the same wall: sets of biases whose signatures are linearly dependent produce the same residuals and cannot be told apart. In a flow network such dependent sets are the cycles of the process graph [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999), Example 7-9]; bias_circuits finds them as the minimal dependent sets of columns of G, and equivalency_classes lists the bias sets that each of them makes indistinguishable.



Example 6.5 Three gross errors in the bypass process

Task. The meters of F1, F2 and F5 of the bypass process carry gross errors of +5, +4 and −3 units (Table 8-1 of Narasimhan and Jordache). Apply serial elimination and serial compensation, and list the equivalency classes of the network.

Computation.

```
from datareconciliation import (equivalency_classes, serial_compensation,
                                serial_elimination)
from datareconciliation.benchmarks import heat_exchanger_bypass

net, data = heat_exchanger_bypass()
A, names = net.incidence(), net.stream_names
y = np.array([106.91, 68.45, 34.65, 64.20, 33.44, 98.88])   # Table 8-1
elim = serial_elimination(A, y, np.ones(6), names=names)
comp = serial_compensation(A, y, np.ones(6), names=names)
print("serial elimination:\n", elim.history.round(3).to_string(index=False))
print("serial compensation:\n", comp.history.round(3).to_string(index=False))
print("final estimates (compensation):", np.round(comp.result.x_hat, 2))
for cls in equivalency_classes(A, names=names):
    print("equivalent:", " ~ ".join("{" + ",".join(c) + "}" for c in cls))

```

Example 06_gross/plot_07_multiple:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_07_multiple.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_07_multiple.ipynb)

What we see. Both strategies reproduce the book (Examples 8-2 and 8-3). The global statistic is 46.25 at the first stage, against 9.49; F1 is identified first, with an estimated bias of 7.29 in the compensation strategy. At the second stage the statistic is 10.87 against 7.81, and F2 is identified with an estimated bias of 3.75. At the third stage the statistic falls below the critical value — 0.89 after elimination, 1.52 after compensation — and both stop: the bias of −3 in F5 is never found (fig. [6.4]). The equivalency classes explain why: F2, F3, F4 and F5 form the cycle of the two branches, and the three-error set {F2, F4, F5} is equivalent to {F2, F3, F4} and to the others of the same class. With F1 and F2 explained, the remaining residual of the F5 error is small and lies within the noise.

![Figure 6.4](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/06_gross/plot_07_multiple_1.png)

Figure 6.4. Global test statistic at each stage of serial elimination (blue) and serial compensation (orange) for three gross errors in the bypass process, with the 5-percent critical value of the decreasing number of degrees of freedom (dotted). Both strategies find F1 and F2 and stop before the third error.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_07_multiple.ipynb)[Example `plot_07_multiple.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_07_multiple.html)

Lesson. A search that stops when the global test passes finds the errors that the noise and the structure allow it to find, not necessarily all of them; the equivalency classes say in advance which combinations no strategy can resolve.

### 6.4 Non-Gaussian errors: robust estimation

Tests treat gross errors as rare events to be found and removed. Robust estimation treats them as part of the error distribution and limits their influence instead [[43](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@huber1964)]. The squared loss of least squares is replaced by a loss ρ(u) of the standardised adjustment uj=(yj−xj)∕σj that grows more slowly,

| min⁡x,u∑jρ(yj−xjσj)subject tof(x,u)=0. | (6.5) |
|---|---|

The Huber loss is quadratic for |u|<c and linear beyond; the Cauchy (Lorentzian) and the Tukey biweight losses flatten out and practically ignore large residuals; the latter are redescending, their influence returns to zero [[44](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@arora2001), [45](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@llanos2015)]. Robust problems are solved by iteratively reweighted least squares: reconcile, give every meter the weight wj=ρ′(uj)∕uj, which shrinks for large adjustments, and reconcile again. The final weights are themselves a diagnostic: a weight near zero marks a meter whose measurement was effectively ignored.



Example 6.6 Robust reconciliation of contaminated data

Task. Draw the errors of the steam network from a contaminated distribution — with probability 0.9 a normal error with the meter’s standard deviation, with probability 0.1 one ten times as large, the classic model of occasional outliers [[41](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@tjoa1991)] — and compare least squares with the Huber, Cauchy and Tukey estimators, with twelve and with all sixteen meters.

Computation.

```
net, x_true = steam_network()
B = net.incidence()
sigma = (0.025 * x_true).clip(lower=0.5).to_numpy()
x = x_true.to_numpy()
configs = {"12 meters": ("S4", "S6", "S8", "S16"), "16 meters": ()}
mse = {}
for cfg, unmeasured in configs.items():
    mask = np.array([s not in unmeasured for s in net.stream_names])
    rng = np.random.default_rng(17)
    err = {k:  for k in ["least squares", "huber", "cauchy", "tukey"]}
    for _ in range(300):
        scale = np.where(rng.random(len(x)) < 0.1, 10.0, 1.0)
        y_m = np.where(mask, x + rng.normal(0, sigma * scale), np.nan)
        err["least squares"].append(
            reconcile_linear(B, y_m, sigma, mask).x_hat - x
        )
        for est in ("huber", "cauchy", "tukey"):
            err[est].append(
                reconcile_robust(B, y_m, sigma, mask, estimator=est).x_hat
                - x
            )
    mse[cfg] = {k: np.mean(np.square(v)) for k, v in err.items()}
    print(
        cfg,
        {
            k: round(v / mse[cfg]["least squares"], 2)
            for k, v in mse[cfg].items()
        },
    )

```

Example 06_gross/plot_04_robust:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_04_robust.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_04_robust.ipynb)

What we see. With the twelve meters of the previous examples the robust estimators reduce the mean squared error of the reconciled flows by only about ten percent. With all sixteen streams measured they halve it (fig. [6.5]). The difference is instructive: a robust estimator can only down-weight an outlier if the other meters can take over its role, so robustness, like detection, needs redundancy. The redescending Tukey loss is slightly worse than Huber and Cauchy here; its nonconvexity makes the result depend on the starting point, a known drawback that is managed by starting from a Huber solution.

![Figure 6.5](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/06_gross/plot_04_robust_1.png)

Figure 6.5. Left: the loss functions of least squares and three robust estimators. Right: mean squared error of the reconciled steam flows under contaminated errors, relative to least squares, with twelve and with sixteen meters.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_04_robust.ipynb)[Example `plot_04_robust.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_04_robust.html)

Lesson. A robust estimator can only down-weight an outlier if the other meters can take over its role: robustness, like detection, needs redundancy.

### 6.5 Errors of the model

The last failure is the most dangerous because it looks like the first. A model error is a constraint that the true values do not satisfy: a leak or an unmetered drain, a stream missing from the model, an approximate reaction stoichiometry, a wrong thermodynamic correlation (section [5.3](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-510005.3)). Writing the model as

| Ax=c+δ | (6.6) |
|---|---|

with a model error δ, three treatments are available.

Test for it. A leak in unit i is a gross error with the signature −ei and competes with the biases in the GLR test.



Example 6.7 A relief valve that is not in the model

Task. The separator of the teaching plant loses 6kg∕h through a relief valve that is not in the model. All seven flows are measured and the leak-free model is used; reconcile 200 simulated samples and rank the bias and leak hypotheses with the GLR test.

Computation.

```
g = glr_test(exact[0], A=B, leaks=True)
print(g.head(4).to_string(index=False))

```

Example 06_gross/plot_05_model_error:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_05_model_error.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_05_model_error.ipynb)

What we see. The global test rejects in 151 of 200 samples, and on average every meter is adjusted, the fresh feed by +2.0 and the product by −2.3 standard deviations. The GLR test ranks the separator leak first — tied exactly with a bias in the product meter F4.

The tie is not a weakness of the test but a property of the plant. The product F4 leaves the separator and goes nowhere else, so “the product meter reads 6kg∕h too low” and “6kg∕h leave the separator by another route” change the balances in exactly the same way: both make F3−F4−F5 equal to +6. The two-sided GLR statistic is the same for both explanations; the sign of the estimated magnitude tells the direction (here −8.0 for a bias of F4, a meter reading low). A leak in a unit is indistinguishable from a bias in any meter whose stream connects the unit only with the environment; only a second, independent product measurement or a physical inspection can decide.

Lesson. A leak in a unit is indistinguishable from a bias in a meter whose stream connects the unit only with the environment; the structure of the plant, not the test, sets this limit.

Crowe and co-workers designed an example to show how a leak can be told apart from a biased meter [[2](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@crowe1983)], and it is a good check of the GLR test with leak hypotheses.



Example 6.8 An unsuspected leak in three units in series

Task. Three units in series carry a flow of 100 units, and the second one loses 5 units through a leak that is not in the model: the true flows are 100, 100, 95 and 95, the measurements 98.5, 101.0, 96.5 and 95.5, all with unit variance (Example 2 of Crowe et al.). Compute the imbalance of every envelope of units with its standardised value, reconcile with the model without the leak, and test biases and leaks with the GLR test.

Computation.

```
from datareconciliation.benchmarks import crowe_leak_example

net2, d2 = crowe_leak_example()
A2 = net2.incidence()
y2, s2 = d2["measured"].to_numpy(), d2["sigma"].to_numpy()
units = ["U1", "U2", "U3"]
for env in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]:
    row = A2[list(env)].sum(axis=0)          # balance of the envelope
    e = row @ y2
    print(f"envelope {’+’.join(units[k] for k in env):9s} imbalance "
          f"{e:5.1f}  |z| = {abs(e) / np.sqrt(row @ (s2**2 * row)):.2f}")
r2 = reconcile_linear(A2, y2, s2, names=net2.stream_names)
print(f"global test {global_test(r2)[’statistic’]:.2f}, "
      f"reconciled {np.round(r2.x_hat, 3)}")
print(glr_test(r2, A=A2, leaks=True)[["type", "location", "statistic",
                                      "magnitude"]].round(3).to_string())
A3 = np.column_stack([A2, [0, -1, 0]])       # the leak as a stream
m3 = np.r_[np.ones(4, bool), False]
r3 = reconcile_linear(A3, np.r_[y2, np.nan], np.r_[s2, np.nan], measured=m3)
print(f"with the leak: {np.round(r3.x_hat, 2)}, "
      f"global test {global_test(r3)[’statistic’]:.3f}")

```

Example 06_gross/plot_06_classics:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_06_classics.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_06_classics.ipynb)

What we see. The envelope imbalances and their standardised values are those of the paper: every envelope that contains the second unit and not the first has an imbalance above 1.96 (3.18 for U2, 3.89 for U2+U3), which already hints at a leak. Reconciling with the leak-free model sets all four flows to 97.875 and leaves a global statistic of 17.69. The GLR test ranks a leak from unit 2 first (T=14.06, estimated loss 3.75), ahead of a bias in F2 (13.02). Adding the leak as an unmeasured outflow of unit 2 gives the reconciled flows 99.75, 99.75, 96.0 and 96.0 of Crowe’s Table 2 and a global statistic of 3.625 (3.63 in the paper), well within the 5-percent value 5.99 for the two remaining degrees of freedom.

Lesson. Leaks and biases compete in the same test. Here the leak wins narrowly, and the margin, not just the winner, belongs in the report: with a little more noise the bias in F2 would explain the data almost as well.

Model it. If the leak is known to exist, it is a stream: adding an unmeasured column from the separator to the environment restores an exact model, and reconciliation estimates the leak. The same device covers unmetered drains, flare losses and accumulation in tanks.

Give it an uncertainty. When a balance is known to be approximate without a known cause, the model error can be treated as a random variable with covariance Σδ, so that it competes with the measurement errors on equal terms:

| min⁡x,δ(y−x)TΣ−1(y−x)+δTΣδ−1δsubject toAx=c+δ. | (6.7) |
|---|---|

The solution has the form ([4.3](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-38002r3)) with V=AΣAT+Σδ: the reconciled values satisfy the balances only up to the estimated model error, and the residual covariance includes it, so the tests no longer blame the meters for it.



Example 6.9 Modelling the leak or loosening the balance

Task. Treat the relief-valve leak of example [6.7] in the two ways just described: add it as an unmeasured stream from the separator to the environment, or give the separator balance a standard deviation of 4kg∕h.

Computation.

```
B_leak = np.column_stack(
    [B, [0, 0, -1, 0]]
)  # unmeasured leak stream from S1 to the environment
r_leak = [
    reconcile_linear(
        B_leak,
        np.r_[y, np.nan],
        np.r_[sigma, 1.0],
        np.r_[np.ones(7, bool), False],
    )
    for y in Y
]
print(
    "leak estimate: %.2f +- %.2f kg/h"
    % (np.mean([r.x_hat[-1] for r in r_leak]), r_leak[0].std_hat[-1])
)
r_soft = [
    reconcile_linear(B, y, sigma, model_cov=[0.0, 0.0, 4.0, 0.0])
    for y in Y
]
print(
    "global test with model uncertainty rejects in %d of 200 samples"
    % sum(global_test(r)["gross_error"] for r in r_soft)
)

```

Example 06_gross/plot_05_model_error:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_05_model_error.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/06_gross/plot_05_model_error.ipynb)

What we see. With the leak in the model, reconciliation estimates it at 5.9 ± 1.8kg∕h on average. Giving the separator balance a standard deviation of 4kg∕h reduces the rejections of the global test from 151 to 17 of 200. The price is a weaker separator balance: what it can no longer check, it can no longer correct. In the material-flow-analysis community, where balances of whole economies are reconciled, such uncertain constraints are standard [[8](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@cencic2016)].

Lesson. The practical rule is to suspect the model whenever the adjustments are systematic: the same meters adjusted in the same direction sample after sample, as in fig. [5.2](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-51046r2). Random gross errors come and go; model errors stay.

In a nutshell: Gross errors, non-Gaussian errors and model errors

1.
Reconcile and compute the global test γ=rTV−1r against χν2; if it passes, stop.

2.
Locate: measurement test za,j=aj∕Wjj with a Šidák-corrected level; GLR to compare biases with leaks.

3.
Identify by serial elimination; report equivalent sets as sets, and beware of masking.

4.
If outliers are frequent, reconcile robustly (Huber, Cauchy) by IRLS and read the final weights; robustness needs redundancy.

5.
If the adjustments are systematic, suspect the model: add the missing stream, or give the uncertain balance a covariance Σδ.

Where we go next. All tests of this chapter assumed a plant at steady state. Real plants move: inventories fill and drain, and a steady-state balance then blames the meters for the accumulation. Chapter [7](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-740007) extends reconciliation to moving systems.
