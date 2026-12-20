> Columns name[t-k] for every input and lag. lags is a maximum lag (3 gives lags 0, 1, 2, 3), a list of lags used for every input, or a dict {column: [lags]}. Rows without a full history are dropped unless dropna=False.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.lagged.html

# datareconciliation.softsensors.lagged

datareconciliation.softsensors.lagged(*X*, *lags=3*, *dropna=True*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/features.html#lagged)

Columns `name[t-k]` for every input and lag.

`lags` is a maximum lag (`3` gives lags 0, 1, 2, 3), a list of lags used for every input, or a dict `{column:[lags]}`. Rows without a full history are dropped unless `dropna=False`.

## Examples using `datareconciliation.softsensors.lagged`

!

[Validation that respects time](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_02_validation.html)

Validation that respects time

!

[From a static regression to a dynamic soft sensor](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/14_datadriven/plot_03_models.html)

From a static regression to a dynamic soft sensor

!

[When not to trust a prediction: the applicability domain](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/17_monitoring/plot_03_domain.html)

When not to trust a prediction: the applicability domain

!

[How long should an adaptive soft sensor remember?](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_01_memory.html)

How long should an adaptive soft sensor remember?
