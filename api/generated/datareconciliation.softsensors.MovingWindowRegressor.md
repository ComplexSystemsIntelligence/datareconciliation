> Refit estimator on the last window labelled samples after every refit_every new labels. How long should an adaptive soft sensor remember? Matching the adaptation to the change: a catalyst that loses activity

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.MovingWindowRegressor.html

# datareconciliation.softsensors.MovingWindowRegressor

classdatareconciliation.softsensors.MovingWindowRegressor(*estimator=None*, *window=200*, *refit_every=1*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/adaptive.html#MovingWindowRegressor)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin)

Refit `estimator` on the last `window` labelled samples after every `refit_every` new labels.

## Examples using `datareconciliation.softsensors.MovingWindowRegressor`

!

[How long should an adaptive soft sensor remember?](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_01_memory.html)

How long should an adaptive soft sensor remember?

!

[Matching the adaptation to the change: a catalyst that loses activity](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_02_drift.html)

Matching the adaptation to the change: a catalyst that loses activity
