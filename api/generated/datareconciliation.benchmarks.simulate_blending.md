> Tank with feeds F1 (concentration c1) and F2 (c2) and gravity outflow. Mass: area dh/dt = F1 + F2 - k_out sqrt(h) Component: area h dc/dt = F1 (c1 - c) + F2 (c2 - c)

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_blending.html

# datareconciliation.benchmarks.simulate_blending

datareconciliation.benchmarks.simulate_blending(*n=600*, *dt=1.0*, *area=2.0*, *k_out=0.8*, *seed=0*, *sd=(0.03,0.02,0.01,0.004)*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/benchmarks/processes.html#simulate_blending)

Tank with feeds F1 (concentration c1) and F2 (c2) and gravity outflow.

Mass: area dh/dt = F1 + F2 - k_out sqrt(h) Component: area h dc/dt = F1 (c1 - c) + F2 (c2 - c)

Measured: level h, outflow Fout, product concentration c and feed flow F1. F2 is unmeasured and drifts (random walk with a step at the middle).
