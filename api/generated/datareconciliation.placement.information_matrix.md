> Fisher information of the independent coordinates z of the flows. With x = N z and y = E_q x + e, cov(e) = diag(sigma_q^2), the information is F = N^T E_q^T Sigma^-1 E_q N.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.information_matrix.html

# datareconciliation.placement.information_matrix

datareconciliation.placement.information_matrix(*A*, *q*, *sigma*, *N=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/placement.html#information_matrix)

Fisher information of the independent coordinates `z` of the flows.

With `x=Nz` and `y=E_qx+e`, `cov(e)=diag(sigma_q^2)`, the information is `F=N^TE_q^TSigma^-1E_qN`. The covariance of the reconciled (and estimated) values of *all* variables is `NF^-1N^T`; `F` is singular exactly when some variable is unobservable.
