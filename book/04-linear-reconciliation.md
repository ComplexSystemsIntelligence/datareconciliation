# 4 Linear reconciliation

> Linear constraints are the core of reconciliation: total mass balances are linear, and every nonlinear problem of the next chapter is solved as a sequence of linear ones.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html

## Chapter 4
Linear reconciliation

Linear constraints are the core of reconciliation: total mass balances are linear, and every nonlinear problem of the next chapter is solved as a sequence of linear ones. This chapter derives the estimator twice, first when every variable is measured and then when some are not, and reads its results: the reconciled values, their covariance, the gain in precision and its limits. It then shows that principal component analysis solves the same problem when the model is not known, and closes by placing reconciliation among optimisation problems, from the closed-form solution to bounded and nonlinear programs.

| Question | What are the most probable values of all variables, given the measurements and linear constraints? |
|---|---|
| Given | Measurementsywith covarianceΣ; constraintsAxx+Auu=c |
| Assumptions | Errors with zero mean and known covariance; exact constraints (assumptions A1, A2, A5 of table [2.1](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-17001r1)) |
| Result | Reconciledx^, estimatedu^, their covariance, the class of every variable |
| In the package | reconcile, reconcile_linear, project, classify |
|  |

### 4.1 The problem

Reconciliation chooses, among all values that satisfy the model, the ones closest to the measurements, with distance measured in units of the measurement uncertainty:

| min⁡x,u(y−x)TΣ−1(y−x)subject toAxx+Auu=c. | (4.1) |
|---|---|

The objective is the squared Mahalanobis distance between the measurements and the estimates; under Gaussian errors it is −2 times the log-likelihood up to a constant, so the solution is the maximum-likelihood estimate. The unmeasured variables u do not appear in the objective: they are free to take whatever values the constraints require. The problem dates back to Kuehn and Davidson [[3](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kuehn1961)], who formulated it for the material balance of a refinery, and its solution with unmeasured variables to Mah, Stanley and Downing [[26](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@mah1976)] and Crowe, Garcia Campos and Hrymak [[2](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@crowe1983)].

### 4.2 All variables measured

When every variable is measured, the constraints are Ax=c and the problem is a quadratic objective with linear equality constraints. With Lagrange multipliers λ,

| L(x,λ)=(y−x)TΣ−1(y−x)+2λT(Ax−c), | (4.2) |
|---|---|

and setting the derivative with respect to x to zero gives x=y−ΣATλ. Substituting into the constraints yields AΣATλ=Ay−c, so

| x^=y−ΣATV−1(Ay−c),V=AΣAT. | (4.3) |
|---|---|

The vector r=Ay−c is the constraint residual or imbalance of the measurements and V its covariance; the correction is the residual mapped back to the measurements by the gain K=ΣATV−1. Three properties follow directly.

- The reconciled values satisfy the constraints exactly: Ax^=Ay−AΣATV−1r=c.
- They are unbiased: 𝔼[x^]=x, because 𝔼[r]=0 when Ax=c and 𝔼[𝜀]=0.
- Their covariance is smaller than that of the measurements:

| Σ^=cov⁡(x^)=Σ−ΣATV−1AΣ, | (4.4) |
|---|---|

and the subtracted term, which is the covariance W of the adjustments a=y−x^, is positive semidefinite.

Geometry. Every reconciliation has a simple geometric picture, seen best with two meters.



Example 4.1 The geometry of reconciliation

Task. Two meters measure the same flow, so the true values lie on the line x1=x2. Reconcile the measurement (101.5, 97.0), first with equal uncertainties and then with a second meter half as precise; then reconcile two hundred simulated measurement pairs and compare the spread before and after.

Computation.

```
A = np.array([[1.0, -1.0]])  # x1 - x2 = 0
sigma = np.array([1.0, 2.0])  # meter 2 is half as precise
y = np.array([101.5, 97.0])
res = reconcile_linear(A, y, sigma, names=["x1", "x2"])
print(res.x_hat.round(2), res.std_hat.round(2))

```

