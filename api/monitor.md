> Process and model monitoring. PCAMonitor – multivariate statistical process control with Hotelling’s T^2 and the squared prediction error Q (SPE), including contribution plots.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/monitor.html

# Monitoring

Process and model monitoring.

- [`PCAMonitor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.PCAMonitor.html#datareconciliation.monitor.PCAMonitor) – multivariate statistical process control with Hotelling’s T^2 and the squared prediction error Q (SPE), including contribution plots.

- [`ewma()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.ewma.html#datareconciliation.monitor.ewma), [`cusum()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.cusum.html#datareconciliation.monitor.cusum), [`PageHinkley`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.PageHinkley.html#datareconciliation.monitor.PageHinkley) – univariate change detectors used on residuals (balance residuals, laboratory minus prediction).

- [`population_stability_index()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.population_stability_index.html#datareconciliation.monitor.population_stability_index) – input drift between a reference and a current sample.

- [`BalanceMonitor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.BalanceMonitor.html#datareconciliation.monitor.BalanceMonitor) – runs a reconciliation on every sample and keeps the global test statistic and the suspect measurements as a time series.

Balance monitors, CUSUM, EWMA, Page-Hinkley and signal quality checks.

## Classes

| [`PCAMonitor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.PCAMonitor.html#datareconciliation.monitor.PCAMonitor)([n_components, alpha]) | PCA-based monitoring with T^2 and Q statistics. |
|---|---|
| [`PageHinkley`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.PageHinkley.html#datareconciliation.monitor.PageHinkley)([delta, threshold, alpha, ...]) | Page--Hinkley test for an increase of the mean (concept drift detector). |
| [`BalanceMonitor`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.BalanceMonitor.html#datareconciliation.monitor.BalanceMonitor)(A, sigma, names[, alpha, records]) | Reconcile every incoming sample and keep the balance statistics. |

## Functions

| [`ewma`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.ewma.html#datareconciliation.monitor.ewma)(x[, lam, mu0, sigma, L]) | EWMA chart with time-varying limits. |
|---|---|
| [`cusum`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.cusum.html#datareconciliation.monitor.cusum)(x[, mu0, sigma, k, h]) | Tabular two-sided CUSUM (`k` and `h` in units of sigma). |
| [`population_stability_index`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.population_stability_index.html#datareconciliation.monitor.population_stability_index)(reference, current) | PSI between two samples of one variable (quantile bins of the reference). |
| [`signal_quality`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.monitor.signal_quality.html#datareconciliation.monitor.signal_quality)(x[, low, high, ...]) | Basic validity checks of one raw signal before it reaches reconciliation. |
