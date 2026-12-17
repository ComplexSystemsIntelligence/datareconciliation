# datareconciliation — design contract

`datareconciliation` is the data-reconciliation member of the ComplexSystemsIntelligence
toolbox series (fuzzyclust, srdkit, alarmkit, ...). It makes measurements and models agree:
it adjusts redundant measurements so that they satisfy the laws a system obeys, estimates the
quantities that are not measured, tells how precise the results are, finds the instruments and
model equations that cannot be trusted, and carries these tasks into model identification,
learning from data and plant operation.

This document is the single source of truth for scope, notation, API conventions, code
organisation and the structure of the book. Every module, docstring, example and chapter
follows it.

## 0. Positioning

Data reconciliation is needed wherever a model and redundant data meet:

| Field | Model (constraints) | Measurements |
|---|---|---|
| process plants | mass, component and energy balances, equilibria | flow, composition, temperature, pressure |
| metrology and acceptance tests (VDI 2048) | balances of a power or process unit | calibrated instruments with stated uncertainty |
| mineral processing, material flow analysis | mass balances of separation and recycling networks | assays, tonnages |
| power grids (state estimation) | Kirchhoff laws, network equations | voltages, power flows, PMUs |
| positioning and navigation | geometry, kinematics, map constraints | ranges, angles, independent positioning systems |
| national accounts, energy statistics, forecasts | accounting identities, hierarchies, temporal aggregation | survey data, meter readings, forecasts |

The book is written for this whole audience. Process engineering supplies the running examples
because it is where the methods were developed and where they are used most, so a process engineer
finds the plant at once; every chapter states the method in the general form *measurements +
constraints + uncertainty* before applying it.

## 1. Notation (docstrings, Sphinx and the book)

| Symbol | Meaning | Code name |
|---|---|---|
| $\mathcal{G}=(\mathcal{V},\mathcal{E})$ | process graph: nodes (units, plus the environment node) and edges (streams) | `FlowNetwork.graph` |
| $m$, $n$ | number of balance equations (process units) and of variables (streams) | `m`, `n` |
| $\mathbf{B}\in\{-1,0,1\}^{m\times n}$ | incidence matrix of the graph (environment row removed); $+1$ stream enters the unit, $-1$ leaves | `network.incidence()` |
| $\mathbf{x}\in\mathbb{R}^{p}$ | true values of the measured variables | – |
| $\mathbf{u}\in\mathbb{R}^{n-p}$ | true values of the unmeasured variables | – |
| $\mathbf{y}=\mathbf{x}+\boldsymbol{\varepsilon}$ | measurements; $\boldsymbol{\varepsilon}$ random measurement errors | `y` |
| $\boldsymbol{\Sigma}=\operatorname{cov}(\boldsymbol{\varepsilon})$, $\sigma_j$ | covariance matrix of the errors, standard deviation of meter $j$ | `Sigma`, `sigma` |
| $\mathbf{A}_x\mathbf{x}+\mathbf{A}_u\mathbf{u}=\mathbf{c}$ | linear constraints, partitioned into measured and unmeasured columns; $\mathbf{c}$ known terms | `A`, `measured`, `b` |
| $\mathbf{f}(\mathbf{x},\mathbf{u},\boldsymbol{\theta})=\mathbf{0}$, $\mathbf{g}(\cdot)\le\mathbf{0}$ | nonlinear equality and inequality constraints, model parameters $\boldsymbol{\theta}$ | `f`, `g`, `theta` |
| $\hat{\mathbf{x}}$, $\hat{\mathbf{u}}$, $\hat{\boldsymbol{\theta}}$ | reconciled measured variables, estimated unmeasured variables and parameters | `x_hat`, `u_hat`, `theta_hat` |
| $\mathbf{a}=\mathbf{y}-\hat{\mathbf{x}}$ | adjustments | `adjustment` |
| $\mathbf{P}$ | projection matrix, $\mathbf{P}\mathbf{A}_u=\mathbf{0}$ (Crowe) | `Projection.P` |
| $\mathbf{r}=\mathbf{P}(\mathbf{A}_x\mathbf{y}-\mathbf{c})$, $\mathbf{V}=\operatorname{cov}(\mathbf{r})$ | constraint residuals (imbalances) of the reduced system and their covariance | `residual`, `V` |
| $\hat{\boldsymbol{\Sigma}}$ | covariance of the reconciled values | `Sigma_hat` |
| $\gamma=\mathbf{r}^\mathsf{T}\mathbf{V}^{-1}\mathbf{r}$ | global test statistic, $\chi^2_\nu$ with $\nu=\operatorname{rank}\mathbf{V}$ degrees of freedom | `global_test` |
| $z_{r,i}$, $z_{a,j}$ | nodal and measurement test statistics | `nodal_test`, `measurement_test` |
| $\rho(\cdot)$, $\psi(\cdot)$ | robust loss and influence function | `loss="huber"` |
| $\mathbf{x}_k$, $\mathbf{w}_k$, $\mathbf{v}_k$ | state, process and measurement noise at time $k$ (dynamic chapter) | `KalmanFilter` |
| $\mathbf{S}$, $\mathbf{b}_t$ | summing matrix and bottom-level series of a hierarchy | `Hierarchy.S` |
| $\mathbf{q}\in\{0,1\}^n$ | sensor placement (1: measured) | `sensors` |
| $\mathbf{Y}\in\mathbb{R}^{N\times n}$ | data matrix of $N$ samples | `Y` |
| $\mathbf{W}$ | loadings of the principal subspace; its orthogonal complement spans the learned constraints | `PCAConstraints.components_` |

