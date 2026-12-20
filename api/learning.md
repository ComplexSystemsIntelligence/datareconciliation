> Learning from reconciled data, and learning the constraints themselves. PCAConstraints – iterative principal component analysis (IPCA, Narasimhan and Shah 2008): estimates the linear constraints and the error variances from data…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/learning.html

# Learning

Learning from reconciled data, and learning the constraints themselves.

- [`PCAConstraints`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.PCAConstraints.html#datareconciliation.learning.PCAConstraints) – iterative principal component analysis (IPCA, Narasimhan and Shah 2008): estimates the linear constraints *and* the error variances from data when no model is available; with them it reconciles new samples exactly as [`reconcile_linear()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.reconcile_linear.html#datareconciliation.linear.reconcile_linear) does with a known model.

- [`ReconcilingTransformer`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ReconcilingTransformer.html#datareconciliation.learning.ReconcilingTransformer) – a scikit-learn transformer that reconciles the measured inputs of a data-driven model, in training and in operation.

- [`ConstraintProjector`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ConstraintProjector.html#datareconciliation.learning.ConstraintProjector) – wraps any multi-output regressor and projects its predictions onto the constraints (the KKT projection of hard-constrained neural networks; Chen, Constante Flores and Li 2024), which can only reduce the error when the truth satisfies the constraints.

- [`ConformalRegressor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ConformalRegressor.html#datareconciliation.learning.ConformalRegressor) – split-conformal prediction intervals.

Iterative PCA, reconciling transformers, constraint projection of predictions, conformal intervals.

## Classes

| [`PCAConstraints`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.PCAConstraints.html#datareconciliation.learning.PCAConstraints)(n_constraints[, iterative, ...]) | Linear constraints and error variances learned from data (iterative PCA). |
|---|---|
| [`ReconcilingTransformer`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ReconcilingTransformer.html#datareconciliation.learning.ReconcilingTransformer)(A, sigma[, columns, ...]) | Reconcile the measured columns of `X` against `Ax+b=0`. |
| [`ConstraintProjector`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ConstraintProjector.html#datareconciliation.learning.ConstraintProjector)(estimator, A[, c, W]) | Make the predictions of a multi-output regressor satisfy `Ay=c`. |
| [`ConformalRegressor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.learning.ConformalRegressor.html#datareconciliation.learning.ConformalRegressor)([estimator, alpha, ...]) | Split conformal prediction intervals around any regressor. |
