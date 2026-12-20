> Discrete linear Kalman filter x+ = F x + B u + w, y = H x + v. Optional equality constraints D x = d are imposed on every estimate by the minimum-variance projection x_c = x - P D^T (D P D^T)^-1 (D x - d);

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.KalmanFilter.html

# datareconciliation.dynamic.KalmanFilter

classdatareconciliation.dynamic.KalmanFilter(*F*, *H*, *Q*, *R*, *B=None*, *D=None*, *d=None*, *lower=None*, *upper=None*, *x=None*, *P=None*, *history=<factory>*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/dynamic.html#KalmanFilter)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Discrete linear Kalman filter `x+=Fx+Bu+w`, `y=Hx+v`.

Optional equality constraints `Dx=d` are imposed on every estimate by the minimum-variance projection `x_c=x-PD^T(DPD^T)^-1(Dx-d)`; optional `lower` and `upper` bounds are applied afterwards.

run(*Y*, *U=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/dynamic.html#KalmanFilter.run)

Filter a whole sequence; returns estimates, their standard deviations and the normalised innovation squared (NIS) of every step.