Example 04_linear/plot_01_geometry:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_01_geometry.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_01_geometry.ipynb)

What we see. Figure [4.1] shows the simplest case: two meters on the same flow, so that the true values lie on the line x1=x2. The measurement (101.5, 97.0) is off the line. Reconciliation moves it onto the line along the shortest path in the metric of Σ−1: the reconciled point is where the smallest uncertainty ellipse centred at the measurement touches the line. With equal uncertainties the path is perpendicular to the line. When the second meter is half as precise (σ2=2σ1), the ellipse is stretched along x2 and the path tilts: both meters are corrected to 100.6kg∕h, the precise one by 0.9 and the imprecise one by 3.6, four times as much, because its variance is four times as large. Every reconciliation in this book, however many variables it has, is this picture in more dimensions: an orthogonal projection onto the constraint surface in the metric defined by the inverse covariance.

![Figure 4.1](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/04_linear/plot_01_geometry_1.png)

Figure 4.1. Two meters of the same flow. The measurement (vermilion) is projected onto the model linex1=x2along the shortest path in units of uncertainty; the reconciled point (blue) is where the uncertainty ellipse touches the line. Left: equal uncertainties; right: the second meter is half as precise and is corrected four times as much.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_01_geometry.ipynb)[Example `plot_01_geometry.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_01_geometry.html)

Computation.

```
rng = np.random.default_rng(2)
Y = 100 + rng.normal(0, sigma, (200, 2))
X = np.array([reconcile_linear(A, yy, sigma).x_hat for yy in Y])
print(
    "std of meter 1, meter 2, reconciled:",
    Y.std(0).round(2),
    X[:, 0].std().round(2),
)

```

Example 04_linear/plot_01_geometry:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_01_geometry.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_01_geometry.ipynb)

What we see. Figure [4.2] adds the statistical view. Two hundred measurement pairs scatter in an ellipse around the true value; after reconciliation all of them lie on the line, and their spread along it is 0.91kg∕h, smaller than the 1.0 and 2.0kg∕h of the two meters. This is the weighted mean of section [2.6](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-220002.6): for two measurements of one quantity, reconciliation and inverse-variance weighting coincide.

![Figure 4.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/04_linear/plot_01_geometry_2.png)

Figure 4.2. Two hundred measurement pairs (vermilion) and their reconciled values (blue), with the projection paths of sixty of them. Reconciliation collapses the two-dimensional cloud onto the line and reduces the spread along it.

Lesson. Reconciliation is a projection onto the model in the metric of the measurement uncertainty: the less precise meter travels farther, and the projected cloud is narrower than the original in every direction the model allows.

### 4.3 Unmeasured variables: the projection method

With unmeasured variables the constraints Axx+Auu=c contain unknowns that the objective does not penalise. The method of Crowe, Garcia Campos and Hrymak [[2](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@crowe1983)] eliminates them before reconciling. Let P be a matrix whose rows span the left null space of Au, so that PAu=0. Multiplying the constraints by P removes u:

| PAxx=Pc. | (4.5) |
|---|---|

These projected constraints contain only measured variables, and problem ([4.1]) reduces to the fully measured case with A:=PAx and c:=Pc; equations ([4.3]) and ([4.4]) apply unchanged. A convenient P comes from the QR decomposition of Au: if AuΠ=[Q1Q2] [R10] with a column permutation Π and rank ⁡R1= rank ⁡Au, then P=Q2T. Once x^ is known, the unmeasured variables follow from the original constraints,

| u^=Au+(c−Axx^),cov⁡(u^)=Au+AxΣ^AxT(Au+)T, | (4.6) |
|---|---|

where Au+ is the pseudo-inverse. The estimate is unique for the observable unmeasured variables; for the unobservable ones any value would do, and they are reported as unknown. Figure [4.3] summarises the procedure, and the classification of section [3.5](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-290003.5) reappears in it: a measured variable is redundant exactly when its column of PAx is not zero, and an unmeasured variable is observable exactly when it has a zero component in every vector of the null space of Au [[24](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@crowe1989)].

![Figure 4.3](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web15x.svg)

Figure 4.3. Linear reconciliation with unmeasured variables. The projection eliminates the unmeasured variables and yields the classification as a by-product; the measured variables are reconciled against the projected constraints and the observable unmeasured variables computed from the result.

The teaching plant. The projection method is now applied to the running example.



Example 4.2 The teaching plant with five meters

Task. Five meters, on F1, F2, F3, F4 and F6, measure the plant; the bottoms F5 and the purge F7 are not measured. This is meter set (d) of fig. [3.4](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-30024r4): F5 and F7 are observable, F4 is nonredundant, the other four meters are redundant. Project the balances, reconcile one simulated set of measurements and estimate the unmeasured flows.

Computation.

```
P = project(net.incidence(), net.mask(meters))
print(pd.DataFrame(P.G, columns=meters).round(3))

```

Example 04_linear/plot_02_partially_measured:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_02_partially_measured.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_02_partially_measured.ipynb)

What we see. The QR decomposition returns an orthonormal basis of the space spanned by the mixer balance F1+F6−F2=0 and the reactor balance F2−F3=0; its first row is their sum, its second a combination as well. The basis is not unique, but the space is, and so is the reconciled result. The separator and splitter balances contain the unmeasured flows and drop out. The column of F4 is zero: the product meter is nonredundant. One set of measurements and its reconciliation:

Computation.

```
res = reconcile(net, {s: y[s] for s in meters}, sigma)
print(
    res.to_frame()[
        ["measured", "sigma", "reconciled", "sigma_hat", "status"]
    ].round(2)
)
print("balances closed:", np.allclose(net.incidence() @ res.x_hat, 0))

```

Example 04_linear/plot_02_partially_measured:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_02_partially_measured.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_02_partially_measured.ipynb)

Table 4.1. One reconciliation of the teaching plant with five meters (kg/h). The reconciled values close every balance; the redundant meters are corrected and gain precision, the nonredundant F4 is not touched, F5 and F7 are computed.

| Stream | Measured | σ | Reconciled | σ^ | Class |
|---|---|---|---|---|---|
| F1 fresh feed | 99.02 | 1.5 | 99.83 | 1.27 | redundant |
| F2 reactor feed | 179.56 | 2.5 | 180.74 | 1.38 | redundant |
| F3 reactor effluent | 184.16 | 2.5 | 180.74 | 1.38 | redundant |
| F4 product | 92.79 | 1.2 | 92.79 | 1.20 | nonredundant |
| F5 bottoms | — | — | 87.95 | 1.83 | observable |
| F6 recycle | 79.99 | 1.6 | 80.91 | 1.32 | redundant |
| F7 purge | — | — | 7.04 | 1.75 | observable |

What we see. Table [4.1] and fig. [4.4] show the result. The two reactor meters disagreed by 4.6kg∕h; the reconciled values agree, at 180.74, and the disagreement has been shared between them and passed on, through the mixer balance, to F1 and F6. The product meter F4 is unchanged, as a nonredundant measurement must be. The purge is estimated at 7.04kg∕h with a standard deviation of 1.75: it is computed as the small difference F1 − F4 of two large flows, and inherits their uncertainty.

![Figure 4.4](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/04_linear/plot_02_partially_measured_1.png)

Figure 4.4. The reconciled and estimated flows of the teaching plant (kg/h). Instrument bubbles mark the five measured streams; F5 and F7 are computed from the reconciled measurements.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_02_partially_measured.ipynb)[Example `plot_02_partially_measured.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_02_partially_measured.html)

