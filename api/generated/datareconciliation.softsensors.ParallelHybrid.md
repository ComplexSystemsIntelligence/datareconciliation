> y = first_principles(X) + estimator(X). first_principles maps an input array to a prediction. With augment=True the first-principles prediction is also given to the corrector as an extra input.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.ParallelHybrid.html

# datareconciliation.softsensors.ParallelHybrid

classdatareconciliation.softsensors.ParallelHybrid(*first_principles=None*, *estimator=None*, *augment=False*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/hybrid.html#ParallelHybrid)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin)

`y=first_principles(X)+estimator(X)`.

`first_principles` maps an input array to a prediction. With `augment=True` the first-principles prediction is also given to the corrector as an extra input.

## Examples using `datareconciliation.softsensors.ParallelHybrid`

!

[Serial and parallel hybrids: extrapolating with a balance](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_01_cstr.html)

Serial and parallel hybrids: extrapolating with a balance
