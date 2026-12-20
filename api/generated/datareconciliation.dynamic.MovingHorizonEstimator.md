> Moving-horizon estimation (MHE) for x+ = f(x, u) + w, y = h(x) + v. At every time k the states of the last horizon + 1 samples are estimated together by solving the bounded nonlinear least-squares problem

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.dynamic.MovingHorizonEstimator.html

# datareconciliation.dynamic.MovingHorizonEstimator

classdatareconciliation.dynamic.MovingHorizonEstimator(*f*, *h*, *Q*, *R*, *x0*, *P0*, *horizon=15*, *lower=None*, *upper=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/dynamic.html#MovingHorizonEstimator)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Moving-horizon estimation (MHE) for `x+=f(x,u)+w`, `y=h(x)+v`.

At every time `k` the states of the last `horizon+1` samples are estimated together by solving the bounded nonlinear least-squares problem

`min|x_{k-N}-xbar|^2_{P^-1}+sum|x_{i+1}-f(x_i,u_i)|^2_{Q^-1}+sum|y_i-h(x_i)|^2_{R^-1}`

subject to `lower<=x_i<=upper`: dynamic data reconciliation with the model as a soft constraint (Rao, Rawlings and Mayne 2003). The first term, the arrival cost, summarises the data before the window; its mean is the previous estimate of the first state of the window and its covariance is propagated by an extended Kalman filter running alongside. Missing measurements (`nan`) are skipped, so slow analysers fit naturally.
