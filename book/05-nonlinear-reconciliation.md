# 5 Nonlinear reconciliation

> Total mass balances are linear, but almost everything else a model says is not: component flows are products of flows and compositions, enthalpy flows are products of flows and functions of temperature, phase equilibria are…

Source: https://complexsystemsintelligence.github.io/datareconciliation/book/05-nonlinear-reconciliation.html

## Chapter 5
Nonlinear reconciliation

Total mass balances are linear, but almost everything else a model says is not: component flows are products of flows and compositions, enthalpy flows are products of flows and functions of temperature, phase equilibria are exponential in temperature, and the geometry of a positioning system is a set of distances. This chapter shows where the nonlinearity comes from, starting with the bilinear balances that dominate process plants, adds thermodynamic and geometric constraints, and then explains how such problems are solved and how much the statistics of the linear case still mean.

| Question | Howaremeasurementsreconciledwhenthemodelisnonlinear? |
|---|---|
| Given | MeasurementsywithcovarianceΣ;nonlinearconstraintsf(x,u)=0;bounds |
| Assumptions | Asinchapter[4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004);theconstraintsaresmooth,andastartingpointnearthesolutionisavailable |
| Result | Reconciledvalues,estimatesofunmeasuredvariablesandparameters,linearisedcovariances |
| Inthepackage | reconcile_nonlinear,successive_linearization,thermo |
|  |

### 5.1 Where nonlinearity comes from

The problem keeps the form of chapter [2](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-130002),

| min⁡x,u(y−x)TΣ−1(y−x)subject tof(x,u)=0,xmin≤x≤xmax, | (5.1) |
|---|---|

but the constraints are now nonlinear functions. Four sources cover most applications.

- Component balances. The flow of component k in stream j is Fjwjk. When both the flow and the composition are measured, every term of the balance is a product of two variables: the constraint is bilinear [[32](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@crowe1986), [33](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@meyer1993)].

- Energy balances. The enthalpy flow is Fjh(Tj), a flow times a function of temperature (and of composition and pressure in general). With a constant heat capacity the balance is bilinear in flows and temperatures; with a temperature-dependent one it is nonlinear in the temperatures as well [[34](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@stanley1977)].

- Thermodynamic and kinetic relations. Phase equilibria, reaction equilibria and rate laws link compositions to temperature and pressure through exponential functions. They are not balances, but they are laws the true values obey, and they carry information.

- Geometry. Distances, angles and positions of a positioning or surveying system, and the kinematics of moving objects.

The rest of this chapter takes one example of each kind.

### 5.2 Bilinear component balances

The teaching plant converts a reactant A into a product B; the reaction is an isomerisation, so the total mass balances of chapter [3](https://complexsystemsintelligence.github.io/datareconciliation/book/03-from-flowsheet-to-equations-process.html#x7-230003) are unchanged. Composition analysers measure the mass fraction of A in the reactor feed (w2), the reactor effluent (w3), the product (w4) and the bottoms (w5). The fresh feed is pure A, and the splitter does not change the composition, so the recycle and the purge have the composition of the bottoms. The balances of A are

M1:F1⋅1+F6w5−F2w2=0,R1:F2w2−F3w3−ξ=0,(5.2)S1:F3w3−F4w4−F5w5=0,

where ξ is the amount of A converted per hour, the extent of the reaction, which no instrument measures. With the four total mass balances this gives seven equations in twelve variables: seven flows, four mass fractions and ξ. Nine are measured (five flows, four fractions), three are not (F5, F7, ξ). In the true state of the example, 89.8kg∕h of A react, the reactor feed contains 86.7 percent A and the effluent 36.8 percent.



Example 5.1 Component balances of the teaching plant

Task. Reconcile one simulated set of measurements of the teaching plant — five flows and four analysers — with the total and the component balances ([5.2]), estimate the unmeasured F5, F7 and ξ, and compare the precision of the flows with the flow-only reconciliation of chapter [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004).

Computation.

```
names = [
    "F1",
    "F2",
    "F3",
    "F4",
    "F5",
    "F6",
    "F7",
    "w2",
    "w3",
    "w4",
    "w5",
    "xi",
]
net, flows = teaching_plant()
B = net.incidence()


def balances(z):
    F, (w2, w3, w4, w5, xi) = z[:7], z[7:]
    F1, F2, F3, F4, F5, F6, F7 = F
    return np.concatenate(
        [
            B @ F,  # total mass, 4 equations
            [
                F1 * 1.0 + F6 * w5 - F2 * w2,  # A in the mixer
                F2 * w2 - F3 * w3 - xi,  # A in the reactor
                F3 * w3 - F4 * w4 - F5 * w5,
            ],
        ]
    )  # A in the separator


z_true = np.r_[flows.to_numpy(), 156 / 180, 66.2 / 180, 0.05, 0.70, 89.8]
assert np.allclose(balances(z_true), 0)

```

Example05_nonlinear/plot_01_bilinear:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_01_bilinear.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_01_bilinear.ipynb)