Lesson. The projection splits the work: the reduced constraints correct the redundant meters, the remaining balances compute the unmeasured flows, and a nonredundant meter passes through unchanged. A small flow computed from large ones inherits their uncertainty.

Two classical examples. The projection method of this section was introduced by Crowe, Garcia Campos and Hrymak [[2](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@crowe1983)], who tested it on an example of Ripps; Narasimhan and Jordache use the heat exchanger with a bypass of example [3.3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-34002r3) as the running example of their book [[1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan1999)]. Both are reproduced here with the published data, so that the package can be checked against the originals.



Example 4.3 The bypass process and Ripps’ example

Task. Reconcile the six measured flows of the bypass process with unit variances (Table 1-1 of Narasimhan and Jordache). Then reconcile the example of Ripps as Crowe and co-workers did: one unit with four streams of known composition, three component balances Bx=0 whose coefficients are the mass fractions, measurements 0.1850, 4.7935, 1.2295 and 3.8800 with variances 2.89⋅10−4, 2.50⋅10−3, 5.76⋅10−4 and 4.0⋅10−2; test the result and, if the test fails, delete one measurement at a time.

Computation. The bypass process:

```
from datareconciliation import global_test, reconcile_linear
from datareconciliation.benchmarks import heat_exchanger_bypass

net, data = heat_exchanger_bypass()
res = reconcile_linear(net.incidence(), data["measured"].to_numpy(),
                       np.ones(6), names=net.stream_names)
tab = data.assign(reconciled=res.x_hat, sd=res.std_hat).round(2)
print(tab.T.to_string())

```

