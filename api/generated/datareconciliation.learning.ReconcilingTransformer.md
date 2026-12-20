> Reconcile the measured columns of X against A x + b = 0. are the variables of A, in the same order. Other columns pass through unchanged.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ReconcilingTransformer.html

# datareconciliation.learning.ReconcilingTransformer

classdatareconciliation.learning.ReconcilingTransformer(*A*, *sigma*, *columns=None*, *b=None*, *add_statistics=False*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/learning.html#ReconcilingTransformer)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator), [`TransformerMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.TransformerMixin.html#sklearn.base.TransformerMixin)

Reconcile the measured columns of `X` against `Ax+b=0`.

Parameters:

**A**`constraint``matrix``over``the``reconciled` variables.

**sigma**`measurement``standard``deviations``of``those` variables.

**columns**`indices` (`or``names`, `for``DataFrames`) `of``the``columns``of``X``that`

are the variables of `A`, in the same order. Other columns pass through unchanged. A transformer fitted on a DataFrame selects columns by name: later frames may order their columns differently (the output follows the order seen in fitting), but a missing or extra column raises `ValueError`. A transformer fitted on an array requires arrays with the same number of columns.

**add_statistics**`append``the``global`[`test`](https://docs.python.org/3/library/test.html#module-test)`statistic``and``the``standardised`

adjustments as extra features.
