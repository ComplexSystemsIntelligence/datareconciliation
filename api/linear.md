> Linear steady-state data reconciliation. The problem solved here is the classical weighted least-squares adjustment where y holds the measured values with covariance Sigma, x_m the measured and x_u the unmeasured variables.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/linear.html

# Linear reconciliation

Linear steady-state data reconciliation.

The problem solved here is the classical weighted least-squares adjustment

$$
\min_{x_m, x_u} (y - x_m)^T \Sigma^{-1} (y - x_m)
\quad \text{s.t.} \quad A_m x_m + A_u x_u + b = 0,
$$

where `y` holds the measured values with covariance `Sigma`, `x_m` the measured and `x_u` the unmeasured variables. Unmeasured variables are eliminated with the QR projection of Crowe, Garcia Campos and Hrymak (1983): the columns of `Q2` span the left null space of `A_u`, so `Q2^TA_mx_m+Q2^Tb=0` contains only measured variables. The same decomposition tells which measurements are *redundant* (they appear in the projected constraints) and which unmeasured variables are *observable* (their value is fixed by the measurements).

Weighted least squares with linear constraints, the projection method, bounds and model-error covariance.

## Classes

| [`ReconciliationResult`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.ReconciliationResult.html#datareconciliation.linear.ReconciliationResult)(names, measured, y, ...) | Everything a reconciliation run produces. |
|---|---|
| [`ReconciliationError`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.ReconciliationError.html#datareconciliation.linear.ReconciliationError) | The reconciliation problem has no valid solution (inconsistent constraints, an invalid covariance, or a failed bounded solve). |
| [`Projection`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.Projection.html#datareconciliation.linear.Projection)(G, c, Au_pinv, observable_u, ...) | Result of eliminating the unmeasured variables from `A_mx_m+A_ux_u+b=0`. |

## Functions

| [`project`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.project.html#datareconciliation.linear.project)(A, measured[, b, tol]) | Crowe's projection: eliminate the unmeasured variables. |
|---|---|
| [`reconcile_linear`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.reconcile_linear.html#datareconciliation.linear.reconcile_linear)(A, y, sigma[, measured, b, ...]) | Reconcile measurements against linear constraints `Ax=c` (or `Ax+b=0`). |
| [`reconcile`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.reconcile.html#datareconciliation.linear.reconcile)(network, y, sigma[, measured, bounds]) | Convenience wrapper: reconcile flow measurements on a `FlowNetwork`. |
| [`estimate_variances`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.estimate_variances.html#datareconciliation.linear.estimate_variances)(A, Y[, nonnegative, ...]) | Indirect estimate of measurement error variances from balance residuals. |
| [`check_covariance`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.check_covariance.html#datareconciliation.linear.check_covariance)(S[, name]) | Validate a covariance matrix: finite, square, symmetric, positive semidefinite. |
| [`check_consistency`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.check_consistency.html#datareconciliation.linear.check_consistency)(A, b[, tol]) | Largest violation of `Ax+b=0` at its least-squares solution, relative to the scale of `b`; raises [`ReconciliationError`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.ReconciliationError.html#datareconciliation.linear.ReconciliationError) when the constraints contradict each other (no `x` satisfies them all). |
