> Data reconciliation in Python: where models meet measurements

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.design.evaluate_sensor_set.html

# datareconciliation.design.evaluate_sensor_set

datareconciliation.design.evaluate_sensor_set(*A*, *sensors*, *sigma*, *key=None*, *regimes=None*, *cost=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/design.html#evaluate_sensor_set)

Score one sensor set.

Parameters:

**A**`constraint``matrix` (`or``a`[`list`](https://docs.python.org/3/builtins/stdtypes.html#list)`of``matrices`, `one``per``operating``regime`, `via``regimes`).

**sensors**`indices``of``measured` variables.

**sigma**`standard``deviation``of``a``measurement``of``each``variable` (`vector``over`[`all`](https://docs.python.org/3/builtins/functions.html#all)`variables`).

**key**`variables``whose``precision``matters` (default: [`all`](https://docs.python.org/3/builtins/functions.html#all)).

**cost**`cost``of``measuring``each``variable` (`default` 1 `each`).
