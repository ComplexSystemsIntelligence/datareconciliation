> Bayesian reconciliation: priors, posteriors and bounds. Classical reconciliation returns the most probable true values given the measurements and the constraints, under a flat prior.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/bayes.html

# Bayesian reconciliation

Bayesian reconciliation: priors, posteriors and bounds.

Classical reconciliation returns the most probable true values given the measurements and the constraints, under a flat prior. A Bayesian treatment makes the prior explicit and returns the whole posterior distribution:

- [`gaussian_posterior()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.bayes.gaussian_posterior.html#datareconciliation.bayes.gaussian_posterior) – Gaussian prior on all variables, Gaussian measurement errors, exact linear constraints: the posterior is Gaussian and available in closed form. With an informative prior, variables that are unobservable from the measurements get a proper (wide) posterior instead of no estimate at all.

- [`sample_bounded_posterior()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.bayes.sample_bounded_posterior.html#datareconciliation.bayes.sample_bounded_posterior) – the same posterior truncated to bounds (non-negative flows, fractions between 0 and 1), sampled by a Gibbs sampler on the null space of the constraints. The samples give credible intervals and posterior means of variables near their bounds, where the bounded least-squares estimate piles up on the bound.

Gaussian posteriors with priors and bounded posterior sampling.

## Functions

| [`gaussian_posterior`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.bayes.gaussian_posterior.html#datareconciliation.bayes.gaussian_posterior)(A, y, sigma, measured[, ...]) | Posterior mean and covariance of all variables of `Ax=c`. |
|---|---|
| [`sample_bounded_posterior`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.bayes.sample_bounded_posterior.html#datareconciliation.bayes.sample_bounded_posterior)(mean, cov, A[, ...]) | Gibbs samples of a Gaussian posterior on `Ax=c` truncated to bounds. |
