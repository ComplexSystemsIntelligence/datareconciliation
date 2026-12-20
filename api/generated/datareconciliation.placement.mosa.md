> Pareto-archived multi-objective simulated annealing. A single design moves by flipping one sensor. A move that the current design does not dominate is accepted;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.mosa.html

# datareconciliation.placement.mosa

datareconciliation.placement.mosa(*problem*, *iterations=2400*, *t0=1.0*, *t_end=0.001*, *restarts=4*, *seed=0*, *ref=None*, *report_every=40*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/placement.html#mosa)

Pareto-archived multi-objective simulated annealing.

A single design moves by flipping one sensor. A move that the current design does not dominate is accepted; otherwise it is accepted with probability `exp(-Delta/T)`, where `Delta` is the largest normalised deterioration of an objective and `T` falls geometrically from `t0` to `t_end`. Every accepted feasible design is offered to the archive of non-dominated designs; the walk restarts `restarts` times from a random archive member to spread along the front (after Suppapitnarm et al., 2000).

## Examples using `datareconciliation.placement.mosa`

!

[Multi-objective metaheuristics on the steam network](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_06_metaheuristics.html)

Multi-objective metaheuristics on the steam network