Example 04_linear/plot_06_classics:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_06_classics.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_06_classics.ipynb)

Ripps’ example, with deletion of one measurement at a time:

```
from datareconciliation import measurement_test
from datareconciliation.benchmarks import ripps_example

B, d = ripps_example()
y, s = d["measured"].to_numpy(), d["sigma"].to_numpy()
full = reconcile_linear(B, y, s, names=list(d.index))
g = global_test(full)
print(f"global test {g[’statistic’]:.2f} (critical {g[’critical’]:.2f})")
print("measurement test:", measurement_test(full)["z"].round(2).to_list())
for j in range(4):                    # delete one measurement at a time
    m = np.arange(4) != j
    r = reconcile_linear(B, y, s, measured=m, names=list(d.index))
    print(f"x{j + 1} deleted: global test "
          f"{global_test(r)[’statistic’]:.2f} "
          f"(critical {global_test(r)[’critical’]:.2f}),"
          f" estimates {np.round(r.x_hat, 4)}")

```

Example 04_linear/plot_06_classics:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_06_classics.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_06_classics.ipynb)

What we see. The bypass flows are reconciled to 100.22, 64.50, 35.72, 64.50, 35.72 and 100.22, exactly Table 1-1 of the book; every reconciled flow has a standard deviation of 0.58 instead of 1. In Ripps’ example the global test rejects (8.36 against 7.81 with three degrees of freedom, as in Crowe’s Table 1). The measurement tests of x2 and x3 are both large, 2.73 and 2.63, and do not decide; deleting the measurements in turn does. Without x2 the remaining three pass easily (0.91 against 5.99), without x3 they pass less convincingly (1.46), without x1 or x4 they still fail. With x2 deleted the estimates are 0.1751, 5.0767, 1.2254 and 4.0263, within 0.7 percent of the true values of Ripps’ simulation (fig. [4.5]); Crowe reports 5.0766 for x2, a difference in the last digit that he attributes to the ill-conditioning of the problem.

![Figure 4.5](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/04_linear/plot_06_classics_1.png)

