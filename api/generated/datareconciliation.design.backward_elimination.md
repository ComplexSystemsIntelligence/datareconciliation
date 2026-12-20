> Start from all meters and remove, one at a time, the one whose removal hurts least.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.design.backward_elimination.html

# datareconciliation.design.backward_elimination

datareconciliation.design.backward_elimination(*A*, *sigma*, *key=None*, *cost=None*, *min_sensors=None*, *regimes=None*, *keep=()*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/design.html#backward_elimination)

Start from all meters and remove, one at a time, the one whose removal hurts least.

At every step the meter whose removal increases the mean standard deviation of the key variables least (per unit of cost saved) is removed, as long as the key variables stay observable. For precision objectives this often finds better designs than forward selection, which has to choose meters before the network is observable. Returns the sequence of designs from the full set down.
