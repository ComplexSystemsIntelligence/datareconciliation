> Heat exchanger with a bypass (Narasimhan and Jordache, 1999, Fig. 1-2). Stream 1 is split (SPL) into stream 2, which passes the heat exchanger (HX) as stream 4, and stream 3, which passes the bypass valve (VAL) as stream 5;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.heat_exchanger_bypass.html

# datareconciliation.benchmarks.heat_exchanger_bypass

datareconciliation.benchmarks.heat_exchanger_bypass()[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/benchmarks/classics.html#heat_exchanger_bypass)

Heat exchanger with a bypass (Narasimhan and Jordache, 1999, Fig. 1-2).

Stream 1 is split (SPL) into stream 2, which passes the heat exchanger (HX) as stream 4, and stream 3, which passes the bypass valve (VAL) as stream 5; streams 4 and 5 are mixed (MIX) into stream 6. The constraints are `x1-x2-x3=0`, `x2-x4=0`, `x3-x5=0` and `x4+x5-x6=0`.

Returns:

**net**`FlowNetwork`

**data**`DataFrame`

Columns `true` and `measured` (Table 1-1 of the book); every meter has the same standard deviation in the original examples.

## Examples using `datareconciliation.benchmarks.heat_exchanger_bypass`

!

[Observability and redundancy: the heat exchanger with a bypass](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/03_models/plot_04_bypass.html)

Observability and redundancy: the heat exchanger with a bypass

!

[Two classical examples reproduced](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_06_classics.html)

Two classical examples reproduced

!

[The tests on classical data: a biased meter and an unsuspected leak](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_06_classics.html)

The tests on classical data: a biased meter and an unsuspected leak

!

[Several gross errors: elimination, compensation and equivalent sets](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_07_multiple.html)

Several gross errors: elimination, compensation and equivalent sets