Computation.

```
sigma = np.array(
    [
        1.5,
        2.5,
        2.5,
        1.2,
        np.nan,
        1.6,
        np.nan,
        0.01,
        0.01,
        0.005,
        0.01,
        np.nan,
    ]
)
measured = np.isfinite(sigma)
y = np.where(
    measured, z_true + rng.normal(0, np.nan_to_num(sigma)), np.nan
)
x0 = np.where(measured, y, [0, 0, 0, 0, 85.0, 0, 10.0, 0, 0, 0, 0, 80.0])
res = reconcile_nonlinear(
    balances,
    y,
    sigma,
    x0,
    measured=measured,
    names=names,
    bounds=[(0, None)] * 7 + [(0, 1)] * 4 + [(0, None)],
)
table = res.to_frame()[
    ["measured", "sigma", "reconciled", "sigma_hat", "status"]
]
table.insert(0, "true", z_true)
print(table.round(3))
print(
    "largest constraint violation:", res.info["max_constraint_violation"]
)

```

Example05_nonlinear/plot_01_bilinear:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_01_bilinear.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_01_bilinear.ipynb)

What we see. Reconciling one set of measurements with the SQP solver of SciPy gives table [5.1]. Two effects of the component balances stand out. First, the product meter F4, nonredundant in the flow-only problem of chapter [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004), is now redundant: the separator balance of A links it to F3, F5 and the compositions, so it is checked and corrected. Second, the analysers gain a lot: the standard deviation of the reactor-feed analyser drops from 0.010 to 0.004, because the mixer balance determines w2 from the fresh feed, the recycle and its composition. The extent of reaction, which no instrument measures, is estimated at 90.7kg∕h with a standard deviation of 0.9, about one percent, from the difference between the A entering and leaving the reactor. 

Table 5.1. Bilinear reconciliationof the teaching plant: flows (kg/h), mass fractions of A and the extent of reactionξ(kg/h). The standard deviations of the estimates are those of the problem linearisedat the solution.

| Variable | True | Measured | σ | Reconciled | σ^ | Class |
|---|---|---|---|---|---|---|
| F1 | 100.00 | 100.54 | 1.5 | 100.46 | 1.25 | redundant |
| F2 | 180.00 | 183.78 | 2.5 | 179.62 | 1.34 | redundant |
| F3 | 180.00 | 175.53 | 2.5 | 179.62 | 1.34 | redundant |
| F4 | 92.00 | 94.02 | 1.2 | 93.90 | 1.12 | redundant |
| F5 | 88.00 | — | — | 85.72 | 1.68 | observable |
| F6 | 80.00 | 78.72 | 1.6 | 79.16 | 1.29 | redundant |
| F7 | 8.00 | — | — | 6.55 | 1.66 | observable |
| w2 | 0.867 | 0.856 | 0.010 | 0.868 | 0.004 | redundant |
| w3 | 0.368 | 0.366 | 0.010 | 0.363 | 0.006 | redundant |
| w4 | 0.050 | 0.054 | 0.005 | 0.054 | 0.005 | redundant |
| w5 | 0.700 | 0.706 | 0.010 | 0.701 | 0.009 | redundant |
| ξ | 89.80 | — | — | 90.74 | 0.92 | observable |
|  |

Computation. The comparison with the flow-only problem:

```
flow_only = reconcile(
    net,
    {s: y[i] for i, s in enumerate(names[:7]) if measured[i]},
    {s: sigma[i] for i, s in enumerate(names[:7]) if measured[i]},
)
cmp_ = pd.DataFrame(
    {
        "flows only": flow_only.std_hat,
        "flows + compositions": res.std_hat[:7],
    },
    index=names[:7],
)
print(cmp_.round(2))

```

