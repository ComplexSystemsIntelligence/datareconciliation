> Reconciliation of hierarchical predictions. When a quantity is modelled on several aggregation levels (a plant, its units, their products;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/hierarchical.html

# Hierarchical reconciliation

Reconciliation of hierarchical predictions.

When a quantity is modelled on several aggregation levels (a plant, its units, their products; a company, its sites, their waste streams), independent models give predictions that do not add up. The aggregation rules are linear constraints, so the predictions can be reconciled exactly like measurements: the prediction errors play the role of measurement errors and their variances, estimated on validation data, are the weights. This is the approach of Hanzelik, Kummer and Abonyi (2024); in the forecasting literature the same estimator is known as WLS or MinT reconciliation.

With the summing matrix `S` (every series as a sum of bottom-level series), the reconciled predictions are `S(S^TW^-1S)^-1S^TW^-1y_hat`. Writing the aggregation rules as `Ay=0` with `A=[I,-S_upper]` and calling [`reconcile_linear()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.reconcile_linear.html#datareconciliation.linear.reconcile_linear) gives the same result.

Hierarchies, summing matrices and WLS/MinT reconciliation of measurements and predictions.

## Classes

| [`Hierarchy`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.hierarchical.Hierarchy.html#datareconciliation.hierarchical.Hierarchy)(tree) | A tree given as `{parent:[children]}`; leaves are the bottom series. |
|---|---|

## Functions

| [`reconcile_hierarchy`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.hierarchical.reconcile_hierarchy.html#datareconciliation.hierarchical.reconcile_hierarchy)(h, Y_hat, W) | Reconcile one or many rows of base predictions `Y_hat`(series in `h.series`order). |
|---|---|
| [`error_weights`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.hierarchical.error_weights.html#datareconciliation.hierarchical.error_weights)(errors[, kind, shrink]) | Weight (covariance) matrix from validation errors, one column per series. |
