> Make the predictions of a multi-output regressor satisfy A y = c. The predictions are projected onto the constraint set in the metric of W (default identity): y_c = y - W A^T (A W A^T)^-1 (A y - c), the reconciliation formula…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ConstraintProjector.html

# datareconciliation.learning.ConstraintProjector

classdatareconciliation.learning.ConstraintProjector(*estimator*, *A*, *c=None*, *W=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/learning.html#ConstraintProjector)

Bases: [`BaseEstimator`](https://scikit-learn.org/stable/modules/generated/sklearn.base.BaseEstimator.html#sklearn.base.BaseEstimator), [`RegressorMixin`](https://scikit-learn.org/stable/modules/generated/sklearn.base.RegressorMixin.html#sklearn.base.RegressorMixin)

Make the predictions of a multi-output regressor satisfy `Ay=c`.

The predictions are projected onto the constraint set in the metric of `W` (default identity): `y_c=y-WA^T(AWA^T)^-1(Ay-c)`, the reconciliation formula with the predictions as measurements. If the true outputs satisfy the constraints, the projection never increases the `W^-1`-weighted error of a prediction.
