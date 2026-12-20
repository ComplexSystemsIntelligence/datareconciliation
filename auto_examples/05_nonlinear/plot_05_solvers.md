> The bilinear problem of the teaching plant (example 1 of this section) is solved from a poor starting point, the measured values with rough guesses for the unmeasured flows and the extent of reaction, by three methods:

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_05_solvers.html

# Solving nonlinear reconciliation problems

The bilinear problem of the teaching plant (example 1 of this section) is solved from a poor starting point, the measured values with rough guesses for the unmeasured flows and the extent of reaction, by three methods:

- successive linearisation (Knepper and Gorman 1980): linearise the constraints, solve the linear problem in closed form, repeat;

- sequential quadratic programming (SLSQP in SciPy);

- an interior-point/trust-region method (`trust-constr` in SciPy).

All three reach the same solution; they differ in the path. The figure shows the objective and the largest constraint violation after every iteration.

![plot 05 solvers](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_05_solvers_001.png)

```
/opt/hostedtoolcache/Python/3.12.16/x64/lib/python3.12/site-packages/scipy/optimize/_differentiable_functions.py:737: UserWarning: delta_grad == 0.0. Check if the approximated function is linear. If the function is linear better results can be obtained by defining the Hessian as zero instead of using quasi-Newton approximations.
  self.H.update(delta_x, delta_g)
successive linearisation  iterations   5  objective 7.3590  max violation 4.3e-14  xi = 90.744
SQP (SLSQP)               iterations  19  objective 7.3590  max violation 4.8e-13  xi = 90.744
trust-constr              iterations  55  objective 7.3590  max violation 1.4e-14  xi = 90.744

<matplotlib.legend.Legend object at 0x7f93351e5ee0>

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import (
    reconcile_nonlinear,
    successive_linearization,
)
from datareconciliation.benchmarks import [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(21)

net, flows = [teaching_plant](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.benchmarks.teaching_plant.html#datareconciliation.benchmarks.teaching_plant)()
B = net.incidence()

def balances(z):
    F, (w2, w3, w4, w5, xi) = z[:7], z[7:]
    F1, F2, F3, F4, F5, F6, F7 = F
    return [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)(
        [
            B @ F,
            [
                F1 + F6 * w5 - F2 * w2,
                F2 * w2 - F3 * w3 - xi,
                F3 * w3 - F4 * w4 - F5 * w5,
            ],
        ]
    )

z_true = [np.r_](https://numpy.org/doc/stable/reference/generated/numpy.r_.html#numpy.r_)[flows.to_numpy(), 156 / 180, 66.2 / 180, 0.05, 0.70, 89.8]
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [
        1.5,
        2.5,
        2.5,
        1.2,
        [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan),
        1.6,
        [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan),
        0.01,
        0.01,
        0.005,
        0.01,
        [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan),
    ]
)
measured = [np.isfinite](https://numpy.org/doc/stable/reference/generated/numpy.isfinite.html#numpy.isfinite)(sigma)
y = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(
    measured, z_true + rng.normal(0, [np.nan_to_num](https://numpy.org/doc/stable/reference/generated/numpy.nan_to_num.html#numpy.nan_to_num)(sigma)), [np.nan](https://numpy.org/doc/stable/reference/constants.html#numpy.nan)
)
x0 = [np.where](https://numpy.org/doc/stable/reference/generated/numpy.where.html#numpy.where)(measured, y, [0, 0, 0, 0, 50.0, 0, 50.0, 0, 0, 0, 0, 50.0])
runs = {
    "successive linearisation": successive_linearization(
        balances, y, sigma, x0, measured=measured
    ),
    "SQP (SLSQP)": reconcile_nonlinear(
        balances, y, sigma, x0, measured=measured, method="SLSQP"
    ),
    "trust-constr": reconcile_nonlinear(
        balances, y, sigma, x0, measured=measured, method="trust-constr"
    ),
}
for name, r in runs.items():
    print(
        f"{name:25s} iterations {len(r.info['history']):3d}  objective "
        f"{r.info['history'][-1][0]:.4f}"
        f"  max violation {r.info['max_constraint_violation']:.1e}  xi = "
        f"{r.x_hat[-1]:.3f}"
    )
fig, axs = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(6.4, 2.6))
for (name, r), c in zip(
    runs.items(), [[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["green"]]
):
    h = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(r.info["history"])
    axs[0].plot(
        [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(1, len(h) + 1),
        h[:, 0],
        "-o",
        ms=2.5,
        color=c,
        label=name,
    )
    axs[1].semilogy(
        [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(1, len(h) + 1),
        [np.maximum](https://numpy.org/doc/stable/reference/generated/numpy.maximum.html#numpy.maximum)(h[:, 1], 1e-14),
        "-o",
        ms=2.5,
        color=c,
    )
axs[0].set_xlabel("iteration")
axs[0].set_ylabel("objective")
axs[0].set_yscale("log")
axs[1].set_xlabel("iteration")
axs[1].set_ylabel("max |f(x)|")
axs[0].legend(fontsize=7)

```

**Total running time of the script:** (0 minutes 0.242 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
