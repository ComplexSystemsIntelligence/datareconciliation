# 11 Learning models and constraints from reconciled data

> Data-driven models and reconciliation meet in two directions. Reconciliation gives learning better data: inputs with less noise, labels that obey the laws of the plant, and a test of whether new data still look like the training…

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html

## Chapter 11
Learning models and constraints from reconciled data

Data-driven models and reconciliation meet in two directions. Reconciliation gives learning better data: inputs with less noise, labels that obey the laws of the plant, and a test of whether new data still look like the training data. Learning gives reconciliation models where first principles are missing: constraints estimated from data, and predictions that can themselves be reconciled. This chapter follows both directions. It learns the constraints and the error variances from data with iterative PCA, trains an inferential model on reconciled inputs, and makes the predictions of a multi-output model obey the balances. Soft sensors, the inferential models of process industry, appear as one application of this two-way relation.

| Question | How do reconciliation and data-driven modelling help each other? |
|---|---|
| Given | Historical data; a (partial) model or none; a target quality measured in the laboratory |
| Assumptions | The true values satisfy linear (or linearisable) constraints, known or to be learned |
| Result | Learned constraints and error variances; models trained on reconciled data; predictions that obey the balances |
| In the package | PCAConstraints, ReconcilingTransformer, ConstraintProjector, ConformalRegressor |
|  |

### 11.1 Two directions

Figure [11.1] summarises the chapter. Reading it from left to right, reconciliation is a preprocessing and quality layer for learning: it reduces the noise of the inputs, removes the inconsistency of the labels, and provides test statistics that tell when the plant no longer looks like the data the model was trained on. Reading it from right to left, learning supplies what reconciliation needs: the constraints themselves when no balance model is available, the error variances, and models whose predictions enter reconciliation as additional, uncertain measurements, as in section [8.4](https://complexsystemsintelligence.github.io/datareconciliation/book/08-hierarchical-and-multi-scale-reconciliation.html#x12-840008.4).

![Figure 11.1](https://complexsystemsintelligence.github.io/datareconciliation/book/main_web23x.svg)

Figure 11.1. Reconciliation and learning help each other in two directions: reconciliation improves the data that models are learned from and checks their validity; learning provides constraints, variances and predictions to reconcile.

### 11.2 Learning the constraints and the variances

Section [4.5](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-450004.5) showed that principal component analysis of data scaled by the error standard deviations finds the subspace of the constraints, and that projecting onto the complementary subspace is reconciliation. In practice the standard deviations are unknown as well, and the scaling matters: autoscaled PCA, which divides each variable by its total standard deviation, treats a large process variation and a large measurement error alike. Iterative PCA (IPCA) estimates the constraints and the variances together [[21](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan2008)]. Starting from some scaling, it alternates two steps until they agree:

1.
scale the centred data by the current error standard deviations and take the eigenvectors of the m smallest eigenvalues of their covariance as the constraints A;

2.
re-estimate the error variances from the residuals Ay of these constraints by the indirect method of section [2.5](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-180002.5).

Narasimhan and Bhatt showed that, with the error covariance estimated this way, PCA becomes a maximum-likelihood estimator of the constraint model and inherits the statistics of reconciliation [[27](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@narasimhan2015)]. The number of constraints is read from the eigenvalues: those at the noise level, which in the scaled data is one.



Example 11.1 Learning balances and variances with IPCA

Task. Measure the seven flows of the teaching plant for 4000 simulated samples with very different meters — a precise feed meter (σ=0.5kg∕h) and a poor recycle meter (σ=5kg∕h) — and learn the constraints and the error variances with IPCA, without knowing either.

Computation.

```
net, _ = teaching_plant()
B = net.incidence()
N = 4000
feed = 100 + 8 * rng.standard_normal(N)
recycle = 80 + 6 * rng.standard_normal(N)
purge = (0.08 + 0.01 * rng.standard_normal(N)) * feed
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
sigma = np.array(
    [0.5, 2.5, 2.5, 1.2, 1.8, 5.0, 0.6]
)  # a precise feed meter, a poor recycle meter
Y = X + rng.normal(0, sigma, X.shape)

ipca = PCAConstraints(n_constraints=4).fit(Y)
plain = PCAConstraints(n_constraints=4, iterative=False).fit(Y)
for name, model in [("IPCA", ipca), ("autoscaled PCA", plain)]:
    ang = np.degrees(subspace_angles(model.A_.T, B.T)).max()
    err = np.sqrt(np.mean((model.transform(Y) - X) ** 2))
    print(
        f"{name:15s}: largest angle to the true balances {ang:5.2f} deg, RMS "
        f"error {err:.3f} kg/h"
    )
print("estimated sigma:", ipca.noise_std_.round(2), " true:", sigma)
err_true = np.sqrt(
    np.mean(
        (
            np.array(
                [reconcile_linear(B, y, sigma).x_hat for y in Y[:1000]]
            )
            - X[:1000]
        )
        ** 2
    )
)
print(
    "reconciliation with the true model: RMS error %.3f kg/h; raw data %.3f "
    "kg/h"
    % (err_true, np.sqrt(np.mean((Y - X) ** 2)))
)

```

Example 11_learning/plot_01_ipca:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/11_learning/plot_01_ipca.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/11_learning/plot_01_ipca.ipynb)

What we see. IPCA recovers the seven standard deviations within about 15 percent (fig. [11.2]), and its learned constraints are within 6 degrees of the true balances; autoscaled PCA misses them by almost 10 degrees. The decisive number is the error of the reconciled flows. Reconciling with the true balances and the true variances leaves a root-mean-square error of 1.01kg∕h from the 2.47 of the raw data; IPCA, which knew neither the balances nor the variances, reaches 1.03; autoscaled PCA only 1.52. Learned constraints are almost as good as known ones when the scaling is right.

![Figure 11.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/11_learning/plot_01_ipca_1.png)

Figure 11.2. True standard deviations of the seven flow meters (grey) and their estimates by iterative PCA (blue), from 4000 samples and no model.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/11_learning/plot_01_ipca.ipynb)[Example `plot_01_ipca.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/11_learning/plot_01_ipca.html)

Lesson. Data can replace the model, but only if the error variances are estimated with it; scaled correctly, learned balances reconcile almost as well as the true ones.

IPCA has the limits of the indirect method on which it rests: a variance that is small compared with the others in the same constraint cannot be resolved from a finite sample, and the package keeps such estimates at a floor rather than letting them collapse to zero. With the number of constraints chosen correctly, the learned model is linear and of the same form as a balance model; Farsang et al. used such PCA-based constraints to reconcile the inputs of a melt-index soft sensor of a polymerisation plant [[71](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@farsang2015mfi)].

### 11.3 Training on reconciled data

An inferential model predicts a quality that is measured only in the laboratory, from process variables measured online. Its inputs are noisy, and section [10.2](https://complexsystemsintelligence.github.io/datareconciliation/book/10-reconciliation-and-parameter-estimation.html#x14-10100010.2) showed what noisy inputs do to a fitted relation: they flatten it. Reconciling the inputs before they enter the model, in training and in operation, attacks the problem at its source. In scikit-learn this is one more step of a pipeline: ReconcilingTransformer reconciles the measured columns against the balances and passes them on.



Example 11.2 A purity model trained on reconciled flows

Task. The purity of the product of the teaching plant depends on the recycle ratio R=F6∕F1 (an illustrative, simulated relation). Train the same cubic regression on 400 samples with laboratory purities, once on raw and once on reconciled flows, and test both on another 400.

Computation.

```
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

```

Example 11_learning/plot_02_training_data:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/11_learning/plot_02_training_data.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/11_learning/plot_02_training_data.ipynb)

What we see. The ratio of two noisy flows is a noisy input. The same cubic regression is trained on 400 samples with laboratory purities, once on raw and once on reconciled flows, and tested on another 400. With raw flows the test error is 0.164 percentage points; with reconciled flows 0.116, 29 percent lower. Figure [11.3] shows why: the model trained on raw flows learns a relation that is too flat at the ends of the range, the model trained on reconciled flows follows the true curve more closely.

![Figure 11.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/11_learning/plot_02_training_data_1.png)

Figure 11.3. Product purity against the recycle ratio: the true relation (dashed), test samples with the raw ratio (grey), and the relations learned from raw (orange) and from reconciled flows (blue).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/11_learning/plot_02_training_data.ipynb)[Example `plot_02_training_data.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/11_learning/plot_02_training_data.html)

