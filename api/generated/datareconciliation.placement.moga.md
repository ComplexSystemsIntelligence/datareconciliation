> Multi-objective GA of Fonseca and Fleming (1993). The rank of a design is one plus the number of designs that dominate it;

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.moga.html

# datareconciliation.placement.moga

datareconciliation.placement.moga(*problem*, *pop_size=40*, *generations=60*, *crossover=0.9*, *mutation=None*, *sigma_share=0.1*, *seed=0*, *ref=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/placement.html#moga)

Multi-objective GA of Fonseca and Fleming (1993).

The rank of a design is one plus the number of designs that dominate it; fitness is assigned by rank and shared among designs that are closer than `sigma_share` in the normalised objective space; parents are chosen by stochastic universal sampling; the population is replaced by the children (no elitism – the non-dominated designs are kept in an external archive).

## Examples using `datareconciliation.placement.moga`

!

[Multi-objective metaheuristics on the steam network](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_06_metaheuristics.html)

Multi-objective metaheuristics on the steam network
