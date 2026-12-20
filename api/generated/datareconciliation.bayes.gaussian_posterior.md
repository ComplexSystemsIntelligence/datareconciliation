> Posterior mean and covariance of all variables of A x = c. wide prior (classical reconciliation).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.bayes.gaussian_posterior.html

# datareconciliation.bayes.gaussian_posterior

datareconciliation.bayes.gaussian_posterior(*A*, *y*, *sigma*, *measured*, *prior_mean=None*, *prior_cov=None*, *c=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/bayes.html#gaussian_posterior)

Posterior mean and covariance of all variables of `Ax=c`.

Parameters:

**A**(`m`, `n`) `constraint` matrix; `c``its` right-hand `side` (`default``zero`).

**y**`measurements``over`[`all`](https://docs.python.org/3/builtins/functions.html#all)`variables` (`nan``where``not``measured`).

**sigma**`measurement``standard``deviations``over`[`all`](https://docs.python.org/3/builtins/functions.html#all) variables.

**measured**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)`mask``of``the``measured` variables.

**prior_mean, prior_cov**`Gaussian``prior``of`[`all`](https://docs.python.org/3/builtins/functions.html#all) variables; `by``default``a``very`

wide prior (classical reconciliation).

Returns:

**mean, cov**`posterior``mean` (n,) `and``covariance` (`n`, `n`).
