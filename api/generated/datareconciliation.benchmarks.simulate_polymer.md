> Simulate the reactor; time in hours, flows in t/h. Columns: true r, T, E, V, P, tau, lnMI_i, lnMI; measured r_meas, T_meas, E_meas, V_meas, P_meas; laboratory lnMI_lab (NaN between samples) and the grade index.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_polymer.html

# datareconciliation.benchmarks.simulate_polymer

datareconciliation.benchmarks.simulate_polymer(*days=40.0*, *dt=0.1*, *grade_days=3.0*, *lab_every=4.0*, *sigma=None*, *lab_sigma=0.04*, *seed=0*, *reactor=None*, *grade_order=None*, *shift=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/benchmarks/polymer.html#simulate_polymer)

Simulate the reactor; time in hours, flows in t/h.

Columns: true `r`, `T`, `E`, `V`, `P`, `tau`, `lnMI_i`, `lnMI`; measured `r_meas`, `T_meas`, `E_meas`, `V_meas`, `P_meas`; laboratory `lnMI_lab` (NaN between samples) and the `grade` index. `shift` is an optional function of time (h) added to `lnMI_i`: a change of the catalyst or of an impurity level that the online measurements do not see (concept drift).

## Examples using `datareconciliation.benchmarks.simulate_polymer`

!

[A melt-index soft sensor: learned kinetics, known mixing, reconciled flows](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/16_hybrid/plot_02_melt_index.html)

A melt-index soft sensor: learned kinetics, known mixing, reconciled flows

!

[Matching the adaptation to the change: a catalyst that loses activity](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_02_drift.html)

Matching the adaptation to the change: a catalyst that loses activity

!

[Retraining under control: policy, registry and shadow operation](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/18_adaptation/plot_03_lifecycle.html)

Retraining under control: policy, registry and shadow operation
