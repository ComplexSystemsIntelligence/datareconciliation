> All criteria of one sensor set. Returns a dict with cost, n_sensors, observable (all key variables estimable), redundancy (degree of redundancy: rank of the projected constraints, the degrees of freedom of the global test), trace…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.placement_criteria.html

# datareconciliation.placement.placement_criteria

datareconciliation.placement.placement_criteria(*A*, *q*, *sigma*, *key=None*, *cost=None*, *bias=3.0*, *alpha=0.05*, *N=None*, *absolute=False*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/placement.html#placement_criteria)

All criteria of one sensor set.

Returns a dict with `cost`, `n_sensors`, `observable` (all key variables estimable), `redundancy` (degree of redundancy: rank of the projected constraints, the degrees of freedom of the global test), `trace` (sum of the variances of the key estimates: A-optimality, the measure `J` of Narasimhan and Jordache), `logdet` (`-logdetF`: D-optimality), `lambda_min` (smallest eigenvalue of `F`: E-optimality, the information in the worst-determined direction), `max_sd` (worst standard deviation of a key variable), `min_power` and `mean_power` (measurement test power over the measured variables, 0 for a nonredundant one).

## Examples using `datareconciliation.placement.placement_criteria`

!

[Adding redundancy: precision, estimability and fault detection](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_05_redundancy.html)

Adding redundancy: precision, estimability and fault detection
