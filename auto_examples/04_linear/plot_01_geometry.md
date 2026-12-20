> Two meters measure the same flow, so the true values satisfy x1 - x2 = 0: they lie on a line. A measurement pair (y1, y2) is almost never on that line.

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/04_linear/plot_01_geometry.html

# The geometry of reconciliation

Two meters measure the same flow, so the true values satisfy `x1-x2=0`: they lie on a line. A measurement pair `(y1,y2)` is almost never on that line. Reconciliation moves it to the line along the shortest path, where distance is measured in units of the measurement uncertainty: the reconciled point is where the smallest uncertainty ellipse around the measurement touches the line. With equal uncertainties the path is perpendicular to the line; with unequal ones the imprecise meter moves more.

The second figure shows the statistical meaning: two hundred measurement pairs scatter in an ellipse around the true point; after reconciliation they all lie on the line, spread much less along it than either meter alone.

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile_linear
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [plot_ellipse](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_ellipse.html#datareconciliation.plotting.plot_ellipse), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
A = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([[1.0, -1.0]])  # x1 - x2 = 0
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.0, 2.0])  # meter 2 is half as precise
y = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([101.5, 97.0])
res = reconcile_linear(A, y, sigma, names=["x1", "x2"])
print(res.x_hat.round(2), res.std_hat.round(2))

```

```
[100.6 100.6] [0.89 0.89]

```

The reconciled value is 100.6 for both meters: the precise meter moved by 0.9, the imprecise one by 3.6, four times as much, because its variance is four times as large.

```Python
fig, axs = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(1, 2, figsize=(6.4, 3.1))
for ax, s, title in [
    (axs[0], [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.5, 1.5]), "equal uncertainties"),
    (axs[1], sigma, "σ2 = 2 σ1"),
]:
    r = reconcile_linear(A, y, s)
    t = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(93, 106, 2)
    ax.plot(t, t, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["ink"], lw=1.4, label="model: x1 = x2")
    d = [np.sqrt](https://numpy.org/doc/stable/reference/generated/numpy.sqrt.html#numpy.sqrt)(r.objective)
    [plot_ellipse](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.plot_ellipse.html#datareconciliation.plotting.plot_ellipse)(
        ax, y, [np.diag](https://numpy.org/doc/stable/reference/generated/numpy.diag.html#numpy.diag)(s**2), k=d, fill=False, ec=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["green"], lw=1.2
    )
    ax.plot(*y, "o", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], label="measured")
    ax.plot(*r.x_hat, "s", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], label="reconciled")
    ax.annotate(
        "",
        xy=r.x_hat,
        xytext=y,
        arrowprops=dict(arrowstyle="->", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], lw=1),
    )
    ax.set_xlim(93, 106)
    ax.set_ylim(93, 106)
    ax.set_aspect("equal")
    ax.set_xlabel("x1 (kg/h)")
    ax.set_title(title, loc="left")
axs[0].set_ylabel("x2 (kg/h)")
axs[0].legend(loc="upper left", fontsize=7)

```

![equal uncertainties, σ2 = 2 σ1](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_geometry_001.png)

```
<matplotlib.legend.Legend object at 0x7f9335041700>

```

## Many measurements

```Python
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(2)
Y = 100 + rng.normal(0, sigma, (200, 2))
X = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([reconcile_linear(A, yy, sigma).x_hat for yy in Y])
print(
    "std of meter 1, meter 2, reconciled:",
    Y.std(0).round(2),
    X[:, 0].std().round(2),
)
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(3.4, 3.2))
for yy, xx in zip(Y[:60], X[:60]):
    ax.plot([yy[0], xx[0]], [yy[1], xx[1]], color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["sky"], lw=0.5)
ax.plot(
    Y[:, 0], Y[:, 1], ".", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["verm"], ms=3, label="measured"
)
ax.plot(
    X[:, 0], X[:, 1], ".", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"], ms=3, label="reconciled"
)
t = [np.linspace](https://numpy.org/doc/stable/reference/generated/numpy.linspace.html#numpy.linspace)(92, 108, 2)
ax.plot(t, t, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["ink"], lw=1)
ax.set_aspect("equal")
ax.set_xlim(95, 105)
ax.set_ylim(93, 107)
ax.set_xlabel("x1 (kg/h)")
ax.set_ylabel("x2 (kg/h)")
ax.legend(loc="upper left", fontsize=7)

```

![plot 01 geometry](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_01_geometry_002.png)

```
std of meter 1, meter 2, reconciled: [0.98 2.06] 0.91

<matplotlib.legend.Legend object at 0x7f930fde2300>

```

**Total running time of the script:** (0 minutes 0.239 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
