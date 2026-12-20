> Split conformal prediction intervals around any regressor. A fraction of the training data is held out for calibration;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ConformalRegressor.html

# datareconciliation.learning.ConformalRegressor

classdatareconciliation.learning.ConformalRegressor(*estimator=None*, *alpha=0.1*, *calibration_size=0.25*, *random_state=0*, *shuffle=False*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/learning.html#ConformalRegressor)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin)

Split conformal prediction intervals around any regressor.

A fraction of the training data is held out for calibration; the interval half-width is the `k`-th smallest absolute calibration residual with `k=ceil((n+1)(1-alpha))` (Lei et al., 2018). When `k>n` the calibration set is too small for the requested level and the interval is infinite (`q_=inf`) rather than silently narrower. Under exchangeability the coverage is at least `1-alpha`; drift breaks exchangeability, so falling coverage is itself a useful alarm.
