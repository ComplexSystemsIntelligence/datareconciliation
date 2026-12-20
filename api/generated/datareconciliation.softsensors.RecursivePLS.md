> Exponentially weighted PLS with forgetting factor forgetting. The weighted means, variances and cross-products of the data are updated with every labelled sample; the regression is recomputed from them by kernel_pls().

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.RecursivePLS.html

# datareconciliation.softsensors.RecursivePLS

classdatareconciliation.softsensors.RecursivePLS(*n_components=3*, *forgetting=0.99*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/adaptive.html#RecursivePLS)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin)

Exponentially weighted PLS with forgetting factor `forgetting`.

The weighted means, variances and cross-products of the data are updated with every labelled sample; the regression is recomputed from them by [`kernel_pls()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.kernel_pls.html#datareconciliation.softsensors.kernel_pls). The effective memory is `1/(1-forgetting)` samples (`forgetting=1` gives ordinary, growing-window PLS).

## Examples using `datareconciliation.softsensors.RecursivePLS`

!

[How long should an adaptive soft sensor remember?](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_01_memory.html)

How long should an adaptive soft sensor remember?

!

[Matching the adaptation to the change: a catalyst that loses activity](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_02_drift.html)

Matching the adaptation to the change: a catalyst that loses activity
