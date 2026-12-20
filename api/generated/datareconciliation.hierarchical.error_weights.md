> Weight (covariance) matrix from validation errors, one column per series. kind="variance" gives a diagonal matrix (WLS); kind="covariance" the full sample covariance, optionally shrunk towards its diagonal (MinT-shrink).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.hierarchical.error_weights.html

# datareconciliation.hierarchical.error_weights

datareconciliation.hierarchical.error_weights(*errors*, *kind='variance'*, *shrink=0.0*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/hierarchical.html#error_weights)

Weight (covariance) matrix from validation errors, one column per series.

`kind="variance"` gives a diagonal matrix (WLS); `kind="covariance"` the full sample covariance, optionally shrunk towards its diagonal (MinT-shrink). `kind="identity"` gives OLS reconciliation.