Lesson. Noisy inputs flatten a learned relation (the attenuation of section [10.2](https://complexsystemsintelligence.github.io/datareconciliation/book/10-reconciliation-and-parameter-estimation.html#x14-10100010.2)); reconciled inputs restore it, without any change of the model.

Reconciliation also improves the labels when they are part of a balance, and it supplies two signals that a data-driven model cannot produce for itself: the global test statistic and the standardised adjustments. Appended as features or monitored beside the model, they tell when the inputs are inconsistent with the plant — a failing meter, a new operating regime — and the prediction should not be trusted. Chapter [13](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-11900013) builds on them.

### 11.4 Predictions that obey the balances

A multi-output model that predicts several flows, compositions or energies of a plant knows nothing about the balances that link them, and its predictions do not close them. The cure is reconciliation with the predictions as measurements: project the predictions y^ onto the constraint set Ay=c in the metric of a weight matrix W,

| y~=y^−WAT(AWAT)−1(Ay^−c). | (11.1) |
|---|---|

Chen, Constante Flores and Li built exactly this projection, derived from the optimality conditions of the constrained problem, into the last layer of a neural network, which then satisfies linear constraints by construction [[72](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@chen2024hpinn)]. Physics-informed neural networks that add the balances to the loss as a penalty satisfy them only approximately [[73](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@raissi2019)]. The projection has a property worth stating: if the true values satisfy the constraints, then for every single prediction

| ‖y~−y‖W−1≤‖y^−y‖W−1, | (11.2) |
|---|---|

because ([11.1]) is an orthogonal projection in the W−1 metric onto a set that contains the truth. The projection never makes a prediction worse in this metric.



Example 11.3 Projecting predictions onto the balances

Task. Train a k-nearest-neighbour model to predict the seven flows of the teaching plant from three setpoints, with noisy measured flows as targets (simulated), and project its predictions onto the balances with ([11.1]), using the meter variances as weights.

Computation.

```
net, _ = teaching_plant()
B = net.incidence()
sigma = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])


def plant(n):
    S = np.column_stack(
        [
            rng.uniform(90, 110, n),
            rng.uniform(60, 100, n),
            rng.uniform(0.05, 0.11, n),
        ]
    )
    feed, recycle, purge = S[:, 0], S[:, 1], S[:, 2] * S[:, 0]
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
    return S, X, X + rng.normal(0, sigma, X.shape)


S_tr, _, Y_tr = plant(300)
S_te, X_te, _ = plant(300)
knn = KNeighborsRegressor(10).fit(S_tr, Y_tr)
proj = ConstraintProjector(KNeighborsRegressor(10), B, W=sigma**2).fit(
    S_tr, Y_tr
)
P0, P1 = knn.predict(S_te), proj.predict(S_te)
for name, P in [("k-NN", P0), ("k-NN + projection", P1)]:
    print(
        f"{name:18s}: RMSE per flow "
        f"{np.sqrt(np.mean((P - X_te) ** 2, axis=0)).round(2)},"
        f" largest imbalance {np.abs(P @ B.T).max():.2f} kg/h"
    )
w0 = np.sum(((P0 - X_te) / sigma) ** 2, axis=1)
w1 = np.sum(((P1 - X_te) / sigma) ** 2, axis=1)
print(
    "weighted error increased by the projection in %d of %d test points"
    % ((w1 > w0 + 1e-9).sum(), len(w0))
)

```

Example 11_learning/plot_03_projection:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/11_learning/plot_03_projection.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/11_learning/plot_03_projection.ipynb)

![Figure 11.4](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/11_learning/plot_03_projection_1.png)

Figure 11.4. Test errors of a k-nearest-neighbour model predicting the seven flows of the teaching plant, before (grey) and after (blue) projection onto the balances.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/11_learning/plot_03_projection.ipynb)[Example `plot_03_projection.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/11_learning/plot_03_projection.html)

What we see. Its predictions violate the balances by up to 3kg∕h. After the projection with the meter variances as weights the balances close exactly, the errors of the fresh feed, the reactor flows and the recycle drop by 7 to 15 percent, and the weighted error increases for none of the 300 test points (fig. [11.4]). Flows that the model already predicts well, or that the balances do not link to better-predicted ones, are hardly changed, as the redundancy rules of chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003) predict.

Lesson. Projection makes predictions physically consistent at no cost to accuracy: with the truth inside the constraint set, the weighted error cannot increase.

### 11.5 Soft sensors in this picture

A soft sensor is an inferential model run online to estimate a quality that is measured rarely or not at all [[15](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@fortuna2007), [74](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kadlec2009)]. In the picture of this chapter it is a data-driven model whose inputs and training labels pass through reconciliation, whose predictions can be projected onto the balances or reconciled with other predictions in a hierarchy (section [8.4](https://complexsystemsintelligence.github.io/datareconciliation/book/08-hierarchical-and-multi-scale-reconciliation.html#x12-840008.4)), and whose validity is checked by the test statistics of reconciliation. Hanzelik and co-authors developed this combination for industrial soft sensors, from the reconciliation of hierarchical predictions to the lifecycle of the models in operation [[57](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@hanzelik2026thesis)]. What a soft sensor needs beyond the methods of this book — the choice of the model class, time delays, spectroscopic inputs — is covered by the soft-sensor literature [[74](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@kadlec2009), [75](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@sun2021)]; what reconciliation adds is a physical anchor that a purely data-driven model does not have. Part IV develops this picture into complete soft sensors, from data-driven and hybrid models to their monitoring, adaptation and deployment (chapters 14 to 19).

In a nutshell: Learning and reconciliation

1.
No model: learn the constraints and the error variances together with iterative PCA; choose the number of constraints from the eigenvalues at the noise level.

2.
Train data-driven models on reconciled inputs (and labels), and reconcile the inputs in operation with the same transformer.

3.
Use the global statistic and the standardised adjustments as validity signals of the model.

4.
Project multi-output predictions onto the balances; with the truth in the constraint set, the projection never increases the weighted error.

Where we go next. Learned models come with uncertainty of their own, and bounds and prior knowledge are naturally expressed as distributions. Chapter [12](https://complexsystemsintelligence.github.io/datareconciliation/book/12-bayesian-and-learning-based-reconciliation.html#x16-11000012) recasts reconciliation in Bayesian terms and surveys the recent learning-based variants of the estimator.
