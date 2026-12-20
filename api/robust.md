> Robust reconciliation with M-estimators. Weighted least squares gives every standardised adjustment u = (y - x)/s a quadratic penalty, so a single gross error spreads over its neighbours.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/robust.html

# Robust reconciliation

Robust reconciliation with M-estimators.

Weighted least squares gives every standardised adjustment `u=(y-x)/s` a quadratic penalty, so a single gross error spreads over its neighbours. An M-estimator replaces the square by a function that grows more slowly for large `|u|`. The problem is solved by iteratively reweighted least squares (IRLS): each iteration is an ordinary linear reconciliation with the measurement variances inflated by `1/w(u)`.

M-estimators (Huber, Fair, Cauchy, Hampel, Tukey) solved by IRLS.

## Functions

| [`reconcile_robust`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.robust.reconcile_robust.html#datareconciliation.robust.reconcile_robust)(A, y, sigma[, measured, ...]) | Robust linear reconciliation by IRLS. |
|---|---|

## Constants

| [`WEIGHTS`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.robust.WEIGHTS.html#datareconciliation.robust.WEIGHTS) |  |
|---|---|
