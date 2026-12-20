> y = structure(X, theta) with theta = estimator(X[:, inputs]). that makes structure reproduce y (used to build training targets). np.exp) in which theta is learned, to keep it positive.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.SerialHybrid.html

# datareconciliation.softsensors.SerialHybrid

classdatareconciliation.softsensors.SerialHybrid(*structure=None*, *inverse=None*, *estimator=None*, *inputs=None*, *transform=None*, *inverse_transform=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/hybrid.html#SerialHybrid)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin)

`y=structure(X,theta)` with `theta=estimator(X[:,inputs])`.

Parameters:

**structure**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable)`(X,theta)->y`, `the``known``part``of``the` model.

**inverse**[`callable()`](https://docs.python.org/3/builtins/functions.html#callable)`(X,y)->theta`, `the``value``of``the``unknown``quantity`

that makes `structure` reproduce `y` (used to build training targets).

**estimator**`regressor``learning``theta``from``the` inputs.

**inputs**`column``indices``given``to``the``estimator` (default: [`all`](https://docs.python.org/3/builtins/functions.html#all)).

**transform, inverse_transform**`optional``monotone``maps` (e.g. `np.log``and`

`np.exp`) in which `theta` is learned, to keep it positive.

## Examples using `datareconciliation.softsensors.SerialHybrid`

!

[Serial and parallel hybrids: extrapolating with a balance](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_01_cstr.html)

Serial and parallel hybrids: extrapolating with a balance
