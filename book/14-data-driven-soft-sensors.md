# 14 Data-driven soft sensors

> A soft sensor predicts a quality that is measured rarely, late or expensively from variables that are measured continuously.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/14-data-driven-soft-sensors.html

## Chapter 14
Data-driven soft sensors

A soft sensor predicts a quality that is measured rarely, late or expensively from variables that are measured continuously. Part IV builds soft sensors on the foundations of the first three parts: reconciled inputs, known balances, honest uncertainties. This chapter starts with the purely data-driven sensor, because it is what most plants build first and because its failure modes motivate the rest of the part. It shows how the dynamics of the process enter a regression through delayed inputs and delayed analyser values, why time-ordered data need time-ordered validation, and why the most flexible model is rarely the best one in the future of its training data. The benchmark throughout is the debutanizer column of Fortuna and co-workers.

| Question | How is a data-driven soft sensor built and validated so that its error in operation is known in advance? |
|---|---|
| Given | Historical records of online measurements and of the target quality, in time order |
| Assumptions | The relation between inputs and target stays as it was in the training period; the target is measured often enough to validate the model |
| Result | A dynamic regression model and an estimate of its error on future data |
| In the package | lagged, cross_correlation_delay, chronological_split, BlockedSplit, ForwardSplit, regression_metrics |
|  |

### 14.1 What a soft sensor is for

Quality variables are expensive to measure. A composition is measured by a gas chromatograph that needs minutes to analyse a sample and an hour of maintenance a week; a melt index or a viscosity is measured in the laboratory a few times a shift; an emission is measured by an analyser that drifts and needs calibration gases. Between two values the process runs blind, and a controller that waits for the analyser reacts to disturbances that happened half an hour earlier. A soft sensor, also called an inferential sensor or a virtual analyser, fills the gap with a model that computes the quality from variables measured every second: temperatures, pressures, flows [[15](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@fortuna2007), [74](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kadlec2009)]. Surveys of the process industries find soft sensors among the most common applications of process data, used for monitoring, as a backup of a hardware analyser, and as the controlled variable of a control loop [[82](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kano2010), [83](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@ge2017), [84](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@perera2023)].

