> Steady-state reconciliation assumes that nothing accumulates: what enters a unit leaves it. During a load change this is false. The separator of the teaching plant holds liquid;

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/07_dynamic/plot_01_steady_state.html

# Is the plant at steady state?

Steady-state reconciliation assumes that nothing accumulates: what enters a unit leaves it. During a load change this is false. The separator of the teaching plant holds liquid; when the throughput steps up, its outflows lag behind its inflow until the level settles, and the separator balance is violated by the accumulation. Steady-state reconciliation then blames the meters, and the global test rejects sample after sample.

The example simulates eight hours of the plant (one sample per minute) with a 10 percent load increase after three hours, detects the steady periods with the R statistic of Cao and Rhinehart (1995) on the separator inflow, and shows where the global test of a sample-by-sample reconciliation rejects.

![global test of steady-state reconciliation (shaded: not steady)](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_steady_state_001.png)

```
samples judged steady: 442 of 480
global test rejects: 5 % of steady samples, 58 % of transient samples

Text(0.0, 1.0, 'global test of steady-state reconciliation (shaded: not steady)')

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import (
    global_test,
    reconcile_linear,
    steady_state_mask,
)
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(6)
net, x0 = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
B = net.incidence()
t = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(480.0)  # minutes
scale = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(t < 180, 1.0, 1.1)  # load step at 3 h
F3 = 180 * scale
lag = [np.zeros_like](https://numpy.org/doc/stable/reference/generated/numpy.zeros_like.html#numpy.zeros_like)(F3)  # separator outflow lags its inflow (tau = 20 min)
lag[0] = F3[0]
for k in range(1, len(t)):
    lag[k] = lag[k - 1] + (F3[k] - lag[k - 1]) / 20.0
X = [np.column_stack](https://numpy.org/doc/stable/reference/generated/numpy.column_stack.html#numpy.column_stack)(
    [
        100 * scale,
        F3,
        F3,
        lag * 92 / 180,
        lag * 88 / 180,
        lag * 80 / 180,
        lag * 8 / 180,
    ]
)
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.5, 2.5, 2.5, 1.2, 1.8, 1.6, 0.4])
Y = X + rng.normal(0, sigma, X.shape)
steady = steady_state_mask(Y[:, 2], r_crit=2.0)
rejects = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [global_test(reconcile_linear(B, y, sigma))["gross_error"] for y in Y]
)
print("samples judged steady: %d of %d" % (steady.sum(), len(t)))
print(
    "global test rejects: %.0f %% of steady samples, %.0f %% of transient "
    "samples"
    % (100 * rejects[steady].mean(), 100 * rejects[~steady].mean())
)
fig, axs = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(2, 1, figsize=(6.2, 3.6), sharex=True)
axs[0].plot(
    t / 60, Y[:, 2], color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], lw=0.7, label="F3 measured"
)
axs[0].plot(
    t / 60,
    Y[:, 3] + Y[:, 4],
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    lw=0.7,
    label="F4 + F5 measured",
)
axs[0].set_ylabel("kg/h")
axs[0].legend(loc="upper left", ncols=2)
for ax in axs:
    ax.fill_between(
        t / 60,
        0,
        1,
        where=~steady,
        transform=ax.get_xaxis_transform(),
        color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"],
        alpha=0.15,
        lw=0,
    )
axs[1].plot(t / 60, rejects.astype(int), "|", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], ms=10)
axs[1].set_yticks([0, 1], ["passed", "rejected"])
axs[1].set_ylim(-0.5, 1.5)
axs[1].set_xlabel("time (h)")
axs[1].set_title(
    "global test of steady-state reconciliation (shaded: not steady)",
    loc="left",
)

```

**Total running time of the script:** (0 minutes 0.254 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
