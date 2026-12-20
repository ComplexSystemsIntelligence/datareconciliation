# 12 Bayesian and learning-based reconciliation

> The classical estimator of the previous chapters answers one question, the most probable true values, under a flat prior and Gaussian errors.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/12-bayesian-and-learning-based-reconciliation.html

## Chapter 12
Bayesian and learning-based reconciliation

The classical estimator of the previous chapters answers one question, the most probable true values, under a flat prior and Gaussian errors. Modern reconciliation asks more: what does the plant’s history add to today’s measurements, how uncertain is a flow that sits near its bound, and how can learned models and constraints enter the problem. This chapter recasts reconciliation as Bayesian inference, shows what priors and full posteriors add, reviews the learning-based variants that have appeared in the last decade, and closes with a guide for choosing among the methods of the book.

| Question | What does a probabilistic view add to reconciliation, and where do learned models fit in? |
|---|---|
| Given | Measurements; constraints; prior knowledge from history or from experts; possibly data-driven models |
| Assumptions | The prior and the error model are honest descriptions of what is known |
| Result | Posterior distributions of all variables, credible intervals, estimates of variables that are unobservable from today’s measurements |
| In the package | gaussian_posterior, sample_bounded_posterior, PCAConstraints, ConstraintProjector |
|  |

### 12.1 Reconciliation as Bayesian inference

Bayes’ rule combines what is known before the measurements, the prior p(x), with what the measurements say, the likelihood p(y∣x), into the posterior

| p(x∣y)∝p(y∣x)p(x),x∈{x:Ax=c}, | (12.1) |
|---|---|

restricted to the values that satisfy the constraints. With Gaussian errors and a flat prior the posterior is a Gaussian on the constraint subspace whose mode and mean are the classical estimate ([4.3](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-38002r3)) and whose covariance is ([4.4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-38003r4)): weighted least-squares reconciliation is Bayesian inference with an uninformative prior. The Bayesian view adds three things. It makes the prior explicit, so that knowledge beyond today’s measurements can be used. It returns a distribution rather than a point, which matters when the distribution is not Gaussian, for instance near a bound. And it gives a common language for all sources of information — meters, models, history, expert judgement — weighted by their uncertainty.

Bakshi and co-workers developed Bayesian rectification for process data with priors estimated from historical data [[76](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@bakshi2001)]. In mineral processing, the BayesMassBal software reconciles separation circuits by Markov chain Monte Carlo and compares error models by Bayes factors [[77](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@koermer2022)]. In material flow analysis, where the balances of whole economies are reconciled from scarce and heterogeneous data, Lupton and Allwood showed how Bayesian inference updates a flow account incrementally as new data arrive [[78](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@lupton2018)].

### 12.2 Priors from the history of the plant

With a Gaussian prior N(μ0,P0) on all variables, Gaussian measurement errors and exact linear constraints, the posterior is Gaussian and available in closed form: a Kalman update with the measurements followed by the projection onto the constraints, the same two operations as in chapter [7](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-740007). The interesting case is a variable that the measurements do not determine. Classical reconciliation calls it unobservable and gives no estimate. The Bayesian posterior of such a variable is its prior, updated by whatever the measurements and the constraints say about it.



Example 12.1 A prior from a past measurement campaign

Task. Return to meter set (a) of fig. [3.4](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-30024r4), with only the fresh feed and the product measured, and use as prior a past campaign in which all seven flows were metered: the recycle varied around 80kg∕h with a standard deviation of 5kg∕h, and the purge was always 8 percent of the feed. Compare prior and posterior standard deviations.

Computation.

```
net, x_true = teaching_plant()
B, names = net.incidence(), net.stream_names
sigma = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])
# history: a campaign with all seven meters, reconciled sample by sample
feed = 100 + 4 * rng.standard_normal(500)
recycle = 80 + 5 * rng.standard_normal(500)
purge = 0.08 * feed
H = np.column_stack(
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
H_rec = np.array(
    [reconcile_linear(B, h + rng.normal(0, sigma), sigma).x_hat for h in H]
)
prior_mean, prior_cov = H_rec.mean(0), np.cov(H_rec, rowvar=False)

# today: only F1 and F4 are measured
measured = net.mask(["F1", "F4"])
print(classify(B, measured, names).to_dict())
y = np.where(measured, x_true.to_numpy() + rng.normal(0, sigma), np.nan)
mean, cov = gaussian_posterior(
    B, y, sigma, measured, prior_mean, prior_cov
)
for nm, m0, s0, m, s in zip(
    names,
    prior_mean,
    np.sqrt(np.diag(prior_cov)),
    mean,
    np.sqrt(np.diag(cov)),
):
    print(
        f"{nm}: prior {m0:7.2f} +- {s0:5.2f}   posterior {m:7.2f} +- {s:5.2f}"
    )

```

Example 12_modern/plot_01_prior:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/12_modern/plot_01_prior.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/12_modern/plot_01_prior.ipynb)

