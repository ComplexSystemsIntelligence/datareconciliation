> Indirect estimate of measurement error variances from balance residuals. For fully measured linear constraints the residuals r = A y of steady samples have covariance A Sigma A^T.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.estimate_variances.html

# datareconciliation.linear.estimate_variances

datareconciliation.linear.estimate_variances(*A*, *Y*, *nonnegative=True*, *return_rank=False*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/linear.html#estimate_variances)

Indirect estimate of measurement error variances from balance residuals.

For fully measured linear constraints the residuals `r=Ay` of steady samples have covariance `ASigmaA^T`. With a diagonal `Sigma` this is linear in the unknown variances, so they can be fitted by least squares to the sample covariance of the residuals (the indirect method of Almasy and Mah, 1984). Unlike the direct method (the variance of each signal), the result is not inflated by true process variations, because the true values satisfy the balances and cancel from `r`.

Only as many variances (or combinations of them) can be identified as the rank of the linear system that links them to the residual covariance; a single balance identifies only the sum of its variances. When the rank is smaller than the number of variances a `UserWarning` is issued, and with `return_rank=True` the rank is returned as well.
