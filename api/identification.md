> Parameter estimation with reconciled data (errors-in-variables). When the measurements that feed a model fit are noisy, ordinary regression, which treats the inputs as exact, gives biased parameters.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/identification.html

# Parameter estimation

Parameter estimation with reconciled data (errors-in-variables).

When the measurements that feed a model fit are noisy, ordinary regression, which treats the inputs as exact, gives biased parameters. The errors-in-variables (EIV) formulation treats every measured variable of every sample as uncertain and estimates the true values and the parameters together:

min_{theta, x_1..x_N} sum_k (y_k - x_k)^T Sigma^-1 (y_k - x_k) subject to f(x_k, theta) = 0 for every sample k,

which is data reconciliation of all samples at once with the parameters as shared unmeasured variables (Kim, Liebman and Edgar 1990). The package solves it by profiling: for a given `theta` every sample is reconciled on its own, and the sum of the reconciliation objectives is minimised over `theta`.

Errors-in-variables estimation of model parameters from reconciled data.

## Classes

| [`EIVResult`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.identification.EIVResult.html#datareconciliation.identification.EIVResult)(theta, theta_sd, X, objective, info) |  |
|---|---|

## Functions

| [`errors_in_variables`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.identification.errors_in_variables.html#datareconciliation.identification.errors_in_variables)(f, Y, sigma, theta0[, ...]) | Errors-in-variables estimation of `theta`in `f(x,theta)=0`. |
|---|---|
| [`profile_objective`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.identification.profile_objective.html#datareconciliation.identification.profile_objective)(f, Y, sigma, theta[, ...]) | Sum of the reconciliation objectives of all samples for fixed parameters. |
