> Power of the measurement test for a bias of bias standard deviations (or of bias in the units of the variables if absolute).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.detection_power.html

# datareconciliation.placement.detection_power

datareconciliation.placement.detection_power(*A*, *q*, *sigma*, *bias=3.0*, *alpha=0.05*, *N=None*, *absolute=False*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/placement.html#detection_power)

Power of the measurement test for a bias of `bias` standard deviations (or of `bias` in the units of the variables if `absolute`).

For each measured variable `j` the standardised adjustment has mean `delta_j=bsqrt(W_jj)/sigma_j^2` under a bias `b=bias*sigma_j`, where `W` is the covariance of the adjustments; the power is `P(|z|>z_c)` with the Šidák-corrected critical value. A nonredundant measurement has power 0. Returns a vector over all variables (nan where not measured).

## Examples using `datareconciliation.placement.detection_power`

!

[Adding redundancy: precision, estimability and fault detection](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/09_design/plot_05_redundancy.html)

Adding redundancy: precision, estimability and fault detection
