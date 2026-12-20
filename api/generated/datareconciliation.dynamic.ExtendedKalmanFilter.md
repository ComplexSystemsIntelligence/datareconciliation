> Discrete extended Kalman filter for x+ = f(x, u) and y = h(x). f and h are Python callables; their Jacobians are computed numerically unless F_jac and H_jac are given.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.ExtendedKalmanFilter.html

# datareconciliation.dynamic.ExtendedKalmanFilter

classdatareconciliation.dynamic.ExtendedKalmanFilter(*f*, *h*, *Q*, *R*, *x*, *P*, *F_jac=None*, *H_jac=None*, *lower=None*, *upper=None*, *history=<factory>*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/dynamic.html#ExtendedKalmanFilter)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Discrete extended Kalman filter for `x+=f(x,u)` and `y=h(x)`.

`f` and `h` are Python callables; their Jacobians are computed numerically unless `F_jac` and `H_jac` are given. Bounds (`lower`, `upper`) are imposed on every estimate, which keeps concentrations and flows physical. Unknown inputs are estimated by including them as random-walk states in `x` (see [`augment_input_model()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.augment_input_model.html#datareconciliation.dynamic.augment_input_model) for the linear case).