Example05_nonlinear/plot_01_bilinear:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_01_bilinear.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_01_bilinear.ipynb)

What we see. Figure [5.1] compares the precision of the flows with the flow-only reconciliation. The component balances improve every flow a little, the purge and the bottoms most (from 1.75 to 1.66 and from 1.83 to 1.68kg∕h). The improvement is modest because the analysers are not very precise relative to the composition differences; a more precise analyser on the bottoms would sharpen the purge most, a hint for the sensor placement of chapter [9](https://complexsystemsintelligence.github.io/datareconciliation/book/09-designing-measurement-networks.html#x13-850009).

![Figure5.1](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/05_nonlinear/plot_01_bilinear_1.png)

Figure 5.1. Standard deviations of the flows of the teaching plant reconciled withthe total mass balances only (grey) and with the component balances of A added(blue).

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_01_bilinear.ipynb)[Example `plot_01_bilinear.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_01_bilinear.html)

Lesson. Component balances make more measurements redundant, and they estimate quantities no instrument measures, such as the extent of reaction; how much they sharpen the flows depends on how precise the analysers are relative to the composition differences.

Two strategies for bilinear problems. Bilinear problems can be solved as general nonlinear programs, as here, or by exploiting their structure. Crowe’s method reconciles the flows first, then the component flows with the flows fixed, and iterates [[32](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@crowe1986)]; Sánchez and Romagnoli used orthogonal transformations to classify and reconcile in stages [[25](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@sanchez1996)]. Staged methods are fast and need no general solver, but they do not give the joint maximum-likelihood estimate, because the composition measurements also carry information about the flows. With modern solvers the simultaneous solution of ([5.1]) is the default, and the staged methods remain useful for classification and as starting points.

### 5.3 Energy balances and the thermodynamic model

A thermal oil is cooled by water in a heat exchanger; both flows and all four terminal temperatures are measured. The energy balance

| mh[h(Th,in)−h(Th,out)]=mccw(Tc,out−Tc,in) | (5.3) |
|---|---|

is one equation in six measured variables, one degree of redundancy. The enthalpy of the oil follows from a heat capacity that grows with temperature, cp=1.80+0.0036TkJ∕(kgK), an illustrative correlation for a mineral heat-transfer oil, so h(T)=1.80T+0.0018T2 and the balance is nonlinear in the oil temperatures.



Example 5.2 A heat exchanger with a wrong heat capacity

Task. Simulate 300 samples of the heat exchanger and reconcile them twice: with the correct enthalpy of the oil, and with the shortcut of a constant heat capacity taken at 25∘C.

Computation.

```
names = ["m_h", "Th_in", "Th_out", "m_c", "Tc_in", "Tc_out"]
CW = 4.18


def h_oil(T):
    return enthalpy_poly(T, 1.80, 0.0036)


def energy(v, h=h_oil):
    mh, thi, tho, mc, tci, tco = v
    return np.array([mh * (h(thi) - h(tho)) - mc * CW * (tco - tci)])


def energy_constant_cp(v):
    return energy(v, h=lambda T: (1.80 + 0.0036 * 25.0) * T)


Q = 2.0 * (h_oil(150.0) - h_oil(90.0))  # kW
truth = np.array([2.0, 150.0, 90.0, 2.0, 20.0, 20.0 + Q / (2.0 * CW)])
print("duty %.1f kW, cold outlet %.2f degC" % (Q, truth[-1]))

```

Example05_nonlinear/plot_03_heat_exchanger:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_03_heat_exchanger.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_03_heat_exchanger.ipynb)

Computation.

```
sigma = np.array([0.04, 0.5, 0.5, 0.04, 0.5, 0.5])
Y = truth + rng.normal(0, sigma, (300, 6))
adj_ok = np.array(
    [
        (y - reconcile_nonlinear(energy, y, sigma, y).x_hat) / sigma
        for y in Y
    ]
)
adj_bad = np.array(
    [
        (y - reconcile_nonlinear(energy_constant_cp, y, sigma, y).x_hat)
        / sigma
        for y in Y
    ]
)
print("mean adjustment / sigma, correct cp(T): ", adj_ok.mean(0).round(2))
print("mean adjustment / sigma, constant cp:   ", adj_bad.mean(0).round(2))

```

Example05_nonlinear/plot_03_heat_exchanger:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_03_heat_exchanger.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_03_heat_exchanger.ipynb)

What we see. With the correct model the adjustments scatter around zero (fig. [5.2]). With the constant heat capacity the duty computed from the oil side is 15 percent too small at these temperatures, and reconciliation, which trusts the model, makes up the difference by moving the meters: on average it raises the oil flow by 2.1 standard deviations, lowers the water flow by 2.3, and shifts all four temperatures by 0.9 to 1.9 standard deviations. Every individual adjustment looks plausible; only their systematic pattern reveals that the model, not the meters, is at fault. This is assumption A5 of table [2.1](https://complexsystemsintelligence.github.io/datareconciliation/book/02-measurements-errors-and-the-assumptions.html#x6-17001r1) at work, and section [6.5](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-700006.5) returns to it.

![Figure5.2](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/05_nonlinear/plot_03_heat_exchanger_1.png)

Figure 5.2. Adjustments (in units of the measurement standard deviation) ofthe six heat-exchanger measurements over 300 samples, reconciled with the correcttemperature-dependent heat capacity (blue) and with a constant heat capacity at25∘C(orange). The wrong model produces systematic adjustments of every meter.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_03_heat_exchanger.ipynb)[Example `plot_03_heat_exchanger.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_03_heat_exchanger.html)