Figure [14.1] shows the workflow that the literature converged on [[15](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@fortuna2007), [74](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kadlec2009)]: collect and inspect data, select the inputs and their delays, choose a model structure, fit it, validate it on data it has not seen, and maintain it in operation. The steps are not new; what part IV adds is reconciliation at the points marked in the figure: clean and consistent inputs (chapter [15](https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html#x19-13100015)), balances that structure the model (chapter [16](https://complexsystemsintelligence.github.io/datareconciliation/book/16-hybrid-soft-sensors.html#x20-13600016)), and balance statistics that tell whether the inputs can be trusted in operation (chapters [17](https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html#x21-14100017) and [18](https://complexsystemsintelligence.github.io/datareconciliation/book/18-adaptive-soft-sensors-and-their.html#x22-14600018)).

![Figure 14.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web25x.svg)

Figure 14.1. The workflow of soft-sensor development. Reconciliation enters at the preparation of the data, in the structure of the model, and in operation, where the balances tell whether the inputs can be trusted.

### 14.2 A benchmark: the debutanizer column

The debutanizer column of a refinery in Syracuse, Italy, separates propane and butane from a naphtha stream. The butane content of the bottom product must be kept low, but it is measured by a gas chromatograph installed on the overhead of a downstream column, which reports with a long delay. Fortuna, Graziani and Xibilia published seven online measurements of the column and the analyser values, 2394 samples of 15 minutes, normalised to [0,1]: the top temperature u1, the top pressure u2, the reflux flow u3, the flow to the next process u4, the temperature of the sixth tray u5 and two bottom temperatures u6 and u7 [[15](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@fortuna2007), [85](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@fortuna2005)]. The providers shifted the analyser values by eight samples so that y[t] belongs to the state of the column at time t. In operation the newest available analyser value at time t is therefore y[t−8].



Example 14.1 The debutanizer record

Task. Load the debutanizer data, split them in time into a training and a test half separated by a gap of twelve samples, and compare the two halves.

Computation.

```
X, y = load_debutanizer()  # 2394 samples, normalised to [0, 1]
train, test = chronological_split(len(y), train=0.5, gap=12)
print(X.shape, f"train {len(train)}, test {len(test)} samples")
print(
    f"target: mean {y.iloc[train].mean():.3f} / {y.iloc[test].mean():.3f}, "
    f"std {y.iloc[train].std():.3f} / {y.iloc[test].std():.3f} (train / test)"
)

```

Example 14_datadriven/plot_01_debutanizer:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_01_debutanizer.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/14_datadriven/plot_01_debutanizer.ipynb)

What we see. The record is split in time before anything else is done: the first half for training, the second half, after a gap of twelve samples, for testing. Every later choice — delays, regressors, model structure, hyperparameters — is made on the training half only, so that the test half stays untouched. Figure [14.2] shows why the split matters: the test half varies more than the training half (standard deviation 0.174 against 0.142), and, as section [14.5] will show, its inputs move in combinations the training half rarely saw.

![Figure 14.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/14_datadriven/plot_01_debutanizer_1.png)

Figure 14.2. The debutanizer record: the butane content of the bottom product (top) and two of the seven inputs (bottom). The first half trains the models, the shaded second half tests them.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/14_datadriven/plot_01_debutanizer.ipynb)[Example `plot_01_debutanizer.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_01_debutanizer.html)

Lesson. Split in time before anything else is done; a test half that varies more than the training half is the normal case in a plant, not an accident.

### 14.3 Delays and dynamic regressors

A quality responds to its inputs with transport delays and with the dynamics of the vessels between them. A regression on the current inputs alone cannot represent this. The common remedy is a finite impulse response (FIR) structure: every input enters with a set of past values,

| ŷ[t]=∑j∑k∈Kjbjkuj[t−k]+∑k≥daky[t−k]+b0, | (14.1) |
|---|---|

and, when the analyser values are available with a delay d, the delayed analyser values join the regressors as autoregressive terms; the result is an ARX model [[15](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@fortuna2007)]. The delays Kj can be chosen from the cross-correlation of each input with the target, computed on the training half only. Differencing both series first removes the slow common trends that make every pair of process variables look correlated.



Example 14.2 Delays from cross-correlations

Task. Compute the cross-correlation of each differenced input with the differenced target on the training half, and choose the lags of the regressors from it.

Computation.

```
delays = {}  # chosen on the training half only: the test half stays untouched
for c in X:
    k, r = cross_correlation_delay(
        np.diff(X[c].iloc[train]), np.diff(y.iloc[train]), max_lag=20
    )
    delays[c] = (k, r)
    print(f"{c}: strongest correlation {r[k]:+.2f} at lag {k}")

```

Example 14_datadriven/plot_01_debutanizer:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_01_debutanizer.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/14_datadriven/plot_01_debutanizer.ipynb)

![Figure 14.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/14_datadriven/plot_01_debutanizer_2.png)

Figure 14.3. Cross-correlation of the differenced inputs with the differenced butane content on the training half, as a function of the lag. The tray temperatureu5, the top temperature u1and the bottom temperatures respond with lags of 11 to 13 samples (about three hours).

What we see. The tray temperature u5 (r=−0.37, lag 11) and the top temperature u1 (r=−0.20, lag 13) carry most of the information; the reflux flow u3 acts faster, at lag 9 (fig. [14.3]). The regressors of the following sections therefore contain each input at lags 0 to 14 and the analyser values y[t−8] to y[t−11], built in one call:

Computation.

```
X, y = load_debutanizer()
D = X.assign(y=y)
lags = {
    **{c: range(15) for c in X},
    "y": [8, 9, 10, 11],
}  # analyser values older than its delay
Z = lagged(D, lags)
target = y.loc[Z.index].to_numpy()
Z = Z.to_numpy()
train, test = chronological_split(len(target), train=0.5, gap=12)

```

Example 14_datadriven/plot_02_validation:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_02_validation.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/14_datadriven/plot_02_validation.ipynb)

Lesson. Differencing removes the common slow trends; what remains shows the delays with which each input acts on the quality.

### 14.4 Validation that respects time

Cross-validation estimates the error of a model on data it has not seen by fitting it repeatedly on parts of the data and testing it on the rest. Random K-fold cross-validation assumes that the samples are exchangeable, which process data are not: neighbouring samples are almost copies of each other, so with random folds every test sample has its neighbours in the training set. A model that memorises neighbourhoods — a tree ensemble, a nearest-neighbour model, a large neural network — then reports an error it will never reach in operation [[86](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@bergmeir2012), [87](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@roberts2017)]. Figure [14.4] contrasts the schemes: blocked cross-validation tests on contiguous blocks and removes a gap on both sides of the test block from the training set; forward chaining trains only on the past of each test block, exactly as the model will be used.

![Figure 14.4](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web26x.svg)

Figure 14.4. One fold of three cross-validation schemes. Random folds scatter the test samples among their neighbours; blocked folds test on a contiguous block and leave a gap on both sides; forward chaining trains on the past only.



Example 14.3 Three validation schemes against the future

Task. Apply random folds, blocked folds and forward chaining to the training half of the debutanizer record, with a linear ARX model and with gradient-boosted trees on the same regressors, and compare the estimates with the true error on the test half.

Computation.

```
models = {
    "linear ARX": LinearRegression(),
    "boosted trees": HistGradientBoostingRegressor(
        max_iter=200, learning_rate=0.05, random_state=0
    ),
}
schemes = {
    "random 5-fold": KFold(5, shuffle=True, random_state=0),
    "blocked 5-fold": BlockedSplit(5, gap=20),
    "forward chaining": ForwardSplit(4, gap=20, min_train=0.4),
}
rmse = {}
for name, model in models.items():
    for s, cv in schemes.items():
        folds = list(cv.split(Z[train]))
        pred = np.concatenate(
            [
                clone(model)
                .fit(Z[train][a], target[train][a])
                .predict(Z[train][b])
                for a, b in folds
            ]
        )
        tested = np.concatenate([b for _, b in folds])
        rmse[(name, s)] = regression_metrics(target[train][tested], pred)[
            "RMSE"
        ]
    model.fit(Z[train], target[train])
    rmse[(name, "future (test half)")] = regression_metrics(
        target[test], model.predict(Z[test])
    )["RMSE"]
table = pd.Series(rmse).unstack(0)
print(table.round(3))

```

Example 14_datadriven/plot_02_validation:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_02_validation.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/14_datadriven/plot_02_validation.ipynb)

![Figure 14.5](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/14_datadriven/plot_02_validation_1.png)

Figure 14.5. Root-mean-square error of two soft sensors of the debutanizer as estimated by three cross-validation schemes on the training half, and as measured on the test half. Random folds rank the models the wrong way round.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/14_datadriven/plot_02_validation.ipynb)[Example `plot_02_validation.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_02_validation.html)

