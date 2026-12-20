> Steady-state reconciliation is only meaningful on data that come from a steady operating point.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/steady.html

# Steady-state detection

Steady-state detection.

Steady-state reconciliation is only meaningful on data that come from a steady operating point. [`r_statistic()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.steady.r_statistic.html#datareconciliation.steady.r_statistic) implements the filtered variance ratio test of Cao and Rhinehart (1995): the ratio of two variance estimates, one from deviations around an exponentially filtered mean and one from successive differences, stays close to one at steady state and grows during transients.

The R statistic of Cao and Rhinehart and steady windows.

## Functions

| [`r_statistic`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.steady.r_statistic.html#datareconciliation.steady.r_statistic)(x[, l1, l2, l3]) | Cao--Rhinehart R statistic of a single series (same length as `x`). |
|---|---|
| [`steady_state_mask`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.steady.steady_state_mask.html#datareconciliation.steady.steady_state_mask)(data[, r_crit, min_len]) | True where *all* columns have an R statistic below `r_crit`. |
| [`steady_segments`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.steady.steady_segments.html#datareconciliation.steady.steady_segments)(mask) | Start and end indices of the runs of `True` in a boolean mask. |
