> A thermal oil is cooled by water in a heat exchanger. Both flows and all four temperatures are measured, and the energy balance links them: m_h (h_oil(Th_in) - h_oil(Th_out)) = m_c c_w (Tc_out - Tc_in)

Source: https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_03_heat_exchanger.html

# Energy balances: a heat exchanger with temperature-dependent heat capacity

A thermal oil is cooled by water in a heat exchanger. Both flows and all four temperatures are measured, and the energy balance links them:

`m_h(h_oil(Th_in)-h_oil(Th_out))=m_cc_w(Tc_out-Tc_in)`

The enthalpy of the oil comes from a heat capacity that grows with temperature, `cp=1.80+0.0036T` kJ/(kg K) (an illustrative correlation of a mineral heat-transfer oil), so the balance is nonlinear in the temperatures and bilinear in flows and temperatures. One energy balance in six measured variables gives one degree of redundancy.

The example reconciles 300 samples twice: with the correct enthalpy and with a constant heat capacity taken at 25 degrees C, a common shortcut. The wrong thermodynamic model is a model error: reconciliation blames it on the meters, and the adjustments of the oil temperatures become systematic.

![plot 03 heat exchanger](https://complexsystemsintelligence.github.io/datareconciliation/_images/sphx_glr_plot_03_heat_exchanger_001.png)

```
duty 267.8 kW, cold outlet 52.04 degC
mean adjustment / sigma, correct cp(T):  [ 0.03  0.01 -0.01 -0.03  0.02 -0.02]
mean adjustment / sigma, constant cp:    [-2.13 -0.91  0.91  2.34 -1.85  1.85]

<matplotlib.legend.Legend object at 0x7f931cfef1d0>

```

```Python
import matplotlib.pyplot as plt
import numpy as np

from datareconciliation import reconcile_nonlinear
from datareconciliation.plotting import [PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE), [use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)
from datareconciliation.thermo import [enthalpy_poly](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.enthalpy_poly.html#datareconciliation.thermo.enthalpy_poly)

[use_style](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.use_style.html#datareconciliation.plotting.use_style)()
rng = [np.random.default_rng](https://numpy.org/doc/stable/reference/random/generator.html#numpy.random.default_rng)(4)
names = ["m_h", "Th_in", "Th_out", "m_c", "Tc_in", "Tc_out"]
CW = 4.18

def h_oil(T):
    return [enthalpy_poly](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.thermo.enthalpy_poly.html#datareconciliation.thermo.enthalpy_poly)(T, 1.80, 0.0036)

def energy(v, h=h_oil):
    mh, thi, tho, mc, tci, tco = v
    return [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([mh * (h(thi) - h(tho)) - mc * CW * (tco - tci)])

def energy_constant_cp(v):
    return energy(v, h=lambda T: (1.80 + 0.0036 * 25.0) * T)

Q = 2.0 * (h_oil(150.0) - h_oil(90.0))  # kW
truth = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([2.0, 150.0, 90.0, 2.0, 20.0, 20.0 + Q / (2.0 * CW)])
print("duty %.1f kW, cold outlet %.2f degC" % (Q, truth[-1]))
sigma = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)([0.04, 0.5, 0.5, 0.04, 0.5, 0.5])
Y = truth + rng.normal(0, sigma, (300, 6))
adj_ok = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [
        (y - reconcile_nonlinear(energy, y, sigma, y).x_hat) / sigma
        for y in Y
    ]
)
adj_bad = [np.array](https://numpy.org/doc/stable/reference/generated/numpy.array.html#numpy.array)(
    [
        (y - reconcile_nonlinear(energy_constant_cp, y, sigma, y).x_hat)
        / sigma
        for y in Y
    ]
)
print("mean adjustment / sigma, correct cp(T): ", adj_ok.mean(0).round(2))
print("mean adjustment / sigma, constant cp:   ", adj_bad.mean(0).round(2))
fig, ax = [plt.subplots](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.subplots.html#matplotlib.pyplot.subplots)(figsize=(6.0, 2.7))
pos = [np.arange](https://numpy.org/doc/stable/reference/generated/numpy.arange.html#numpy.arange)(6)
ax.boxplot(
    [adj_ok[:, j] for j in range(6)],
    positions=pos - 0.18,
    widths=0.3,
    showfliers=False,
    patch_artist=True,
    boxprops=dict(facecolor=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["sky"], lw=0.8),
    medianprops=dict(color="k"),
)
ax.boxplot(
    [adj_bad[:, j] for j in range(6)],
    positions=pos + 0.18,
    widths=0.3,
    showfliers=False,
    patch_artist=True,
    boxprops=dict(facecolor=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"], lw=0.8),
    medianprops=dict(color="k"),
)
ax.axhline(0, color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["gray"], lw=0.8)
ax.set_xticks(pos, names)
ax.set_ylabel("adjustment / σ")
ax.plot(, , "s", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["sky"], label="correct cp(T)")
ax.plot(, , "s", color=[PALETTE](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.plotting.PALETTE.html#datareconciliation.plotting.PALETTE)["orange"], label="constant cp at 25 °C")
ax.legend(loc="lower left")

```

**Total running time of the script:** (0 minutes 3.217 seconds)

[Gallery generated by Sphinx-Gallery](https://sphinx-gallery.github.io)