Figure 4.5. Deviation from Ripps’ true values of the measurements (grey), of the estimates with all four measurements (orange) and with the biased x2 deleted (blue). With one degree of freedom left, the reconciled values are proportional to each other, so all four estimates share the error of the one bad measurement.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_06_classics.ipynb)[Example `plot_06_classics.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_06_classics.html)

Lesson. A gross error in one measurement spoils every estimate when the problem has few degrees of freedom: with three balances in four variables all reconciled values are proportional, and the 5-percent error of x2 is passed on to all four. Comparing the global test after deleting each candidate is a sharper tool than comparing the measurement tests, a strategy developed in chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006).

### 4.4 How much precision is gained



Example 4.4 Predicted and simulated precision

Task. Predict the standard deviations of the reconciled and estimated flows of the teaching plant with five meters from equation ([4.4]), and check the prediction by reconciling 5000 simulated measurement sets.

Computation.

```
net, x_true = teaching_plant()
meters = ["F1", "F2", "F3", "F4", "F6"]
sigma = {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6}
Y = make_measurements(
    x_true, [sigma.get(s, 1.0) for s in net.stream_names], n=5000, seed=11
)
X = np.array(
    [
        reconcile(net, {s: row[s] for s in meters}, sigma).x_hat
        for _, row in Y.iterrows()
    ]
)
theory = reconcile(net, {s: x_true[s] for s in meters}, sigma).std_hat
for name, emp, th in zip(net.stream_names, X.std(axis=0), theory):
    print(f"{name}: simulated {emp:.3f}  theoretical {th:.3f}")
print(
    "largest bias of the estimates:",
    np.abs(X.mean(0) - x_true.to_numpy()).max().round(3),
)

```

Example 04_linear/plot_03_precision:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_03_precision.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_03_precision.ipynb)

What we see. Equation ([4.4]) predicts the precision of every reconciled value from the model and Σ alone, before any data arrive, which is why it is the basis of sensor-network design in chapter [9](https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html#x13-850009). Figure [4.6] checks the prediction by reconciling five thousand independent measurement sets: the simulated standard deviations agree with the theoretical ones to within one percent, and the means agree with the true values to within 0.02kg∕h, as unbiasedness requires.

![Figure 4.6](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/04_linear/plot_03_precision_1.png)

Figure 4.6. Standard deviations of the measured flows (grey), of the reconciled and estimated flows predicted by equation ([4.4]) (blue) and found in 5000 simulations (vermilion). The redundant meters gain 15 to 45 percent; the nonredundant F4 gains nothing.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_03_precision.ipynb)[Example `plot_03_precision.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_03_precision.html)

What we see. The gain is not uniform, and the pattern explains what redundancy buys. The two reactor meters have the largest variance and gain the most, 45 percent, because each is checked by the other and by the mixer balance. The fresh-feed and recycle meters gain 15 and 18 percent. The product meter gains nothing. The unmeasured purge has a standard deviation of 1.75kg∕h, a quarter of its value; a direct purge meter, even a poor one, would make the purge redundant with F1 and F4 and improve all three. The general rule is that reconciliation improves a variable in proportion to how much independent information the rest of the system carries about it.

Lesson. The precision of a reconciliation is known before the first measurement arrives; this is what makes the design of measurement networks in chapter [9](https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html#x13-850009) possible.

Correlated errors and wrong weights. Equation ([4.3]) holds for any positive definite Σ, including correlated errors. Correlation changes which meters move: in the balance x1=x2 with a third meter x3 that appears in no constraint, y=(4,2,0), unit variances and a covariance of 0.5 between the errors of meters 1 and 3, the reconciled x^3=−0.5. The third meter is structurally nonredundant, yet its value changes, because the adjustment of meter 1 tells something about its error. The solver checks that Σ is finite, symmetric and positive semidefinite and refuses it otherwise. If Σ is wrong, the estimate remains unbiased, since the constraints are still satisfied by the truth, but it is no longer the most precise, and the covariance ([4.4]) computed with the wrong Σ is no longer the true covariance. The tests of chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) rely on that covariance, so a wrong Σ shows up first as a wrong rate of alarms; the variance estimation of section [2.5](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-180002.5) is the remedy.

### 4.5 The PCA view

