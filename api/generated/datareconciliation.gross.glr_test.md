> Generalised likelihood ratio test for biases (and optionally leaks). For a fault signature f (in the projected residual space) the statistic is T = (f^T V^-1 r)^2 / (f^T V^-1 f) and the estimated magnitude is (f^T V^-1 r) / (f^T…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.gross.glr_test.html

# datareconciliation.gross.glr_test

datareconciliation.gross.glr_test(*res*, *A=None*, *leaks=False*, *alpha=0.05*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/gross.html#glr_test)

Generalised likelihood ratio test for biases (and optionally leaks).

For a fault signature `f` (in the projected residual space) the statistic is `T=(f^TV^-1r)^2/(f^TV^-1f)` and the estimated magnitude is `(f^TV^-1r)/(f^TV^-1f)`. A bias in measurement `j` has signature `Ge_j`. A leak from unit `k` needs the original constraint matrix `A` and the projection; here a leak is modelled as an additional unmeasured outflow of unit `k`, so its signature is `-Q2^Te_k`, which we recover as the change of the residual when `A` gets that extra column.