Lesson. The thermodynamic model is part of the constraint, and a wrong model is paid for by the meters. Systematic adjustments, the same in sign sample after sample, point at the model.

### 5.4 Phase equilibrium as a constraint

The thermodynamic relations of a plant are constraints in their own right. A flash drum separates a feed of benzene and toluene (F, benzene mole fraction z) at temperature T and pressure P into a vapour (V, fraction y) and a liquid (L, fraction x). The mass balances

| F−V−L=0,Fz−Vy−Lx=0 | (5.4) |
|---|---|

leave the temperature and the pressure free. Vapour–liquid equilibrium links them to the compositions; for an ideal mixture Raoult’s law with Antoine vapour pressures gives, for benzene and for toluene,

| yP−xPBsat(T)=0,(1−y)P−(1−x)PTsat(T)=0,log⁡10Psat=A−BC+T. | (5.5) |
|---|---|

At 95∘C and 760mmHg an equimolar feed splits into 43mol∕h of vapour with 62.6 percent benzene and 57mol∕h of liquid with 40.4 percent benzene.



Example 5.3 Phase equilibrium makes a thermometer redundant

Task. The drum carries three flow meters, three analysers, a thermometer and a pressure gauge. Reconcile simulated measurements with the mass balances only and with the equilibrium ([5.5]) added, and compare the precision of all eight variables.

Computation.

```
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

```

Example05_nonlinear/plot_02_flash:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_02_flash.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_02_flash.ipynb)

Computation.

```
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

```

Example05_nonlinear/plot_02_flash:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_02_flash.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_02_flash.ipynb)

What we see. Figure [5.3] compares the precision after reconciling with the mass balances only and with the equilibrium added. The mass balances improve the flows and the compositions somewhat and leave the temperature and the pressure untouched: they do not appear in the balances, so their measurements are nonredundant. The equilibrium changes this. The temperature becomes redundant and its standard deviation drops from 0.5 to 0.19K; the vapour and liquid compositions drop from 0.010 to 0.005. In this sample the thermometer read 94.5∘C; reconciled with the equilibrium it becomes 95.3∘C, closer to the truth. The thermodynamic model turns three analysers and a thermometer into a mutually checking set. The price is the same as for the heat capacity above: Raoult’s law is exact only for ideal mixtures, and for a strongly non-ideal mixture an activity-coefficient model is needed, or the equilibrium must be given an uncertainty of its own.

![Figure5.3](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/05_nonlinear/plot_02_flash_1.png)

