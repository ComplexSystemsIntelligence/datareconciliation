> A feed of benzene and toluene (F mol/h, benzene mole fraction z) is partly vaporised in a flash drum at pressure P and temperature T into a vapour V (benzene fraction y) and a liquid L (fraction x).

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_02_flash.html

# Thermodynamics as a constraint: a flash drum

A feed of benzene and toluene (F mol/h, benzene mole fraction z) is partly vaporised in a flash drum at pressure P and temperature T into a vapour V (benzene fraction y) and a liquid L (fraction x). Mass balances link the flows and compositions; vapour–liquid equilibrium links the compositions to the temperature and the pressure. For an ideal mixture (Raoult’s law, Antoine vapour pressures) the equilibrium is

- y * P = x * Pb(T) (benzene)

- (1 - y) * P = (1 - x) * Pt(T) (toluene)

The drum is fully instrumented: three flow meters, three analysers, a thermometer and a pressure gauge. The example reconciles one set of measurements twice, with the mass balances only and with the equilibrium added, and compares the precision of the results: the thermodynamic model makes the temperature and the compositions redundant and sharpens them considerably.

![plot 02 flash](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_02_flash_001.png)

```
{'F': np.float64(100.0), 'V': np.float64(43.0534), 'L': np.float64(56.9466), 'z': np.float64(0.5), 'y': np.float64(0.6263), 'x': np.float64(0.4045), 'T': np.float64(95.0), 'P': np.float64(760.0)}
F: true  100.000 meas   98.262 | mass   97.947 (0.816) | +VLE   97.945 (0.816)
V: true   43.053 meas   41.717 | mass   42.091 (0.812) | +VLE   42.073 (0.811)
L: true   56.947 meas   55.585 | mass   55.856 (0.813) | +VLE   55.872 (0.812)
z: true    0.500 meas    0.496 | mass    0.491 (0.006) | +VLE    0.493 (0.006)
y: true    0.626 meas    0.603 | mass    0.605 (0.009) | +VLE    0.620 (0.005)
x: true    0.404 meas    0.403 | mass    0.405 (0.009) | +VLE    0.398 (0.005)
T: true   95.000 meas   94.521 | mass   94.521 (0.500) | +VLE   95.258 (0.189)
P: true  760.000 meas  761.787 | mass  761.787 (2.000) | +VLE  761.279 (1.973)

(0.0, 1.15)

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile_nonlinear
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.thermo import [antoine](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.antoine.html#datareconciliation.thermo.antoine), [bubble_composition](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.bubble_composition.html#datareconciliation.thermo.bubble_composition)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(8)
names = ["F", "V", "L", "z", "y", "x", "T", "P"]
P0, T0, z0, F0 = 760.0, 95.0, 0.5, 100.0
x0_, y0_ = [bubble_composition](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.bubble_composition.html#datareconciliation.thermo.bubble_composition)(T0, P0)
V0 = F0 * (z0 - x0_) / (y0_ - x0_)
truth = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([F0, V0, F0 - V0, z0, y0_, x0_, T0, P0])
print(dict(zip(names, truth.round(4))))
def mass(v):
    F, V, L, z, y, x, T, P = v
    return [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([F - V - L, F * z - V * y - L * x])

def mass_and_vle(v):
    F, V, L, z, y, x, T, P = v
    return [np.concatenate](https://numpy.org/doc/stable/reference/generated/numpy.concatenate.html#numpy.concatenate)(
        [
            mass(v),
            [
                y * P - x * [antoine](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.antoine.html#datareconciliation.thermo.antoine)(T, "benzene"),
                (1 - y) * P - (1 - x) * [antoine](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.antoine.html#datareconciliation.thermo.antoine)(T, "toluene"),
            ],
        ]
    )
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([1.0, 1.0, 1.0, 0.01, 0.01, 0.01, 0.5, 2.0])
y_meas = truth + rng.normal(0, sigma)
bnds = [(0, None)] * 3 + [(0, 1)] * 3 + [(None, None)] * 2
r_mass = reconcile_nonlinear(
    mass, y_meas, sigma, y_meas, bounds=bnds, names=names
)
r_vle = reconcile_nonlinear(
    mass_and_vle, y_meas, sigma, y_meas, bounds=bnds, names=names
)
for nm, t, m, a, sa, b, sb in zip(
    names,
    truth,
    y_meas,
    r_mass.x_hat,
    r_mass.std_hat,
    r_vle.x_hat,
    r_vle.std_hat,
):
    print(
        f"{nm}: true {t:8.3f} meas {m:8.3f} | mass {a:8.3f} ({sa:.3f}) | "
        f"+VLE {b:8.3f} ({sb:.3f})"
    )
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.7))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(len(names))
ax.bar(
    pos - 0.25,
    [np.ones](https://numpy.org/doc/stable/reference/generated/numpy.ones.html#numpy.ones)(len(names)),
    0.25,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"],
    label="measured",
)
ax.bar(
    pos,
    r_mass.std_hat / sigma,
    0.25,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["sky"],
    label="mass balances",
)
ax.bar(
    pos + 0.25,
    r_vle.std_hat / sigma,
    0.25,
    color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["blue"],
    label="+ equilibrium",
)
ax.set_xticks(pos, names)
ax.set_ylabel("σ / σ of measurement")
ax.legend(loc="lower left", ncols=3)
ax.set_ylim(0, 1.15)

```

**Total running time of the script:** (0 minutes 0.101 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
