> Dynamic data reconciliation: filtering, constrained estimation, input estimation. KalmanFilter – linear Kalman filter with optional equality constraints enforced by projection (Simon and Chia, 2002) and optional inequality…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/dynamic.html

# Dynamic reconciliation

Dynamic data reconciliation: filtering, constrained estimation, input estimation.

- [`KalmanFilter`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.KalmanFilter.html#datareconciliation.dynamic.KalmanFilter) – linear Kalman filter with optional equality constraints enforced by projection (Simon and Chia, 2002) and optional inequality constraints (bounds) enforced by clipping the projected estimate.

- [`augment_input_model()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.augment_input_model.html#datareconciliation.dynamic.augment_input_model) – turns unknown inputs into random-walk states, the standard way to estimate feed flows or compositions recursively (used in the blending example of the book).

- [`moving_window_reconciliation()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.moving_window_reconciliation.html#datareconciliation.dynamic.moving_window_reconciliation) – steady-state reconciliation applied to window averages, the industrial “pseudo steady-state” practice.

Kalman filters with constraints, the extended Kalman filter and moving-horizon estimation.

## Classes

| [`KalmanFilter`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.KalmanFilter.html#datareconciliation.dynamic.KalmanFilter)(F, H, Q, R[, B, D, d, lower, ...]) | Discrete linear Kalman filter `x+=Fx+Bu+w`, `y=Hx+v`. |
|---|---|
| [`ExtendedKalmanFilter`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.ExtendedKalmanFilter.html#datareconciliation.dynamic.ExtendedKalmanFilter)(f, h, Q, R, x, P[, ...]) | Discrete extended Kalman filter for `x+=f(x,u)` and `y=h(x)`. |
| [`MovingHorizonEstimator`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.MovingHorizonEstimator.html#datareconciliation.dynamic.MovingHorizonEstimator)(f, h, Q, R, x0, P0[, ...]) | Moving-horizon estimation (MHE) for `x+=f(x,u)+w`, `y=h(x)+v`. |

## Functions

| [`augment_input_model`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.augment_input_model.html#datareconciliation.dynamic.augment_input_model)(F, B, H, Q_state, R, ...) | Augment a state-space model with random-walk input states. |
|---|---|
| [`moving_window_reconciliation`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.moving_window_reconciliation.html#datareconciliation.dynamic.moving_window_reconciliation)(A, data, sigma) | Reconcile window averages of a time series (pseudo steady state). |
| [`exponential_filter`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.exponential_filter.html#datareconciliation.dynamic.exponential_filter)(x[, alpha]) | First-order exponential filter, column by column. |
