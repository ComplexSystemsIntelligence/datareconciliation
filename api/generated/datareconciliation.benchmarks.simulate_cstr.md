> Simulate the CSTR with piecewise-constant inputs sampled every dt. Tc, CAf and Tf are callables of time or constants. noise maps column names to measurement standard deviations; noisy columns get the suffix _meas.

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.simulate_cstr.html

# datareconciliation.benchmarks.simulate_cstr

datareconciliation.benchmarks.simulate_cstr(*t_end=60.0*, *dt=0.1*, *Tc=None*, *CAf=None*, *Tf=None*, *noise=None*, *x0=None*, *seed=0*, *model=None*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/benchmarks/cstr.html#simulate_cstr)

Simulate the CSTR with piecewise-constant inputs sampled every `dt`.

`Tc`, `CAf` and `Tf` are callables of time or constants. `noise` maps column names to measurement standard deviations; noisy columns get the suffix `_meas`.

## Examples using `datareconciliation.benchmarks.simulate_cstr`

!

[Moving-horizon estimation of a nonlinear reactor](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/07_dynamic/plot_03_mhe_cstr.html)

Moving-horizon estimation of a nonlinear reactor