Figure 5.3. Standard deviations of the reconciled flash-drum variables relativeto the measurements: mass balances only (light blue) and mass balanceswith vapour–liquid equilibrium (blue). The equilibrium makes the temperatureredundant and halves the uncertainty of the compositions.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_02_flash.ipynb)[Example `plot_02_flash.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_02_flash.html)

Lesson. Every law the true values obey is a constraint, thermodynamic relations included. The equilibrium turns three analysers and a thermometer into a mutually checking set — but only as far as the equilibrium model is right.

### 5.5 Geometry: reconciling a positioning system

The same mathematics applies far from chemical plants. An ultra-wideband (UWB) positioning system in a warehouse measures the distances di between a tag on a forklift and four anchors ai in the corners of a 20m× 10m hall. The position p of the tag is not measured; it is linked to the distances by

| di−‖p−ai‖=0,i=1,…,4, | (5.6) |
|---|---|

four constraints in four measured and two unmeasured variables, two degrees of redundancy. Reconciling the distances and estimating p is the classical nonlinear least-squares trilateration. The layout of the warehouse adds knowledge: the forklift drives along an aisle at y=4m, one more constraint. Rácz-Szabó, Ruppert and Abonyi used constraints of this kind, derived from the layout and the motion of the vehicles, to improve the position data of a real warehouse [[11](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@racz2024)].



Example 5.4 Reconciling a positioning system

Task. Track a forklift driving along the aisle with ranges to the four anchors that have errors of 0.3m (simulated), and estimate its positions from the ranges alone and with the aisle constraint.

Computation.

```
anchors = np.array([[0.0, 0.0], [20.0, 0.0], [20.0, 10.0], [0.0, 10.0]])
path = np.column_stack(
    [np.linspace(2, 18, 60), np.full(60, 4.0)]
)  # true positions on the aisle
D = np.linalg.norm(
    path[:, None, :] - anchors[None], axis=2
)  # true distances
sigma_d = 0.30  # m
Dm = D + rng.normal(0, sigma_d, D.shape)


def ranges(v):  # v = (d1, d2, d3, d4, px, py)
    return v[:4] - np.linalg.norm(v[4:] - anchors, axis=1)


def ranges_and_aisle(v):
    return np.r_[ranges(v), v[5] - 4.0]

```

Example05_nonlinear/plot_04_positioning:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_04_positioning.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_04_positioning.ipynb)

Computation.

```
sig = np.r_[np.full(4, sigma_d), np.nan, np.nan]
est = {"ranges": , "ranges + aisle": }
for d in Dm:
    y = np.r_[d, np.nan, np.nan]
    x0 = np.r_[d, 10.0, 5.0]
    est["ranges"].append(reconcile_nonlinear(ranges, y, sig, x0).x_hat[4:])
    est["ranges + aisle"].append(
        reconcile_nonlinear(ranges_and_aisle, y, sig, x0).x_hat[4:]
    )
for k, v in est.items():
    err = np.linalg.norm(np.array(v) - path, axis=1)
    print(f"{k:15s}: RMS position error {np.sqrt(np.mean(err**2)):.3f} m")

```

Example05_nonlinear/plot_04_positioning:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_04_positioning.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_04_positioning.ipynb)

What we see. With range errors of 0.3m, the positions estimated from the ranges alone have a root-mean-square error of 0.34m; adding the aisle constraint halves it to 0.16m (fig. [5.4]). The constraint removes the error across the aisle completely and leaves only the error along it. The example is a small instance of what the power-systems community calls state estimation [[9](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@schweppe1970), [10](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@abur2004)] and the navigation community map matching: a model and redundant measurements, reconciled.

![Figure5.4](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/05_nonlinear/plot_04_positioning_1.png)

Figure 5.4. Positions of a forklift on an aisle estimated from the ranges to fouranchors (light blue) and with the aisle constraint added (blue). The constraintremoves the error across the aisle.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_04_positioning.ipynb)[Example `plot_04_positioning.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_04_positioning.html)

Lesson. The mathematics of reconciliation does not care whether the constraint is a mass balance or the layout of a warehouse; any reliable knowledge about the true values can be used to correct the measurements.

### 5.6 Solving nonlinear reconciliation problems

Problem ([5.1]) has a convex quadratic objective and nonconvex constraints. Three families of methods solve it.

Successive linearisation. Linearise the constraints at the current estimate z(k)=(x(k),u(k)),

| f(z(k))+J(k)(z−z(k))=0,J(k)=∂f∂z\|z(k), | (5.7) |
|---|---|

solve the linear reconciliation problem of chapter [4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-360004) in closed form, and repeat [[35](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@knepper1980)]. Each iteration is cheap and the projection of section [4.3](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-400004.3) handles the unmeasured variables. The method converges fast when the constraints are mildly nonlinear and the start is good; it has no safeguard against divergence and cannot handle bounds.

Sequential quadratic programming (SQP). SQP also solves a quadratic subproblem with linearised constraints in every iteration, but it adds a line search on a merit function and handles bounds and inequalities. It is the workhorse for problems of moderate size; SciPy’s SLSQP is an implementation [[28](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@virtanen2020)].

