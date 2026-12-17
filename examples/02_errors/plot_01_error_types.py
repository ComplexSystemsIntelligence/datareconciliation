"""
The anatomy of a measurement error
===================================

A measurement is the true value plus an error, and the error has several
components with different causes and different remedies. The example simulates
two days of a flow meter on the fresh feed of the teaching plant and adds the
components one by one:

1. random error: independent, zero-mean noise from the sensor and the
   transmitter,
2. systematic error: a constant bias (a calibration offset) and a slow drift
   (fouling of an orifice plate, ageing of a sensor),
3. gross errors: isolated spikes and a frozen (stuck) signal.

Reconciliation treats the first kind; chapter 6 of the book is about the rest.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(1)

# [snippet:signal]
t = np.arange(0, 48, 0.1)                      # hours
x = np.where(t < 20, 100.0, 108.0)             # true flow, kg/h: a load change at 20 h
random = rng.normal(0, 1.5, t.size)            # sigma = 1.5 kg/h
bias = 3.0                                     # calibration offset
drift = np.clip(t - 30, 0, None) * 0.25        # drift of 0.25 kg/h per hour after 30 h
gross = np.zeros_like(t)
gross[[60, 61, 250]] = [14.0, 11.0, -16.0]     # spikes
y = x + random + bias + drift + gross
frozen = (t > 38) & (t < 42)
y[frozen] = y[np.argmax(frozen) - 1]          # the transmitter freezes for four hours
# [/snippet:signal]

# %%
# The four panels show the signal as the components are added.

fig, axs = plt.subplots(4, 1, figsize=(6.2, 6.2), sharex=True)
steps = [("random error only", x + random),
         ("+ constant bias", x + random + bias),
         ("+ drift after 30 h", x + random + bias + drift),
         ("+ spikes and a frozen signal (gross errors)", y)]
for ax, (title, sig) in zip(axs, steps):
    ax.plot(t, sig, color=PALETTE["gray"], lw=0.7, label="measured")
    ax.plot(t, x, color=PALETTE["verm"], lw=1.4, label="true value")
    ax.set_title(title, loc="left")
    ax.set_ylabel("kg/h")
    ax.set_ylim(80, 130)
axs[0].legend(ncols=2, loc="upper left")
axs[-1].axvspan(38, 42, color=PALETTE["orange"], alpha=0.15, lw=0)
axs[-1].set_xlabel("time (h)")

# %%
# Gaussian or not?
# ----------------
#
# Reconciliation by weighted least squares is optimal when the random errors are
# Gaussian. Real errors often have heavier tails: a few large deviations are far
# more frequent than the normal distribution allows. The second figure compares
# a normal error with a Student-t error of three degrees of freedom scaled to the
# same standard deviation, and counts the errors beyond three sigma.

# [snippet:tails]
n = 100_000
e_norm = rng.normal(0, 1, n)
nu = 3
e_t = rng.standard_t(nu, n) / np.sqrt(nu / (nu - 2))   # unit variance
print("share beyond 3 sigma: normal %.4f, Student-t(3) %.4f"
      % (np.mean(np.abs(e_norm) > 3), np.mean(np.abs(e_t) > 3)))
# [/snippet:tails]

fig, ax = plt.subplots(figsize=(6.0, 2.6))
bins = np.linspace(-6, 6, 121)
ax.hist(e_norm, bins, density=True, histtype="step", lw=1.5, color=PALETTE["blue"], label="normal")
ax.hist(e_t, bins, density=True, histtype="step", lw=1.5, color=PALETTE["verm"], label="Student-t, 3 d.o.f.")
ax.set_yscale("log")
ax.set_ylim(1e-5, 1)
ax.set_xlabel("error / standard deviation")
ax.set_ylabel("density")
ax.legend()