Principal component analysis (PCA) approaches the same problem from the data side. Suppose the model is unknown but many samples are available. The true flows of the teaching plant satisfy four balances, so they vary only in a three-dimensional subspace of the seven-dimensional space of flows; the measurement errors spread the samples in all seven directions. After scaling every variable by its error standard deviation, z=Σ−1∕2y, the noise is isotropic with unit variance, and the covariance of the scaled data has three eigenvalues that contain the process variation and four that equal one, the noise level. The eigenvectors of the three large eigenvalues span the subspace in which the true values move; the four others span its orthogonal complement, which is the row space of the scaled constraint matrix AΣ1∕2. Projecting a scaled sample onto the leading subspace,

| z^=WWTz, | (4.7) |
|---|---|

is then exactly the reconciliation ([4.3]) with the learned constraints: PCA with the right scaling is reconciliation with a model estimated from data [[21](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan2008), [27](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan2015)].



Example 4.5 PCA finds the balances of the teaching plant

Task. Simulate 1000 samples of the teaching plant with varying feed, recycle and purge fraction, scale them by the error standard deviations, and compare the subspace of the four smallest eigenvalues with the true balances; reconstruct the purge by PCA and compare it with its reconciled value.

Computation.

```
Z = (Y - Y.mean(0)) / sigma  # scale by the error standard deviations
evals, evecs = np.linalg.eigh(np.cov(Z, rowvar=False))
evals, evecs = evals[::-1], evecs[:, ::-1]
print("eigenvalues:", evals.round(2))
W_res = evecs[
    :, 3:
]  # four smallest: the learned constraints (scaled space)
A_learned = (
    W_res / sigma[:, None]
).T  # back to the original variables: A_learned @ x = const
angles = np.degrees(subspace_angles(A_learned.T, B.T))
print(
    "largest angle between learned and true constraint spaces: %.2f degrees"
    % angles.max()
)

```

Example 04_linear/plot_04_pca_view:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_04_pca_view.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_04_pca_view.ipynb)

What we see. Figure [4.7] confirms this on 1000 samples of the teaching plant with varying feed, recycle and purge fraction. The eigenvalues of the scaled covariance are 91.4, 32.1 and 8.6 for the three process directions and 1.12, 1.04, 1.00 and 0.94 for the four noise directions. The constraint space learned from the four small eigenvectors differs from the row space of the true incidence matrix by at most 3.2 degrees, and the PCA reconstruction of the purge agrees with its reconciled value to within 0.45kg∕h over 200 samples; the remaining difference is the estimation error of the learned subspace, which shrinks as the data grow.

![Figure 4.7](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/04_linear/plot_04_pca_view_1.png)

