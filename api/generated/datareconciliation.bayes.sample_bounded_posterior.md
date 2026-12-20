> Gibbs samples of a Gaussian posterior on A x = c truncated to bounds. The Gaussian posterior (from gaussian_posterior()) lives on the affine subspace of the constraints.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.bayes.sample_bounded_posterior.html

# datareconciliation.bayes.sample_bounded_posterior

datareconciliation.bayes.sample_bounded_posterior(*mean*, *cov*, *A*, *lower=None*, *upper=None*, *c=None*, *n_samples=4000*, *burn=500*, *seed=0*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/bayes.html#sample_bounded_posterior)

Gibbs samples of a Gaussian posterior on `Ax=c` truncated to bounds.

The Gaussian posterior (from [`gaussian_posterior()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.bayes.gaussian_posterior.html#datareconciliation.bayes.gaussian_posterior)) lives on the affine subspace of the constraints. It is parametrised as `x=mean+Nz` with an orthonormal basis `N` of the null space of `A` restricted to the support of `cov`; `z` is Gaussian, and the bounds become linear inequalities on `z`. Each Gibbs step samples one coordinate of `z` from its conditional, a truncated normal.
