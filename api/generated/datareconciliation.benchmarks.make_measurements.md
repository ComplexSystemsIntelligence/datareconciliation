> Noisy measurements of the true values, with optional constant biases. sigma is absolute, or relative to the true value if relative=True. Reconciling a plant with unmeasured flows

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.make_measurements.html

# datareconciliation.benchmarks.make_measurements

datareconciliation.benchmarks.make_measurements(*x_true*, *sigma*, *n=1*, *bias=None*, *seed=0*, *relative=False*)[[source]](https://complexsystemsintelligence.github.io/datareconciliation/_modules/datareconciliation/benchmarks/networks.html#make_measurements)

Noisy measurements of the true values, with optional constant biases.

`sigma` is absolute, or relative to the true value if `relative=True`.

## Examples using `datareconciliation.benchmarks.make_measurements`

!

[Reconciling a plant with unmeasured flows](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_02_partially_measured.html)

Reconciling a plant with unmeasured flows

!

[How much more precise are the reconciled values?](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_03_precision.html)

How much more precise are the reconciled values?

!

[Bounds: when least squares returns a negative flow](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_05_bounds.html)

Bounds: when least squares returns a negative flow

!

[A biased meter: smearing and the statistical tests](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_01_smearing_tests.html)

A biased meter: smearing and the statistical tests

!

[Identifying gross errors: serial elimination and its limits](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_02_identification.html)

Identifying gross errors: serial elimination and its limits

!

[The full posterior of a flow near its bound](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/12_modern/plot_02_bounded_posterior.html)

The full posterior of a flow near its bound
