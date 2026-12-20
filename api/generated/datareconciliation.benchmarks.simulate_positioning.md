> Two tags on a forklift moving along a track, measured with noise. The tags are mounted distance metres apart along the direction of travel, so x2 - x1 = distance * cos(heading) and y2 - y1 = distance * sin(heading).

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_positioning.html

# datareconciliation.benchmarks.simulate_positioning

datareconciliation.benchmarks.simulate_positioning(*n=400*, *distance=1.2*, *sd=0.15*, *seed=0*, *outlier_zone=(4.0,6.0)*, *outlier_bias=0.6*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/benchmarks/processes.html#simulate_positioning)

Two tags on a forklift moving along a track, measured with noise.

The tags are mounted `distance` metres apart along the direction of travel, so `x2-x1=distance*cos(heading)` and `y2-y1=distance*sin(heading)`. Inside `outlier_zone` (x coordinate of the truck) the second tag has a layout-related bias, e.g. a metal rack.