Vectors are bold lower case, matrices bold upper case, sets calligraphic. Stream variables are
named `F1, F2, ...` (flows), `w1A` (mass fraction of A in stream 1), `T1` (temperature); units
`M1` (mixer), `R1` (reactor), `S1` (separator), `SP1` (splitter), `E1` (heat exchanger). The
environment node is `ENV`. Units: kg/h, °C, mass fractions.

## 2. Data model

* `FlowNetwork`: units, streams, and the coordinates of a flowsheet layout (`pos`) so that every
  figure of the package draws the plant with orthogonal lines in the same arrangement as the P&I
  figures of the book.
* `ReconciliationResult`: reconciled and estimated values, adjustments, covariances, statistics,
  classification; `to_frame()` gives one tidy table.
* `Classification`: for every variable `redundant`, `nonredundant`, `observable`, `unobservable`.

## 3. API conventions

* Functions return result objects with documented attributes; estimators that learn from data
  (`PCAConstraints`, `ReconcilingTransformer`, `ErrorsInVariables`) follow the scikit-learn
  contract (`fit` returns `self`, learned attributes end in `_`).
* Plotting functions take results and return the matplotlib `Axes`.
* `random_state` everywhere. Dependencies: numpy, scipy, pandas, scikit-learn, networkx,
  matplotlib. Optional: `pyomo`/`cyipopt` (large nonlinear problems), `mlflow`.

## 4. Package layout

```
src/datareconciliation/
  network.py       FlowNetwork, incidence matrix, layout, from_yaml
  classify.py      observability and redundancy (graph and algebraic), equivalent sets
  linear.py        reconcile (all measured, partially measured), Projection, statistics
  nonlinear.py     bilinear and nonlinear reconciliation (SLSQP, successive linearisation)
  thermo.py        Antoine/Raoult equilibrium, enthalpy correlations used as constraints
  gross.py         global, nodal, measurement and GLR tests, serial elimination, power
  robust.py        M-estimators by IRLS
  dynamic.py       Kalman filter with constraints, EKF, moving-horizon estimation
  steady.py        steady-state detection
  hierarchical.py  hierarchies, summing matrix, temporal aggregation, MinT
  design.py        sensor-network evaluation, enumeration, greedy, Pareto, regimes
  identification.py errors-in-variables parameter estimation, simultaneous DR+PE
  learning.py      PCA/IPCA constraints, reconciled training data, constraint projection layer
  bayes.py         Gaussian conjugate reconciliation, truncated (bounded) posterior sampling
  monitor.py       residual monitoring, drift, signal quality
  lifecycle.py     model cards, registry, retraining policy
  plotting.py      flowsheets with orthogonal lines, reconciliation plots
  benchmarks/      teaching plant, steam network, flash drum, CSTR, positioning, hierarchies
  datasets/        Tennessee Eastman loader
```

## 5. Running examples

1. **Teaching plant** (chapters 3–6, 9–11): mixer M1, reactor R1, separator S1, splitter SP1 with
   recycle; seven streams F1–F7 (fresh feed, reactor feed, reactor effluent, overhead product,
   bottoms, recycle, purge). Extended with components (A→B in the reactor) for the bilinear case
   and temperatures/heat exchanger for the energy balance.
2. **Steam network** (chapters 6, 9): utility network of 9 units and 16 streams, the classic size
   of gross-error studies.
