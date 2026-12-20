> Two classical examples, reconciled with their published data. In the heat exchanger with a bypass of Narasimhan and Jordache (1999, Examples 7-1 to 7-4) the meter of stream 2 reads 4 units too high;

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/06_gross/plot_06_classics.html

# The tests on classical data: a biased meter and an unsuspected leak

Two classical examples, reconciled with their published data. In the heat exchanger with a bypass of Narasimhan and Jordache (1999, Examples 7-1 to 7-4) the meter of stream 2 reads 4 units too high; the example computes the global test, the constraint (nodal) tests, the measurement test and the GLR test of the book. In the example of Crowe, Garcia Campos and Hrymak (1983, Example 2) three units in series lose 5 units through a leak in the second one, which is not in the model; the imbalances of all envelopes of units and the GLR test with leak hypotheses point at it.

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
from datareconciliation import (glr_test, global_test, measurement_test,
                                nodal_test, reconcile_linear)
from datareconciliation.benchmarks import [heat_exchanger_bypass](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.heat_exchanger_bypass.html#datareconciliation.benchmarks.heat_exchanger_bypass)

net, data = [heat_exchanger_bypass](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.heat_exchanger_bypass.html#datareconciliation.benchmarks.heat_exchanger_bypass)()
A, names = net.incidence(), net.stream_names
y = data["measured"].to_numpy().copy()
y[1] = 68.45                                 # stream 2 biased by +4
res = reconcile_linear(A, y, [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(6), names=names)
print("reconciled:", [np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(res.x_hat, 2))
print(f"global test: {global_test(res)['statistic']:.3f}")
print("nodal tests:", nodal_test(res)["z"].abs().round(4).to_list())
mt = measurement_test(res)
print("measurement tests:", mt["z"].abs().round(4).to_list())
print("GLR:", glr_test(res).set_index("location")["statistic"]
      .reindex(names).round(4).to_list())
from datareconciliation.benchmarks import [crowe_leak_example](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.crowe_leak_example.html#datareconciliation.benchmarks.crowe_leak_example)

net2, d2 = [crowe_leak_example](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.crowe_leak_example.html#datareconciliation.benchmarks.crowe_leak_example)()
A2 = net2.incidence()
y2, s2 = d2["measured"].to_numpy(), d2["sigma"].to_numpy()
units = ["U1", "U2", "U3"]
for env in [(0,), (1,), (2,), (0, 1), (0, 2), (1, 2), (0, 1, 2)]:
    row = A2[list(env)].sum(axis=0)          # balance of the envelope
    e = row @ y2
    print(f"envelope {'+'.join(units[k] for k in env):9s} imbalance "
          f"{e:5.1f}  |z| = {abs(e) / [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(row @ (s2**2 * row)):.2f}")
r2 = reconcile_linear(A2, y2, s2, names=net2.stream_names)
print(f"global test {global_test(r2)['statistic']:.2f}, "
      f"reconciled {[np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(r2.x_hat, 3)}")
print(glr_test(r2, A=A2, leaks=True)[["type", "location", "statistic",
                                      "magnitude"]].round(3).to_string())
A3 = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)([A2, [0, -1, 0]])       # the leak as a stream
m3 = [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[[np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(4, bool), False]
r3 = reconcile_linear(A3, [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[y2, [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)], [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[s2, [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)], measured=m3)
print(f"with the leak: {[np.round](https://numpy.org/doc/stable/reference/generated/numpy.round.html#numpy.round)(r3.x_hat, 2)}, "
      f"global test {global_test(r3)['statistic']:.3f}")

```

```
reconciled: [100.89  65.83  35.05  65.83  35.05 100.89]
global test: 16.674
nodal tests: [0.687, 3.0052, 1.2657, 1.0161]
measurement tests: [1.2533, 3.2047, 0.494, 2.0004, 1.6983, 2.4577]
GLR: [1.5708, 10.2704, 0.244, 4.0017, 2.8843, 6.0401]
envelope U1        imbalance  -2.5  |z| = 1.77
envelope U2        imbalance   4.5  |z| = 3.18
envelope U3        imbalance   1.0  |z| = 0.71
envelope U1+U2     imbalance   2.0  |z| = 1.41
envelope U1+U3     imbalance  -1.5  |z| = 0.75
envelope U2+U3     imbalance   5.5  |z| = 3.89
envelope U1+U2+U3  imbalance   3.0  |z| = 2.12
global test 17.69, reconciled [97.875 97.875 97.875 97.875]
   type location  statistic  magnitude
0  leak   unit 2     14.063     -3.750
1  bias       F2     13.021      4.167
2  bias       F4      7.521     -3.167
3  leak   unit 3      7.521     -3.167
4  bias       F3      2.521     -1.833
5  bias       F1      0.521      0.833
6  leak   unit 1      0.521     -0.833
with the leak: [99.75 99.75 96.   96.    3.75], global test 3.625

```

Test statistics of the biased heat exchanger example, squared where needed so that all are on the chi-square(1) scale of the GLR test.

```Python
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.5))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(6)
glr = glr_test(res).set_index("location")["statistic"].reindex(names)
ax.bar(pos - 0.2, mt["z"].abs() ** 2, 0.4, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
       label="measurement test, squared")
ax.bar(pos + 0.2, glr, 0.4, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], label="GLR test")
ax.axhline(1.96 ** 2, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"], ls="--", lw=1,
           label="5 % critical value (3.84)")
ax.set_xticks(pos, names)
ax.set_ylabel("test statistic")
ax.legend(fontsize=7, loc="upper right")
[plt.show](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.show.html#matplotlib.pyplot.show)()

```

![plot 06 classics](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_06_classics_001.png)

**Total running time of the script:** (0 minutes 0.080 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
