> Measurement network design. Which streams should be measured, and with which instruments? A candidate sensor set is judged by observability – can every variable of interest be estimated?

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/design.html

# Measurement network design

Measurement network design.

Which streams should be measured, and with which instruments? A candidate sensor set is judged by

- observability – can every variable of interest be estimated?

- redundancy – how many measurements can be checked against the balances (only redundant measurements can be corrected and tested for gross errors)?

- precision – the standard deviation of the reconciled key variables;

- cost.

Several operating regimes can be handled at once by evaluating the precision with the constraint matrix (or linearised model) of each regime, following the idea of operating-regime-based sensor placement (Dorgo, Haragovics and Abonyi, 2019).

Evaluation, enumeration, Pareto fronts, forward and backward greedy placement.

## Functions

| [`evaluate_sensor_set`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.design.evaluate_sensor_set.html#datareconciliation.design.evaluate_sensor_set)(A, sensors, sigma[, ...]) | Score one sensor set. |
|---|---|
| [`enumerate_sensor_sets`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.design.enumerate_sensor_sets.html#datareconciliation.design.enumerate_sensor_sets)(A, sigma[, key, cost, ...]) | Exhaustive evaluation of all sensor sets of the given sizes (small networks only). |
| [`pareto_front`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.design.pareto_front.html#datareconciliation.design.pareto_front)(df[, cost, quality]) | Non-dominated sensor sets: no other set is both cheaper and more precise. |
| [`greedy_placement`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.design.greedy_placement.html#datareconciliation.design.greedy_placement)(A, sigma[, key, cost, ...]) | Add sensors one by one, each time the one with the best precision gain per cost. |
| [`backward_elimination`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.design.backward_elimination.html#datareconciliation.design.backward_elimination)(A, sigma[, key, cost, ...]) | Start from all meters and remove, one at a time, the one whose removal hurts least. |