3. **Flash drum** (chapter 5): benzene–toluene, Antoine and Raoult equilibrium as constraints.
4. **CSTR** (chapter 7): exothermic reactor of Seborg et al., used only for dynamic estimation.
5. **Warehouse positioning** (chapters 1, 5): two positioning systems and the aisle geometry
   (Rácz-Szabó, Ruppert, Abonyi 2024).
6. **Energy hierarchy** (chapter 8): site → plants → units, hourly → daily → monthly.
7. **Polymerisation reactor** (chapters 16, 18): grade changes, melt index with the
   McAuley–MacGregor structure (learned instantaneous MI, known log-mixing with residence time
   W/P), discharge rate reconciled from E = P + V; catalyst deactivation and step changes.
8. **Industrial benchmarks** (chapters 14, 17, 18): debutanizer column and sulphur recovery unit
   (Fortuna et al. 2003, 2005, 2007) and the Tennessee Eastman process (Downs & Vogel 1993; data
   of Braatz et al.), downloaded and cached by `datareconciliation.softsensors` on first use.

## 6. Book

*Data Reconciliation in Python — Where models meet measurements* (János Abonyi). LaTeX, the
house style of the series (Libertinus, Raleway, IBM Plex Mono, Okabe–Ito colours, Pannon blue),
CC BY-NC-SA 4.0; code MIT. Figures of computed results come from the example scripts; concept
figures and every flowsheet are TikZ, drawn with orthogonal lines in P&I style.

Part I — Foundations
1. Where models meet measurements
2. Measurements, errors and the assumptions behind reconciliation
3. From flowsheet to equations: process models as graphs

Part II — Reconciliation
4. Linear reconciliation (all measured; partially measured; precision; the PCA view; the optimisation problem)
5. Nonlinear reconciliation (bilinear balances, energy balances, thermodynamic constraints, solvers)
6. When the assumptions fail: gross errors, non-Gaussian errors and model errors
7. Dynamic reconciliation (steady state, Kalman filtering with constraints, moving-horizon estimation)
8. Hierarchical and multi-scale reconciliation
9. Designing measurement networks

Part III — Reconciliation and modelling
10. Reconciliation and parameter estimation
11. Learning models and constraints from reconciled data
12. Bayesian and learning-based reconciliation
13. Reconciliation in operation

Part IV — Soft sensors built on reconciled data
14. Data-driven soft sensors (dynamic regressors, time-aware validation, model families)
15. Reconciliation before and beside the soft sensor (input uncertainty, conformal intervals, gross errors)
16. Hybrid soft sensors (serial and parallel structures, the CSTR, a melt-index sensor, state estimators)
17. Monitoring, diagnosis and the applicability domain (T², Q, Tennessee Eastman, contributions)
18. Adaptive soft sensors and their lifecycle (drift types, adaptation mechanisms, versions and shadow tests)
19. Deployment and a complete case (architecture, runtime, a month of operation on the teaching plant)

Appendices: A. Mathematical background; B. API reference; C. Example scripts and benchmarks.

## 7. Literature base

Monographs: Narasimhan & Jordache (2000), Romagnoli & Sánchez (2000), Veverka & Madron (1997),
Bagajewicz (2010), VDI 2048. Origins: Kuehn & Davidson (1961), Václavek (1969), Mah et al. (1976),
Crowe et al. (1983), Crowe (1986, 1989), Stanley & Mah (1981), Kretsovalis & Mah (1987).
Modern: Bayesian (Bakshi et al. 2001; Koermer/BayesMassBal; Lupton & Allwood 2017), MHE (Rao,
Rawlings & Mayne 2003; Haseltine & Rawlings 2005), robust (Arora & Biegler 2001; Llanos et al.
2015), PCA/IPCA (Narasimhan & Shah 2008; Narasimhan & Bhatt 2015), hierarchical forecasts
(Hyndman et al. 2011; Wickramasuriya et al. 2019; Athanasopoulos et al. 2024), hard-constrained
learning (Chen, Constante Flores & Li 2024), MFA (Cencic 2016). Own work: Farsang et al.,
Dörgő et al. 2019, Hanzelik et al., Rácz-Szabó et al. 2024, Győry et al. 2024.
Soft sensors: Fortuna et al. (2007), Kadlec et al. (2009, 2011), McAuley & MacGregor (1991),
Psichogios & Ungar (1992), von Stosch et al. (2014), Qin (1998), Cheng & Chiu (2004), Yue & Qin
(2001), Bergmeir & Benítez (2012), Studer et al. (2021), Feil et al. (2004), Hanzelik et al. (2022).