What we see. Figure [12.1] compares prior and posterior standard deviations. The loop flows stay uncertain — 5.1kg∕h for the recycle, essentially the prior — because today’s measurements say almost nothing about them; the reactor flows become a little sharper because their feed share is now measured. The measured flows are sharper than their meters, 0.98 instead of 1.5kg∕h for the feed: the prior carries the knowledge that the purge is a fixed fraction of the feed, which turns the overall balance into a second, independent piece of information. This is the strength of priors and their risk. A prior that encodes a relation that no longer holds — a new purge policy — would pull today’s estimates towards an outdated plant; priors need the same validation as models.

![Figure 12.1](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/12_modern/plot_01_prior_1.png)

Figure 12.1. Standard deviations of the seven flows of the teaching plant: prior from a past campaign (grey) and posterior after measuring only the feed and the product (blue). The loop flows, unobservable from the two meters, keep their prior uncertainty.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/12_modern/plot_01_prior.ipynb)[Example `plot_01_prior.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/12_modern/plot_01_prior.html)

Lesson. A prior makes unobservable variables estimable, but only as well as the prior knows them; the posterior shows honestly how much today’s measurements add.

### 12.3 Posteriors near bounds

Section [4.6](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-460004.6) reconciled a purge of 0.8kg∕h that the closed form estimates negative in a third of the samples, and put those estimates on the bound zero. The bounded estimate is physically meaningful, but it carries no information about its own uncertainty, and the covariance of the unbounded problem no longer applies. The Bayesian answer is the posterior truncated to the feasible region. It has no closed form, but it is easy to sample: the Gaussian posterior lives on the affine subspace of the constraints, which the package parametrises by a basis of its null space; the bounds become linear inequalities on the coordinates, and a Gibbs sampler draws one coordinate at a time from a one-dimensional truncated normal distribution.



Example 12.2 The posterior of a small purge

Task. Sample the posterior of the small purge of example [4.6](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-46002r6), truncated to non-negative flows, and check the calibration of its 90-percent intervals over 100 simulated sets of measurements.

Computation.

```
net, x = teaching_plant()
x = x.copy()
x["F7"], x["F5"], x["F4"] = 0.8, 80.8, 99.2
B, names = net.incidence(), net.stream_names
meters = ["F1", "F2", "F3", "F4", "F6"]
measured = net.mask(meters)
sig = np.array([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])
Y = make_measurements(x, sig, n=100, seed=3)
est = {
    "closed form": ,
    "bounded least squares": ,
    "posterior mean": ,
}
covered = 
for k, (_, row) in enumerate(Y.iterrows()):
    y = np.where(measured, row.to_numpy(), np.nan)
    est["closed form"].append(
        reconcile(
            net, {s: row[s] for s in meters}, dict(zip(names, sig))
        ).x_hat[6]
    )
    est["bounded least squares"].append(
        reconcile(
            net,
            {s: row[s] for s in meters},
            dict(zip(names, sig)),
            bounds=(0.0, np.inf),
        ).x_hat[6]
    )
    mean, cov = gaussian_posterior(B, y, sig, measured)
    draws = sample_bounded_posterior(
        mean, cov, B, lower=0.0, n_samples=1500, burn=200, seed=k
    )
    est["posterior mean"].append(draws[:, 6].mean())
    q5, q95 = np.percentile(draws[:, 6], [5, 95])
    covered.append(q5 <= 0.8 <= q95)
    if k == 2:
        example = (
            draws[:, 6],
            est["closed form"][-1],
            est["bounded least squares"][-1],
        )
for name, v in est.items():
    print(
        f"{name:22s}: mean {np.mean(v):5.2f} (true 0.80), RMS error "
        f"{np.sqrt(np.mean((np.array(v) - 0.8) ** 2)):.2f}"
    )
print(
    "90 %% posterior intervals contain the true purge in %d of 100 sets"
    % sum(covered)
)
lo, hi = np.percentile(example[0], [5, 95])
print(
    "sample 3: closed form %.2f, bounded LS %.2f, posterior 90%% interval "
    "[%.2f, %.2f]"
    % (example[1], example[2], lo, hi)
)

```

Example 12_modern/plot_02_bounded_posterior:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/12_modern/plot_02_bounded_posterior.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/12_modern/plot_02_bounded_posterior.ipynb)

![Figure 12.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/12_modern/plot_02_bounded_posterior_1.png)

Figure 12.2. Posterior distribution of a small purge flow, truncated to non-negative values, for one set of measurements, with the closed-form and the bounded least-squares estimates and the true value.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/12_modern/plot_02_bounded_posterior.ipynb)[Example `plot_02_bounded_posterior.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/12_modern/plot_02_bounded_posterior.html)

