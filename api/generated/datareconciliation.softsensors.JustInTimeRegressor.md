> Local regression on the k nearest stored samples of every query. Distances are Euclidean in inputs scaled by the standard deviations of the initial training data;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.JustInTimeRegressor.html

# datareconciliation.softsensors.JustInTimeRegressor

classdatareconciliation.softsensors.JustInTimeRegressor(*estimator=None*, *k=60*, *bandwidth=1.0*, *max_size=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/adaptive.html#JustInTimeRegressor)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin)

Local regression on the `k` nearest stored samples of every query.

Distances are Euclidean in inputs scaled by the standard deviations of the initial training data; `bandwidth` (in units of the median neighbour distance) sets Gaussian sample weights, `None` gives equal weights. New labelled samples are added to the database by `update()`.

## Examples using `datareconciliation.softsensors.JustInTimeRegressor`

!

[Matching the adaptation to the change: a catalyst that loses activity](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_02_drift.html)

Matching the adaptation to the change: a catalyst that loses activity