What we see. Random folds rate the boosted trees best, with an error of 0.024 against 0.036 for the linear model (fig. [14.5]). On the test half the order is reversed and the gap is wide: 0.176 for the trees, 0.043 for the linear model. Blocked folds (0.076 and 0.041) and forward chaining (0.089 and 0.049) rank the models correctly. Neither estimate is uniformly the closer one: for the linear model the blocked estimate is (0.041 against a test error of 0.043), for the trees forward chaining is (0.089 against 0.176). Even the honest schemes underestimate the error of the trees by a factor of two; the gap has a second cause besides leakage, which the next section shows: the inputs of the test half move into a region the training half rarely visited.

Lesson. Random folds leak the future into training and reward models that memorise neighbours; time-respecting schemes rank the models correctly, though none of them foresees a change of operating region.

Rules for validating a soft sensor

- Never use random folds on time series. Use blocked folds with a gap at least as long as the longest lag in the regressors, or forward chaining.
- Keep a final test period, later than everything used for choosing inputs, lags and hyperparameters, and look at it once.
- Compare with the trivial predictor: the last available analyser value. A soft sensor that does not beat it is not worth deploying.
- Report the error in the units of the quality and next to its specification limits, not only as R2.

### 14.5 From a static regression to a dynamic soft sensor



Example 14.4 Five soft sensors of the debutanizer

