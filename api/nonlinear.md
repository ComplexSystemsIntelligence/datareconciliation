> Nonlinear (including bilinear) steady-state reconciliation. Component and energy balances multiply flows by compositions or enthalpies, so the constraints are nonlinear. reconcile_nonlinear() solves

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/nonlinear.html

# Nonlinear reconciliation

Nonlinear (including bilinear) steady-state reconciliation.

Component and energy balances multiply flows by compositions or enthalpies, so the constraints are nonlinear. [`reconcile_nonlinear()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.nonlinear.reconcile_nonlinear.html#datareconciliation.nonlinear.reconcile_nonlinear) solves

$$
\min_x (y - x_m)^T \Sigma^{-1} (y - x_m) \quad \text{s.t.}\quad f(x) = 0,\; l \le x \le u
$$

with SciPy (SLSQP by default, or successive linearisation), and returns a [`ReconciliationResult`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.ReconciliationResult.html#datareconciliation.linear.ReconciliationResult) whose statistics are those of the problem linearised at the solution. This is the usual practice in industrial software and in the VDI 2048 guideline.

Bilinear and nonlinear constraints: SQP, trust-region and successive linearisation.

## Functions

| [`numerical_jacobian`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.nonlinear.numerical_jacobian.html#datareconciliation.nonlinear.numerical_jacobian)(f, x[, h]) |  |
|---|---|
| [`reconcile_nonlinear`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.nonlinear.reconcile_nonlinear.html#datareconciliation.nonlinear.reconcile_nonlinear)(f, y, sigma, x0[, ...]) | Reconcile measurements against nonlinear equality constraints `f(x)=0`. |
| [`successive_linearization`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.nonlinear.successive_linearization.html#datareconciliation.nonlinear.successive_linearization)(f, y, sigma, x0[, ...]) | Successive linearisation (Knepper and Gorman, 1980). |
