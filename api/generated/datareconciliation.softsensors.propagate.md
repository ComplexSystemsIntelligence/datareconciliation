> Standard uncertainty of predict(x) caused by input errors with covariance cov. Returns the prediction, the linearised standard uncertainty u_lin and, with n_mc > 0, the Monte Carlo standard deviation u_mc and the contribution of…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.propagate.html

# datareconciliation.softsensors.propagate

datareconciliation.softsensors.propagate(*predict*, *x*, *cov*, *n_mc=0*, *seed=0*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/uncertainty.html#propagate)

Standard uncertainty of `predict(x)` caused by input errors with covariance `cov`.

Returns the prediction, the linearised standard uncertainty `u_lin` and, with `n_mc>0`, the Monte Carlo standard deviation `u_mc` and the contribution of every input to the linearised variance (`share_*`).

## Examples using `datareconciliation.softsensors.propagate`

!

[How input uncertainty reaches the prediction](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/15_beside/plot_01_uncertainty.html)

How input uncertainty reaches the prediction