Figure 4.7. Left: eigenvalues of the covariance of the scaled plant data; three process directions stand out above the unit noise level, four do not. Right: the purge F7 reconstructed by PCA against the value reconciled with the true balances, for 200 samples.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_04_pca_view.ipynb)[Example `plot_04_pca_view.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_04_pca_view.html)

Lesson. With correctly scaled data, PCA and reconciliation see the same geometry: the small eigenvalues are the balances. Without the error variances the scaling is wrong, and so are the learned balances.

The correspondence has two practical consequences, developed in chapter [11](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10400011). It gives a way to learn balances from data when the model is unknown or uncertain, and it shows what PCA needs to do this correctly: the error variances, because unscaled PCA treats a large true variation and a large measurement error alike. The iterative PCA of Narasimhan and Shah estimates the variances and the constraints together [[21](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan2008)].

### 4.6 Reconciliation as an optimisation problem

The closed-form solution ([4.3]) exists because the problem has a quadratic objective and only linear equality constraints. Real problems leave this class quickly, and the solver has to follow. Figure [4.8] orders the problem classes met in this book.

![Figure 4.8](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web16x.svg)

Figure 4.8. The ladder of reconciliation problems and the Python tools that solve them. Each step adds a feature of real plants and costs the closed form of the step above.

The first step is already needed for linear balances. Nothing in ([4.3]) prevents a negative flow, and a small flow computed as the difference of large ones is often estimated negative.



Example 4.6 A small purge near its bound

Task. Run the teaching plant with a purge of 0.8kg∕h instead of 8; the purge is computed as F1 − F4 with a standard deviation of 1.75kg∕h, and in 127 of 400 samples, about a third, its closed-form estimate is negative. Adding the bounds x≥0, u≥0 turns the problem into a quadratic program with inequality constraints, which the package solves only when the closed-form solution violates a bound:

Computation.

```
net, x = teaching_plant()
x = x.copy()
x["F7"], x["F5"], x["F4"] = 0.8, 80.8, 99.2  # low purge, still balanced
assert net.is_consistent(x.to_numpy())
meters = ["F1", "F2", "F3", "F4", "F6"]
sigma = {"F1": 1.5, "F2": 2.5, "F3": 2.5, "F4": 1.2, "F6": 1.6}
Y = make_measurements(
    x, [sigma.get(s, 1.0) for s in net.stream_names], n=400, seed=3
)
free, bounded, active = , , 0
for _, row in Y.iterrows():
    y = {s: row[s] for s in meters}
    free.append(reconcile(net, y, sigma).x_hat)
    r = reconcile(net, y, sigma, bounds=(0.0, np.inf))
    bounded.append(r.x_hat)
    active += "F7" in r.info["active"]
free, bounded = np.array(free), np.array(bounded)
print(
    "negative purge estimates without bounds: %d of %d"
    % ((free[:, 6] < 0).sum(), len(free))
)
print(
    "bound active on F7: %d; smallest bounded estimate %.3f"
    % (active, bounded[:, 6].min())
)

```

Example 04_linear/plot_05_bounds:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_05_bounds.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_05_bounds.ipynb)

![Figure 4.9](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/04_linear/plot_05_bounds_1.png)

Figure 4.9. Estimates of a small purge flow (true value 0.8kg∕h, dashed) in 400 samples. The closed-form estimate (grey) is negative in about a third of the samples; with non-negativity bounds (blue) these samples are put on the bound.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/04_linear/plot_05_bounds.ipynb)[Example `plot_05_bounds.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_05_bounds.html)

What we see. The bounds make every estimate physically meaningful, but fig. [4.9] shows their price: the bounded estimator piles the negative estimates up at zero and is therefore biased upwards for flows near their bound, and its covariance is no longer given by ([4.4]). A bound that is active often is a sign that the variable is poorly determined, and the better remedy is a meter.

Lesson. A bound that is active often signals a poorly determined variable; the better remedy is a meter.

The general tools for the higher steps of the ladder are the sequential quadratic programming (SQP) and the interior-point methods; SciPy provides both for problems of moderate size [[28](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@virtanen2020)], and IPOPT [[29](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@wachter2006)], accessible through Pyomo [[30](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@hart2011)] or CasADi [[31](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@andersson2019)], solves large sparse problems with exact derivatives. Chapter [5](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-470005) uses them.

In a nutshell: Linear reconciliation

1.
Write the constraints as Axx+Auu=c and choose Σ.

2.
Project: P=Q2T from the QR decomposition of Au; classify the variables from PAx and the null space of Au.

3.
Reconcile: x^=y−ΣATV−1(Ay−c) with A=PAx, c:=Pc, V=AΣAT.

4.
Estimate the observable unmeasured variables: u^=Au+(c−Axx^).

5.
Report Σ^=Σ−ΣATV−1AΣ and the residuals for the tests of chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006).

6.
If a bound is violated, solve the bounded quadratic program instead.

Where we go next. The estimator of this chapter assumed linear constraints. Component and energy balances multiply flows by compositions and temperatures, and equilibria are nonlinear by nature; chapter [5](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-470005) solves these problems as sequences of the linear problem derived here.
