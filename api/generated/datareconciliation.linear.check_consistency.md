> Largest violation of A x + b = 0 at its least-squares solution, relative to the scale of b; raises ReconciliationError when the constraints contradict each other (no x satisfies them all).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.check_consistency.html

# datareconciliation.linear.check_consistency

datareconciliation.linear.check_consistency(*A*, *b*, *tol=1e-08*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/linear.html#check_consistency)

Largest violation of `Ax+b=0` at its least-squares solution, relative to the scale of `b`; raises [`ReconciliationError`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.ReconciliationError.html#datareconciliation.linear.ReconciliationError) when the constraints contradict each other (no `x` satisfies them all). Repeated consistent equations are allowed.