Task. Compare five predictors on the test half: the analyser hold, which repeats the newest available analyser value y[t−8]; a static linear regression on the seven current inputs; an FIR regression on the inputs at lags 0 to 14; the ARX model ([14.1]), as a ridge regression with the regularisation chosen by internal cross-validation; and the same ARX regressors in gradient-boosted trees.

Computation.

```
X, y = load_debutanizer()
D = X.assign(y=y)
L = lagged(D, {**{c: range(15) for c in X}, "y": [8, 9, 10, 11]})
t = L.index
target = y.loc[t].to_numpy()
train, test = chronological_split(len(t), train=0.5, gap=12)
cols = {
    "static": [f"{c}[t]" for c in X],
    "FIR": [c for c in L if not c.startswith("y")],
    "ARX": list(L.columns),
}
models = {
    "static": ("static", LinearRegression()),
    "FIR": ("FIR", LinearRegression()),
    "ARX, linear": (
        "ARX",
        make_pipeline(StandardScaler(), RidgeCV(np.logspace(-3, 3, 13))),
    ),
    "ARX, boosted trees": (
        "ARX",
        HistGradientBoostingRegressor(
            max_iter=200, learning_rate=0.05, random_state=0
        ),
    ),
}
pred = {"analyser hold": L["y[t-8]"].to_numpy()[test]}
for name, (c, m) in models.items():
    m.fit(L[cols[c]].to_numpy()[train], target[train])
    pred[name] = m.predict(L[cols[c]].to_numpy()[test])
scores = pd.DataFrame(
    {k: regression_metrics(target[test], p) for k, p in pred.items()}
).T
print(scores.round(3))
inside = (target[test] >= target[train].min()) & (
    target[test] <= target[train].max()
)
print(
    f"{inside.mean():.0%} of the test targets lie inside the training range;"
)
for k in ("ARX, linear", "ARX, boosted trees"):
    e = pred[k] - target[test]
    print(
        f"  {k}: RMSE {np.sqrt(np.mean(e[inside] ** 2)):.3f} inside, "
        f"{np.sqrt(np.mean(e[~inside] ** 2)):.3f} outside; "
        f"predictions span {pred[k].min():.2f}-{pred[k].max():.2f} "
        f"(training targets {target[train].min():.2f}-{target[train].max():.2f})"
    )
U = X.loc[t].to_numpy()  # the seven current inputs
domain = ApplicabilityDomain(n_components=5, alpha=0.01).fit(U[train])
print(
    f"inputs outside the training domain: "
    f"{1 - domain.coverage(U[train]):.0%} of training, "
    f"{1 - domain.coverage(U[test]):.0%} of test samples"
)

```

Example 14_datadriven/plot_03_models:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_03_models.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/14_datadriven/plot_03_models.ipynb)

Table 14.1. Soft sensors of the butane content of the debutanizer, trained on the first half of the record and tested on the second (normalised units).

| predictor | RMSE | R2 | max. error |
|---|---|---|---|
| analyser hold, y[t−8] | 0.110 | 0.60 | 0.47 |
| static regression on u[t] | 0.181 | −0.09 | 0.78 |
| FIR regression, lags 0–14 | 0.142 | 0.33 | 0.46 |
| ARX, linear (ridge) | 0.043 | 0.94 | 0.20 |
| ARX, boosted trees | 0.176 | −0.04 | 0.68 |

What we see. Table [14.1] contains three lessons. First, the inputs alone are poor predictors of this quality in the future: the static regression is worse than predicting the mean (R2<0), and even with fourteen lags the FIR model explains only a third of the variance. Second, the analyser hold, the baseline every soft sensor has to beat, is far better than either. Third, the linear ARX model, which starts from the delayed analyser value and corrects it with what the inputs say has happened since, reduces the error of the hold by a factor of 2.6 (R2=0.94). The soft sensor does what a good operator does: it anticipates the analyser (fig. [14.6]).

![Figure 14.6](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/14_datadriven/plot_03_models_1.png)

