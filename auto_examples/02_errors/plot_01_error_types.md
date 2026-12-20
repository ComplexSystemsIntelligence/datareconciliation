> A measurement is the true value plus an error, and the error has several components with different causes and different remedies.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/02_errors/plot_01_error_types.html

# The anatomy of a measurement error

A measurement is the true value plus an error, and the error has several components with different causes and different remedies. The example simulates two days of a flow meter on the fresh feed of the teaching plant and adds the components one by one:

1. random error: independent, zero-mean noise from the sensor and the transmitter,

2. systematic error: a constant bias (a calibration offset) and a slow drift (fouling of an orifice plate, ageing of a sensor),

3. gross errors: isolated spikes and a frozen (stuck) signal.

Reconciliation treats the first kind; chapter 6 of the book is about the rest.

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(1)
t = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(0, 48, 0.1)  # hours
x = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(
    t < 20, 100.0, 108.0
)  # true flow, kg/h: a load change at 20 h
random = rng.normal(0, 1.5, t.size)  # sigma = 1.5 kg/h
bias = 3.0  # calibration offset
drift = (
    [np.clip](https://numpy.org/doc/stable/reference/generated/numpy.clip.html#numpy.clip)(t - 30, 0, None) * 0.25
)  # drift of 0.25 kg/h per hour after 30 h
gross = [np.zeros_like](https://numpy.org/doc/stable/reference/generated/numpy.zeros_like.html#numpy.zeros_like)(t)
gross[[60, 61, 250]] = [14.0, 11.0, -16.0]  # spikes
y = x + random + bias + drift + gross
frozen = (t > 38) & (t < 42)
y[frozen] = y[
    [np.argmax](https://numpy.org/doc/stable/reference/generated/numpy.argmax.html#numpy.argmax)(frozen) - 1
]  # the transmitter freezes for four hours

```

The four panels show the signal as the components are added.

```Python
fig, axs = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(4, 1, figsize=(6.2, 6.2), sharex=True)
steps = [
    ("random error only", x + random),
    ("+ constant bias", x + random + bias),
    ("+ drift after 30 h", x + random + bias + drift),
    ("+ spikes and a frozen signal (gross errors)", y),
]
for ax, (title, sig) in zip(axs, steps):
    ax.plot(t, sig, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], lw=0.7, label="measured")
    ax.plot(t, x, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], lw=1.4, label="true value")
    ax.set_title(title, loc="left")
    ax.set_ylabel("kg/h")
    ax.set_ylim(80, 130)
axs[0].legend(ncols=2, loc="upper left")
axs[-1].axvspan(38, 42, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"], alpha=0.15, lw=0)
axs[-1].set_xlabel("time (h)")

```

![random error only, + constant bias, + drift after 30 h, + spikes and a frozen signal (gross errors)](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_error_types_001.png)

```
Text(0.5, 33.339859375, 'time (h)')

```

## Gaussian or not?

Reconciliation by weighted least squares is optimal when the random errors are Gaussian. Real errors often have heavier tails: a few large deviations are far more frequent than the normal distribution allows. The second figure compares a normal error with a Student-t error of three degrees of freedom scaled to the same standard deviation, and counts the errors beyond three sigma.

```Python
n = 100_000
e_norm = rng.normal(0, 1, n)
nu = 3
e_t = rng.standard_t(nu, n) / [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(nu / (nu - 2))  # unit variance
print(
    "share beyond 3 sigma: normal %.4f, Student-t(3) %.4f"
    % ([np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(np.abs(e_norm) > 3), [np.mean](https://numpy.org/doc/stable/reference/generated/numpy.mean.html#numpy.mean)(np.abs(e_t) > 3))
)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.6))
bins = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(-6, 6, 121)
ax.hist(
    e_norm,
    bins,
    density=True,
    histtype="step",
    lw=1.5,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="normal",
)
ax.hist(
    e_t,
    bins,
    density=True,
    histtype="step",
    lw=1.5,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"],
    label="Student-t, 3 d.o.f.",
)
ax.set_yscale("log")
ax.set_ylim(1e-5, 1)
ax.set_xlabel("error / standard deviation")
ax.set_ylabel("density")
ax.legend()

```

![plot 01 error types](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_error_types_002.png)

```
share beyond 3 sigma: normal 0.0029, Student-t(3) 0.0136

<matplotlib.legend.Legend object at 0x7f931c4038f0>

```

**Total running time of the script:** (0 minutes 0.398 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
