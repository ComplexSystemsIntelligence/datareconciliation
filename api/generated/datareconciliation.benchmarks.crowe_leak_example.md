> Three units in series with a leak in the second one (Crowe et al., 1983). Total mass balances of units U1, U2 and U3 with streams F1 (feed), F2, F3 and F4 (product).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.crowe_leak_example.html

# datareconciliation.benchmarks.crowe_leak_example

datareconciliation.benchmarks.crowe_leak_example()[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/benchmarks/classics.html#crowe_leak_example)

Three units in series with a leak in the second one (Crowe et al., 1983).

Total mass balances of units U1, U2 and U3 with streams F1 (feed), F2, F3 and F4 (product). The true flows are 100, 100, 95 and 95: unit 2 loses 5 units through a leak that is not in the model. Every meter has unit variance.

Returns:

**net**`FlowNetwork`

The model *without* the leak.

**data**`DataFrame`

Columns `true`, `measured` and `sigma`.

## Examples using `datareconciliation.benchmarks.crowe_leak_example`

!

[The tests on classical data: a biased meter and an unsuspected leak](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_06_classics.html)

The tests on classical data: a biased meter and an unsuspected leak
