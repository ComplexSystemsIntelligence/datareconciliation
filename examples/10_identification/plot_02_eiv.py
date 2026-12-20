"""
Errors in variables: why regression on noisy inputs is biased
=============================================================

The yield of a reactor depends on its temperature, and the slope of this
relation is wanted for optimisation. Fifty steady states were recorded in a
narrow operating window of six kelvins; the temperature is measured by a
thermocouple with a standard deviation of 1.5 K, the yield by the laboratory
with 0.5 percentage points.

Ordinary least squares treats the temperature as exact. Its slope is then
biased towards zero by the factor var(T) / (var(T) + sigma_T^2), here about
0.6: the classical attenuation bias. The errors-in-variables (EIV) estimate
reconciles every sample against the model ``yield = a + b T`` while estimating
``a`` and ``b``, so both measurements are corrected and the slope is unbiased.
The example repeats the experiment 100 times.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import errors_in_variables
from datareconciliation.plotting import PALETTE, use_style

use_style()
rng = np.random.default_rng(5)

# [snippet:eiv]
a_true, b_true = -120.0, 0.5  # yield (%) = a + b * T (K)
sigma = np.array([1.5, 0.5])  # thermocouple (K), laboratory yield (%)


def model(v, theta):
    T, yld = v
    return np.array([yld - theta[0] - theta[1] * T])


ols, eiv = [], []
for rep in range(100):
    T = rng.uniform(397, 403, 50)
    Y = np.column_stack([T, a_true + b_true * T]) + rng.normal(
        0, sigma, (50, 2)
    )
    b_ols, a_ols = np.polyfit(Y[:, 0], Y[:, 1], 1)
    ols.append(b_ols)
    if rep < 20:  # EIV is slower; 20 repetitions suffice for the figure
        eiv.append(
            errors_in_variables(model, Y, sigma, [a_ols, b_ols]).theta[1]
        )
print(
    "true slope %.2f; OLS mean %.3f; EIV mean %.3f"
    % (b_true, np.mean(ols), np.mean(eiv))
)
# [/snippet:eiv]

fig, ax = plt.subplots(figsize=(6.0, 2.6))
bins = np.linspace(0.0, 0.9, 40)
ax.hist(
    ols,
    bins,
    color=PALETTE["gray"],
    alpha=0.7,
    label="ordinary least squares (100 data sets)",
)
ax.hist(
    eiv,
    bins,
    histtype="step",
    lw=1.6,
    color=PALETTE["blue"],
    label="errors in variables (20 data sets)",
)
ax.axvline(
    b_true, color=PALETTE["verm"], ls="--", lw=1.2, label="true slope"
)
ax.set_xlabel("estimated slope (% per K)")
ax.set_ylabel("data sets")
ax.legend(fontsize=7)
