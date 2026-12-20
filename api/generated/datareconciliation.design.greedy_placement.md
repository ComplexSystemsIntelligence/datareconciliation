> Add sensors one by one, each time the one with the best precision gain per cost. Stops when the budget is exhausted, the target precision is met, or no sensor improves the design. Returns the sequence of designs.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.design.greedy_placement.html

# datareconciliation.design.greedy_placement

datareconciliation.design.greedy_placement(*A*, *sigma*, *key=None*, *cost=None*, *budget=None*, *target_sd=None*, *start=()*, *regimes=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/design.html#greedy_placement)

Add sensors one by one, each time the one with the best precision gain per cost.

Stops when the budget is exhausted, the target precision is met, or no sensor improves the design. Returns the sequence of designs.
