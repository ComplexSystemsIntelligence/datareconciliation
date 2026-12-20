> Pass every column of Z through a well-mixed vessel with residence time tau. Solves tau(t) dz/dt = Z(t) - z exactly for inputs held constant over each sampling interval dt; tau may vary in time (a scalar or one value per sample).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.softsensors.mixing_filter.html

# datareconciliation.softsensors.mixing_filter

datareconciliation.softsensors.mixing_filter(*Z*, *tau*, *dt*, *z0=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/softsensors/hybrid.html#mixing_filter)

Pass every column of `Z` through a well-mixed vessel with residence time `tau`.

Solves `tau(t)dz/dt=Z(t)-z` exactly for inputs held constant over each sampling interval `dt`; `tau` may vary in time (a scalar or one value per sample). This is the known dynamic part of a serial hybrid model of a property that mixes linearly in a continuous stirred vessel (the logarithm of the melt index in a polymerisation reactor, a concentration in a buffer tank). Because the filter is linear, a model that is linear in its parameters before the filter stays linear after it.

## Examples using `datareconciliation.softsensors.mixing_filter`

!

[A melt-index soft sensor: learned kinetics, known mixing, reconciled flows](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_02_melt_index.html)

A melt-index soft sensor: learned kinetics, known mixing, reconciled flows

!

[Matching the adaptation to the change: a catalyst that loses activity](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_02_drift.html)

Matching the adaptation to the change: a catalyst that loses activity

!

[Retraining under control: policy, registry and shadow operation](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_03_lifecycle.html)

Retraining under control: policy, registry and shadow operation
