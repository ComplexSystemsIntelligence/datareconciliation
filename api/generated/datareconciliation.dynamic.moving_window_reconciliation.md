> Reconcile window averages of a time series (pseudo steady state). The standard deviation of a window mean is sigma / sqrt(window) when the noise is white;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.moving_window_reconciliation.html

# datareconciliation.dynamic.moving_window_reconciliation

datareconciliation.dynamic.moving_window_reconciliation(*A*, *data*, *sigma*, *window=30*, *step=None*, *measured=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/dynamic.html#moving_window_reconciliation)

Reconcile window averages of a time series (pseudo steady state).

The standard deviation of a window mean is `sigma/sqrt(window)` when the noise is white; serial correlation makes this optimistic, which is why the global test statistics are returned for inspection.
