> Least squares assumes zero-mean errors. When one meter is biased, reconciliation does not leave the bias where it is: it spreads it over every meter that shares a balance with the faulty one. This is called smearing.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_01_smearing_tests.html

# A biased meter: smearing and the statistical tests

Least squares assumes zero-mean errors. When one meter is biased, reconciliation does not leave the bias where it is: it spreads it over every meter that shares a balance with the faulty one. This is called *smearing*. The statistical tests work on the same quantities and turn the spread back into evidence.

The steam network of the book has twelve flow meters (S4, S6, S8 and S16 are not measured) with standard deviations of 2.5 percent of the flow. The boiler steam meter S3 reads 12 t/h too high, about four standard deviations. The example shows the adjustments of all meters and the three classical tests:

- the global test: one chi-square statistic for all balances,

- the nodal test: one standardised residual per projected balance,

- the measurement test: one standardised adjustment per meter.

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import global_test, measurement_test, reconcile
from datareconciliation.benchmarks import [make_measurements](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.make_measurements.html#datareconciliation.benchmarks.make_measurements), [steam_network](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.steam_network.html#datareconciliation.benchmarks.steam_network)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
net, x_true = [steam_network](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.steam_network.html#datareconciliation.benchmarks.steam_network)()
meters = [
    s for s in net.stream_names if s not in ("S4", "S6", "S8", "S16")
]
sigma = (0.025 * x_true).clip(lower=0.5)
y = [make_measurements](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.make_measurements.html#datareconciliation.benchmarks.make_measurements)(
    x_true, sigma.to_numpy(), seed=3, bias={"S3": 12.0}
).iloc[0]
res = reconcile(net, {s: y[s] for s in meters}, sigma[meters].to_dict())
print(global_test(res))
mt = measurement_test(res)
mt.index = meters
print(mt[["adjustment", "z"]].round(2).T)

```

```
{'statistic': 19.83319983680728, 'critical': 11.070497693516351, 'dof': 5, 'p_value': 0.001343069372090722, 'gross_error': True}
              S1    S2     S3    S5    S7  ...   S11   S12   S13   S14   S15
adjustment -0.13 -6.43  14.98  0.23 -0.36  ...  0.65 -0.74 -0.23 -0.95 -0.15
z          -2.04 -2.04   4.18  0.29 -1.49  ...  0.43 -1.49 -0.15 -1.08 -1.08

[2 rows x 12 columns]

```

The global test rejects. The adjustments are spread over the meters around the boiler and the headers, but the standardised adjustment of S3 is the largest.

```Python
fig, axs = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(6.4, 2.7), sharey=True)
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(meters))
adj_sig = res.adjustment[net.mask(meters)] / sigma[meters].to_numpy()
axs[0].barh(
    pos,
    adj_sig,
    color=[
        [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"] if m == "S3" else [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"] for m in meters
    ],
)
axs[0].set_xlabel("adjustment / σ")
axs[0].set_title("smearing", loc="left")
axs[1].barh(
    pos,
    np.abs(mt["z"]),
    color=[
        [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"] if m == "S3" else [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"] for m in meters
    ],
)
axs[1].axvline(
    mt["critical"].iloc[0], color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], ls="--", lw=1
)
axs[1].set_xlabel("|measurement test statistic|")
axs[1].set_title("measurement test", loc="left")
axs[0].set_yticks(pos, meters)
axs[0].invert_yaxis()

```

![smearing, measurement test](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_smearing_tests_001.png)

**Total running time of the script:** (0 minutes 0.128 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
