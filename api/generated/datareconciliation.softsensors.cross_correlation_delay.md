> Delay (in samples) at which x best explains y. Returns the lag k maximising |corr(x[t-k], y[t])| and the correlations for k = 0... max_lag. Differencing both series first reduces the effect of slow common trends.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.cross_correlation_delay.html

# datareconciliation.softsensors.cross_correlation_delay

datareconciliation.softsensors.cross_correlation_delay(*x*, *y*, *max_lag=30*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/features.html#cross_correlation_delay)

Delay (in samples) at which `x` best explains `y`.

Returns the lag `k` maximising `|corr(x[t-k],y[t])|` and the correlations for `k=0...max_lag`. Differencing both series first reduces the effect of slow common trends.

## Examples using `datareconciliation.softsensors.cross_correlation_delay`

!

[The debutanizer column: a soft-sensor problem and its delays](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_01_debutanizer.html)

The debutanizer column: a soft-sensor problem and its delays