What we see. For the set of measurements in fig. [12.2] the closed form and the bounded estimate both give 0.08kg∕h; the posterior says that the purge lies between 0.12 and 3.45kg∕h with 90 percent probability, and the true 0.8 is inside. Over 100 sets of measurements, the 90-percent intervals contain the true value 89 times. The 95-percent Wilson interval of that rate, 81.4 to 93.7 percent, contains 90 percent: the uncertainty statement is consistent with calibration at this true value, though 100 sets cannot show more, and a full check would repeat it for several true values, including some on the bound. As a point estimate, however, the posterior mean is not better: with a flat prior the truncation pushes it upwards, to 2.0kg∕h on average, and its root-mean-square error (1.54) lies between those of the closed form (1.64) and of the bounded least-squares estimate (1.38). The lesson is a precise one. Near a bound a point estimate cannot be both unbiased and physical; the posterior does not resolve this, it makes it visible. When the decision needs a number, the bounded estimate is the better number; when it needs to know how far to trust the number, the posterior is the answer.

Lesson. Near a bound, the posterior gives the honest uncertainty that the bounded point estimate cannot; the point estimate and the interval answer different questions.

### 12.4 Learning-based reconciliation

Machine learning enters reconciliation in three roles, all of which appeared in earlier chapters.

Learned constraints. When first-principles balances are missing, incomplete or uncertain, constraints are learned from data: by iterative PCA for linear relations (section [11.2](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10600011.2)), and by nonlinear generalisations for curved manifolds. The learned constraints are then used exactly like balances, with the caveat that they hold only within the range of the training data.

Constrained learning. Data-driven models are made to respect the balances, either softly, by adding the constraint violation to the training loss as in physics-informed neural networks [[73](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@raissi2019)], or exactly, by a projection layer that is the reconciliation formula itself [[72](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@chen2024hpinn)] (section [11.4](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10800011.4)). The exact projection has the advantage that its effect on the error can be bounded.

Learned components of the estimator. Data-driven models supply the parts of the reconciliation problem that are hardest to specify: the error covariance (section [11.2](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10600011.2)), the prior (section [12.2]), the dynamic model of a moving-horizon estimator, or predictions that enter the problem as additional uncertain measurements (section [8.4](https://complexsystemsintelligence.github.io/datareconciliation/book/08-hierarchical-and-multi-scale-reconciliation.html#x12-840008.4)). Hybrid formulations of this kind, in which a learned model and a balance model are reconciled with each other, are an active research area, and their evaluation needs the same care as any reconciliation: calibrated uncertainty, tests on the residuals, and validation on data that the learning step has not seen.

### 12.5 Choosing a method

Table [12.1] summarises the methods of the book by the situation in which each is the natural choice.

Table 12.1. Which reconciliation method for which situation.

| Situation | Method | Chapter |
|---|---|---|
| Linear balances, steady state, Gaussian errors | closed-form weighted least squares, projection for unmeasured variables | [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004) |
| Variables near bounds | bounded quadratic program; posterior sampling for uncertainty | [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004),[12] |
| Component, energy, equilibrium, geometric constraints | nonlinear program (SQP, interior point) | [5](https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html#x9-470005) |
| Suspected biases or leaks | global, measurement and GLR tests; serial elimination | [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) |
| Frequent outliers | robust M-estimators (Huber, Cauchy) | [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) |
| Approximate model | model-error covariance; added unmeasured streams | [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) |
| Moving plant | steady-state detection; Kalman filter; moving-horizon estimation | [7](https://complexsystemsintelligence.github.io/datareconciliation/book/07-dynamic-reconciliation.html#x11-740007) |
| Aggregated data or predictions | hierarchical (WLS, MinT) reconciliation | [8](https://complexsystemsintelligence.github.io/datareconciliation/book/08-hierarchical-and-multi-scale-reconciliation.html#x12-800008) |
| Unknown parameters | simultaneous reconciliation and estimation; errors in variables | [10](https://complexsystemsintelligence.github.io/datareconciliation/book/10-reconciliation-and-parameter-estimation.html#x14-9800010) |
| Unknown balances or variances | iterative PCA | [11](https://complexsystemsintelligence.github.io/datareconciliation/book/11-learning-models-and-constraints-from.html#x15-10400011) |
| Useful history, unobservable variables | Bayesian reconciliation with an informative prior | [12] |
|  |

In a nutshell: Bayesian and learning-based reconciliation

1.
Classical reconciliation is Bayesian inference with a flat prior; state the prior explicitly when there is knowledge to put in it.

2.
Gaussian prior, linear constraints: the posterior is a Kalman update followed by the projection onto the constraints; unobservable variables keep (and update) their prior.

3.
Near bounds, sample the truncated posterior for calibrated intervals; use the bounded estimate as the point value.

4.
Learned constraints, constrained learning and learned components of the estimator all reduce to the same problem: information with uncertainty, reconciled.

Where we go next. The methods of Part III are only useful if they keep working for years. Chapter [13](https://complexsystemsintelligence.github.io/datareconciliation/book/13-reconciliation-in-operation.html#x17-11900013) closes the part with reconciliation in operation: drifting meters, changing models, versioned configurations and the decisions taken on the basis of the balances.
