> Linear constraints and error variances learned from data (iterative PCA). number of eigenvalues at the noise level). fraction of the total standard deviation of the variable.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.PCAConstraints.html

# datareconciliation.learning.PCAConstraints

classdatareconciliation.learning.PCAConstraints(*n_constraints*, *iterative=True*, *max_iter=200*, *tol=1e-08*, *min_std=0.05*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/learning.html#PCAConstraints)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator), [`TransformerMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.TransformerMixin.html#sklearn.base.TransformerMixin)

Linear constraints and error variances learned from data (iterative PCA).

Parameters:

**n_constraints**`number``of``linear``constraints``the``true``values``satisfy` (`the`

number of eigenvalues at the noise level).

**min_std**`lower``bound``of``an``estimated``error``standard``deviation`, `as``a`

fraction of the total standard deviation of the variable.

**iterative**`if`[`True`](https://docs.python.org/3/builtins/constants.html#True) (`IPCA`), `alternate``between``PCA``of``the``data``scaled``by``the`

current error standard deviations and the indirect estimation of the variances from the residuals of the learned constraints; if False, plain PCA of autoscaled data (the variances are then unknown and the data are scaled by their total standard deviation).

Attributes:

**A_**(`n_constraints`, `n`) `learned``constraint``matrix`, `A_@(x-mean_)=0`.

**noise_std_**`estimated``standard``deviations``of``the``measurement``errors` (`IPCA`).

transform(*Y*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/learning.html#PCAConstraints.transform)

Reconcile samples against the learned constraints (weights from the estimated variances).