Figure 14.6. Three and a half days of the test period: the analyser value shifted to process time (black), the analyser hold that is available in operation (dashed), and the linear and tree-based ARX soft sensors.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/14_datadriven/plot_03_models.ipynb)[Example `plot_03_models.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_03_models.html)

What we see. The boosted trees, fitted to the same regressors, overshoot many peaks of the test period. The reason is not the range of the target: 96 percent of the test values lie within the range of the training values, and the trees are wrong mainly there (an error of 0.180 inside the range against 0.072 outside). The reason is the inputs. A PCA model of the seven training inputs (section [17.4](https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html#x21-14500017.4)) finds 53 percent of the test samples outside the region of the training data, against 5 percent of the training samples. In that region a tree ensemble responds with the piecewise-constant, local structure it learned elsewhere, while the linear model carries over a smooth relation. (Boosting adds trees and could in principle leave the range of the training targets; here its predictions stay within it, 0.06 to 1.00.) This is not an argument against flexible models but against using them where the data do not support them; chapter [17](https://complexsystemsintelligence.github.io/datareconciliation/book/17-monitoring-diagnosis-and-the-applicability.html#x21-14100017) shows how to detect such regions online.

![Figure 14.7](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/14_datadriven/plot_03_models_2.png)

Figure 14.7. Standardised coefficients of the input terms of the linear ARX model, by input and lag. The delayed analyser values carry most of the weight (0.46 fory[t−8]); the input terms correct it; the tray temperatureu5has the largest coefficients, spread over many lags.

What we see. Figure [14.7] shows the coefficients of the input terms. The analyser terms dominate: the coefficient of y[t−8] is 0.46, and those of y[t−9] and y[t−10] are negative (−0.23 and −0.16), so that the model extrapolates the latest trend of the analyser. Among the inputs, the tray temperature u5 contributes over a range of lags, in agreement with the cross-correlations of fig. [14.3]. A coefficient map of this kind is the simplest check that a model has learned something physically plausible; the variable importance in projection (VIP) of a PLS model plays the same role for correlated inputs [[88](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@wold2001)].

Lesson. The trivial predictor is the benchmark; a soft sensor earns its place by anticipating the analyser, and a flexible model is only as good as the region of the inputs its training data cover.

### 14.6 Model families

The literature on data-driven soft sensors is large; reviews organise it by model family [[74](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kadlec2009), [75](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@sun2021), [89](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@survey2024), [90](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@cao2025)]. Linear models — multiple regression, ridge regression, principal component regression and partial least squares (PLS) — remain the workhorses, because they extrapolate predictably, need little data and can be inspected. PLS deals with many correlated inputs, the normal situation with lagged regressors, by regressing on a few latent variables [[88](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@wold2001)]. Nonlinear models — neural networks, Gaussian processes, support vector regression, tree ensembles — capture curvature and interactions, at the price of more data, less transparency and uncertain behaviour outside the training region. Deep architectures add learned dynamics (recurrent and convolutional networks, autoencoders for unlabelled data) and have become the focus of recent research [[75](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@sun2021)]. Gaussian processes and ensembles provide a predictive variance, which is useful in operation if it is calibrated (chapter [15](https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html#x19-13100015)).

Three properties matter more in practice than the family: how the model behaves outside the training data, how its uncertainty is estimated, and how it is maintained. A recent comparison of interpretable and stable soft sensors reached the same conclusion from a different angle [[90](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@cao2025)]. The rest of this part addresses the three in turn.

In a nutshell: Data-driven soft sensors

1.
Build dynamic regressors: inputs at the lags suggested by cross-correlations of differenced series, plus the delayed analyser values when they exist (ARX).

2.
Validate in time order: blocked folds with a gap, or forward chaining, and a final test period in the future of all choices. Random folds overrate flexible models.

3.
Beat the trivial predictor, the last available analyser value; report errors in the units of the quality.

4.
Prefer models whose behaviour outside the training data is predictable; inspect coefficients or VIP scores.

Where we go next. The data-driven models of this chapter took their inputs at face value. Chapter [15](https://complexsystemsintelligence.github.io/datareconciliation/book/15-reconciliation-before-and-beside-the.html#x19-13100015) puts reconciliation in front of and beside the soft sensor: to clean its inputs, to propagate their uncertainty into the prediction, and to guard it against failing meters.
