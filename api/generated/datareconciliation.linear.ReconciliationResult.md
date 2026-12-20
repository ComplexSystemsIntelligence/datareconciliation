> Everything a reconciliation run produces. All vectors are over the full variable list (names); entries of unmeasured variables in y are nan. Measurement adjustments y - x_hat (zero for unmeasured variables).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.linear.ReconciliationResult.html

# datareconciliation.linear.ReconciliationResult

classdatareconciliation.linear.ReconciliationResult(*names*, *measured*, *y*, *sigma*, *x_hat*, *cov_hat*, *observable*, *redundant*, *G*, *c*, *residual*, *V*, *objective=nan*, *info=<factory>*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/linear.html#ReconciliationResult)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

Everything a reconciliation run produces.

All vectors are over the full variable list (`names`); entries of unmeasured variables in `y` are `nan`.

propertyadjustment

Measurement adjustments `y-x_hat` (zero for unmeasured variables).

propertyadjustment_cov

Covariance of the adjustments of the measured variables, `W`.

propertydof

Degrees of freedom of the global test: the rank of the residual covariance `V`, computed with the tolerance of its pseudo-inverse. With exact constraints and a regular measurement covariance this equals the rank of `G`; with constraint errors (`model_cov`) it can be larger.

global_test(*alpha=0.05*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/linear.html#ReconciliationResult.global_test)

Global (chi-square) test of the balance residuals.

Returns `(statistic,criticalvalue,grosserrorsuspected)`.

to_frame()[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/linear.html#ReconciliationResult.to_frame)

Tabular summary: measured and reconciled values with their uncertainties.
