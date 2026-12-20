> The objectives of a sensor placement problem. models of several operating regimes); a design is then judged by its worst regime. - maximises (e.g. "-min_power").

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.SensorPlacementProblem.html

# datareconciliation.placement.SensorPlacementProblem

classdatareconciliation.placement.SensorPlacementProblem(*A=None*, *sigma=None*, *cost=None*, *key=None*, *objectives=('cost'*, *'trace'*, *'-min_power')*, *regimes=None*, *fixed=()*, *bias=3.0*, *alpha=0.05*, *absolute=False*, *_cache=<factory>*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/placement.html#SensorPlacementProblem)

Bases: [`object`](https://docs.python.org/3/builtins/functions.html#object)

The objectives of a sensor placement problem.

Parameters:

**A**`constraint``matrix`, `or``regimes`: `a`[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``matrices` (`local``linear`

models of several operating regimes); a design is then judged by its worst regime.

**sigma**`standard``deviation``of``a``sensor``on``each` variable.

**cost**`cost``of``a``sensor``on``each` variable.

**key**`variables``that``must``be``observable``and``whose``precision` counts.

**objectives**`names``of``criteria` (`see`[`placement_criteria()`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.placement_criteria.html#datareconciliation.placement.placement_criteria)); `a``leading`

`-` maximises (e.g. `"-min_power"`).

**fixed**`variables``that``are``always``measured` (`existing``meters`).

**bias, alpha, absolute**`size``of``the``bias``for``the``detection``power` (`in`

standard deviations of each sensor, or in the units of the variables if `absolute`) and level of the measurement test.

enumerate(*min_size=1*, *max_size=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/placement.html#SensorPlacementProblem.enumerate)

Every sensor set of the given sizes (small problems only).

evaluate(*q*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/placement.html#SensorPlacementProblem.evaluate)

Objective vector (to minimise) and feasibility (key variables observable).

## Examples using `datareconciliation.placement.SensorPlacementProblem`

!

[Minimum observable networks of the ammonia plant](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_04_ammonia.html)

Minimum observable networks of the ammonia plant

!

[Multi-objective metaheuristics on the steam network](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_06_metaheuristics.html)

Multi-objective metaheuristics on the steam network

!

[Sensors for activity-time monitoring on an assembly line](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_07_activity_time.html)

Sensors for activity-time monitoring on an assembly line

!

[A heat exchanger network in two operating regimes](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_08_hen.html)

A heat exchanger network in two operating regimes
