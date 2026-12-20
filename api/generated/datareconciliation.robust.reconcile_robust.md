> Robust linear reconciliation by IRLS. The returned result carries the final weights in result.info["weights"]; weights close to zero point at gross errors.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.robust.reconcile_robust.html

# datareconciliation.robust.reconcile_robust

datareconciliation.robust.reconcile_robust(*A*, *y*, *sigma*, *measured=None*, *estimator='huber'*, *names=None*, *b=None*, *max_iter=100*, *tol=1e-08*, ***params*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/robust.html#reconcile_robust)

Robust linear reconciliation by IRLS.

The returned result carries the final weights in `result.info["weights"]`; weights close to zero point at gross errors.
