"""
Thermodynamics as a constraint: a flash drum
============================================

A feed of benzene and toluene (F mol/h, benzene mole fraction z) is partly
vaporised in a flash drum at pressure P and temperature T into a vapour V
(benzene fraction y) and a liquid L (fraction x). Mass balances link the flows
and compositions; vapour--liquid equilibrium links the compositions to the
temperature and the pressure. For an ideal mixture (Raoult's law, Antoine
vapour pressures) the equilibrium is

* y * P = x * Pb(T)                 (benzene)
* (1 - y) * P = (1 - x) * Pt(T)     (toluene)

The drum is fully instrumented: three flow meters, three analysers, a
thermometer and a pressure gauge. The example reconciles one set of measurements
twice, with the mass balances only and with the equilibrium added, and compares
the precision of the results: the thermodynamic model makes the temperature and
the compositions redundant and sharpens them considerably.
"""

# %%
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile_nonlinear
from datareconciliation.plotting import PALETTE, use_style
from datareconciliation.thermo import antoine, bubble_composition

use_style()
rng = np.random.default_rng(8)

# [snippet:truth]
names = ["F", "V", "L", "z", "y", "x", "T", "P"]
P0, T0, z0, F0 = 760.0, 95.0, 0.5, 100.0
x0_, y0_ = bubble_composition(T0, P0)
V0 = F0 * (z0 - x0_) / (y0_ - x0_)
truth = np.array([F0, V0, F0 - V0, z0, y0_, x0_, T0, P0])
print(dict(zip(names, truth.round(4))))
# [/snippet:truth]


# [snippet:model]
def mass(v):
    F, V, L, z, y, x, T, P = v
    return np.array([F - V - L, F * z - V * y - L * x])


def mass_and_vle(v):
    F, V, L, z, y, x, T, P = v
    return np.concatenate(
        [
            mass(v),
            [
                y * P - x * antoine(T, "benzene"),
                (1 - y) * P - (1 - x) * antoine(T, "toluene"),
            ],
        ]
    )


# [/snippet:model]

# [snippet:reconcile]
sigma = np.array([1.0, 1.0, 1.0, 0.01, 0.01, 0.01, 0.5, 2.0])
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
# [/snippet:reconcile]

fig, ax = plt.subplots(figsize=(6.0, 2.7))
pos = np.arange(len(names))
ax.bar(
    pos - 0.25,
    np.ones(len(names)),
    0.25,
    color=PALETTE["gray"],
    label="measured",
)
ax.bar(
    pos,
    r_mass.std_hat / sigma,
    0.25,
    color=PALETTE["sky"],
    label="mass balances",
)
ax.bar(
    pos + 0.25,
    r_vle.std_hat / sigma,
    0.25,
    color=PALETTE["blue"],
    label="+ equilibrium",
)
ax.set_xticks(pos, names)
ax.set_ylabel("σ / σ of measurement")
ax.legend(loc="lower left", ncols=3)
ax.set_ylim(0, 1.15)
