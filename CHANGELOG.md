# Changelog

## 0.3.0 (December 2026)

Part IV of the book, *Soft sensors built on reconciled data*, with six new chapters
(data-driven soft sensors; reconciliation before and beside the soft sensor; hybrid
soft sensors; monitoring, diagnosis and the applicability domain; adaptive soft sensors
and their lifecycle; deployment and a complete case) and 14 new examples.

* New subpackage `datareconciliation.softsensors`: loaders of the debutanizer, sulphur
  recovery unit and Tennessee Eastman benchmarks (downloaded and cached on first use);
  `lagged`, `LagFeatures`, `cross_correlation_delay`, `vip_scores`; `BlockedSplit`,
  `ForwardSplit`, `chronological_split`, `regression_metrics`, `evaluate`;
  `SerialHybrid`, `ParallelHybrid`, `mixing_filter`; `RecursivePLS` (kernel PLS with
  forgetting), `MovingWindowRegressor`, `JustInTimeRegressor`; `ApplicabilityDomain`;
  `propagate` (GUM propagation of input uncertainty with Monte Carlo check);
  `Historian`, `SoftSensorRuntime`, `ShadowDeployment`, `opcua_write`.
* New benchmark: `simulate_polymer`, a polymerisation reactor with grade changes and the
  melt-index structure of McAuley and MacGregor (1991).
* `PCAMonitor`: no false Q alarms when all components are retained.
* Book: gallery and Colab links of the listings point to this package.

## 0.2.0 (December 2026)

A complete revision of the package and of the book, now *Data Reconciliation in
Python: Where models meet measurements*.

- The book is set in the house style of the toolbox series (LaTeX, with web and
  EPUB editions) and rewritten: thirteen chapters in three parts, one notation,
  P&I-style flowsheets with orthogonal lines, a running teaching plant.
- New modules: `classify` (algebraic and graph-based observability and
  redundancy, equivalent sets), `thermo` (Antoine, Raoult, enthalpy),
  `identification` (errors in variables), `learning` (iterative PCA, constraint
  projection of predictions), `bayes` (Gaussian posteriors, bounded posterior
  sampling).
- Linear reconciliation with bounds (quadratic program) and with a covariance of
  model errors; nonlinear reconciliation with `trust-constr` and solver histories;
  moving-horizon estimation; backward elimination for sensor placement.
- Flowsheets are drawn with orthogonal lines and instrument bubbles from a layout
  stored in the `FlowNetwork`.
- Removed: the soft-sensor and data-fusion modules of 0.1 (`softsensor`,
  `fusion`); their reconciliation parts moved to `learning`.
- Examples are a sphinx-gallery collection; every computed figure of the book is
  produced by one of them.

## 0.1.0 (December 2026)

First release with the book *Data Reconciliation and Soft Sensors*.
