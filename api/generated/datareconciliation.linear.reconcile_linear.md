> Reconcile measurements against linear constraints A x = c (or A x + b = 0). unmeasured variables are ignored, nan is fine) or over the measured ones only.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.reconcile_linear.html

# datareconciliation.linear.reconcile_linear

datareconciliation.linear.reconcile_linear(*A*, *y*, *sigma*, *measured=None*, *b=None*, *names=None*, *c=None*, *bounds=None*, *model_cov=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/linear.html#reconcile_linear)

Reconcile measurements against linear constraints `Ax=c` (or `Ax+b=0`).

Parameters:

**A**(`n_constraints`, `n_variables`) array.

**y**`measured` values. `Either``a``vector``over`*all*`variables` (`entries``of`

unmeasured variables are ignored, `nan` is fine) or over the measured ones only.

**sigma**`standard``deviations` (`vector`) `or``covariance``matrix``of``the``measured`

variables. A vector over all variables is also accepted.

**measured**[bool](https://docs.python.org/3/builtins/stdtypes.html#bltin-boolean-values)`mask` (`or``index`[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)) `of``measured` variables; `default`[`all`](https://docs.python.org/3/builtins/functions.html#all)

variables whose `y` is finite.

**b**`constant``term``of``the``constraints``Ax+b=0` (`default``zero`).

**names**`variable` names.

**c**right-hand `side``of``the``constraints``Ax=c`; `the``notation``of``the` book.

Give `b` or `c`, not both.

**bounds**`optional``(lower,upper)``arrays``over`[`all`](https://docs.python.org/3/builtins/functions.html#all)`variables` (`use`

`-inf`/`inf` for no bound). When the closed-form solution violates a bound, the bounded problem is solved as a quadratic program; the reported covariance is that of the unbounded estimate and `info["active"]` lists the variables at a bound.

**model_cov**`optional``covariance` (`matrix`) `or``standard``deviations` (`vector`) `of`

errors of the constraints themselves, `Ax=c+delta`. The model is then not exact: the constraint errors compete with the measurement errors, the reconciled values satisfy the constraints only up to the estimated `delta`, and the residual covariance becomes `V=GSigmaG^T+PSigma_deltaP^T`. Supported only when all variables are measured and no bounds are given (version 0.3); the other combinations raise `NotImplementedError`.

Raises:

[`ReconciliationError`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.ReconciliationError.html#datareconciliation.linear.ReconciliationError)

For an invalid covariance (non-finite, asymmetric, negative variance, not positive semidefinite), for constraints that contradict each other, for measurements that the constraints cannot accommodate because some variances are zero, and when the bounded problem cannot be solved. A result is returned only when it is valid; `info["max_violation"]` reports the largest constraint violation of the returned estimate.