Interior-point methods. Interior-point methods replace the bounds by a barrier term and follow a path of solutions to the solution of the original problem. With exact first and second derivatives and sparse linear algebra they solve problems with hundreds of thousands of variables, which is why IPOPT [[29](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@wachter2006)] is the standard solver for plant-wide and dynamic reconciliation, accessible from Python through Pyomo [[30](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@hart2011)] and CasADi [[31](https://complexsystemsintelligence.github.io/datareconciliation/book/main_webli4.html#cite.0@andersson2019)]. SciPy’s trust-constr is a smaller relative of the same ideas.



Example 5.5 Three solvers on the bilinear problem

Task. Solve the bilinear problem of example [5.1] from a poor starting point with successive linearisation, SLSQP and the interior-point method trust-constr, and record the objective and the largest constraint violation after every iteration.

Computation.

```
x0 = np.where(measured, y, [0, 0, 0, 0, 50.0, 0, 50.0, 0, 0, 0, 0, 50.0])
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
        f"{name:25s} iterations {len(r.info[’history’]):3d}  objective "
        f"{r.info[’history’][-1][0]:.4f}"
        f"  max violation {r.info[’max_constraint_violation’]:.1e}  xi = "
        f"{r.x_hat[-1]:.3f}"
    )

```

Example05_nonlinear/plot_05_solvers:[gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_05_solvers.html)⋅[Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_05_solvers.ipynb)

What we see. All three reach the same solution, with the same objective value 7.359 and the same extent of reaction 90.744kg∕h. Successive linearisation needs five iterations, because the problem is only mildly nonlinear and every iteration solves the linearised problem exactly; SLSQP and trust-constr need 40 and 51 iterations, with a cheaper step each. (fig. [5.5]).

![Figure5.5](https://complexsystemsintelligence.github.io/datareconciliation/book/figures/05_nonlinear/plot_05_solvers_1.png)

Figure 5.5. Objective (left) and largest constraint violation (right) after everyiteration of three solvers on the bilinear problem of the teaching plant. All reachthe same solution.

[Open in Colab](https://colab.research.google.com/github/ComplexSystemsIntelligence/datareconciliation/blob/gh-pages/notebooks/auto_examples/05_nonlinear/plot_05_solvers.ipynb)[Example `plot_05_solvers.py` in the gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/05_nonlinear/plot_05_solvers.html)

Lesson. For small problems the choice of the solver hardly matters; for large ones derivatives and sparsity decide, and an algebraic modelling layer that provides exact derivatives pays for itself.

Statistics of the nonlinear estimate. The covariance of a nonlinear estimate has no closed form. The standard approximation, used in the tables of this chapter, linearises the constraints at the solution and applies ([4.4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-38003r4)) to the linearised problem. It is accurate when the constraints are nearly linear over the range of the measurement errors, which is usually the case for balances with errors of a few percent, and it can mislead for strongly curved constraints or estimates near a bound; a Monte Carlo check like that of section [4.4](https://complexsystemsintelligence.github.io/datareconciliation/book/04-linear-reconciliation.html#x8-430004.4) settles doubts. The same linearisation gives the residuals and their covariance for the gross-error tests of the next chapter.

In a nutshell: Nonlinear reconciliation

1.
Write all laws the true values obey: total, component and energy balances (bilinear), thermodynamic and kinetic relations, geometry.

2.
Add bounds (non-negative flows, fractions between 0 and 1) and a starting point: the measurements, with rough values for the unmeasured variables, or the solution of the flow-only problem.

3.
Solve ([5.1]) simultaneously: successive linearisation for small, mildly nonlinear problems; SQP with bounds; interior point (IPOPT) for large ones.

4.
Linearise at the solution for the covariance, the classification and the residuals; check by simulation where the constraints are strongly curved.

5.
Treat the thermodynamic model as part of the model: a wrong correlation produces systematic adjustments of the meters.

Where we go next. Linear or nonlinear, the estimators so far trusted the error model: every meter unbiased, every balance exact. Chapter [6](https://complexsystemsintelligence.github.io/datareconciliation/book/06-when-the-assumptions-fail-gross.html#x10-590006) uses the residuals and adjustments, whose statistics we now know, to find the meters and the balances that break this trust.
