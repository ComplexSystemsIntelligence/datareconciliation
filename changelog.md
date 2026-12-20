> Release history of datareconciliation: new methods, changes and fixes in every version.

Source: https://complexsystemsintelligence.github.io/datareconciliation/changelog.html

# Changelog

## Changelog

### 0.4.0 (December 2026)

Second revision of the book after a review against the classical literature and the new textbook principles of the series.

- Book: every example is a numbered worked example (task, computation, what we see, lesson) with its code and figure inside the box; a reading guide with the structure of the book and a notation list in the front matter; a summary and a transition at the end of every chapter; no separate further-reading section; an everyday first example (a bathroom scale and a suitcase).

- Classical examples reproduced with their published data: the heat exchanger with a bypass and the ammonia plant of Narasimhan and Jordache (1999), and Examples 1 and 2 of Crowe, Garcia Campos and Hrymak (1983); `benchmarks.heat_exchanger_bypass`, `ammonia_flowsheet`, `ripps_example`, `crowe_leak_example`.

- Chapter 9 rewritten: reconciliation-based multi-objective sensor placement after Dörgő and Abonyi. New module `placement`: QR-based structure (observability, degree of redundancy, degree of estimability), information-matrix criteria (A-, D-, E-optimality), power of the measurement test, local linear models of several operating regimes, NSGA-II, MOGA and Pareto-archived simulated annealing, Pareto and hypervolume tools; applications to a heat exchanger network and to activity-time monitoring on an assembly line.

- `serial_compensation` (Narasimhan and Mah), `bias_circuits` and `equivalency_classes`.

- Example code formatted to 75 characters for the example boxes.

### 0.3.1 (December 2026)

Corrections after an external review of 0.3.0.

- Linear solver: invalid covariances (non-finite, asymmetric, negative variances, not positive semidefinite) and contradictory constraints raise `ReconciliationError`; measurements that zero-variance meters cannot accommodate are rejected; a failed or infeasible bounded solve raises instead of returning an estimate; `bounds` with `model_cov`, and `model_cov` with unmeasured variables, raise `NotImplementedError` until they are solved jointly; the degrees of freedom of the global test are the rank of `V`, computed with the tolerance of its pseudo-inverse; `info["max_violation"]`.

- `estimate_variances` warns when the variances are not identifiable and can return the rank of the system.

- `ReconcilingTransformer` selects columns by name and rejects a changed column set.

- `ConformalRegressor` uses the k-th order statistic, k = ceil((n+1)(1-alpha)), and an infinite interval when the calibration set is too small.

- `Decision.codes`: stable event codes besides the reasons in words.

- `SoftSensorService.attach_lab` and `SoftSensorRuntime`: late laboratory results are attached once to the original prediction and model version.

- `ShadowDeployment.verdict` with an empty log; `opcua_write` writes typed values and reports the status of every node.

- Benchmark loaders check a digest of the loaded values of every data set.

- Book: corrected statements on the measurement test, the adjustment variance, the degrees of freedom, correlated errors, the Šidák correction and the sign of an equivalent bias (chapters 3, 4, 6); delays of the debutanizer chosen on the training half and a corrected explanation of the tree ensembles (chapter 14); validation error from a separate sample and stable codes in the complete case (chapter 19); smaller corrections in chapters 1, 2, 7, 8, 9, 12, 15, 17 and 18; installation from a tagged version on GitHub (pinned by commit); Part IV on the back cover. 17 review tests in `tests/test_review.py`.

### 0.3.0 (December 2026)

Part IV of the book, *Soft sensors built on reconciled data*, with six new chapters (data-driven soft sensors; reconciliation before and beside the soft sensor; hybrid soft sensors; monitoring, diagnosis and the applicability domain; adaptive soft sensors and their lifecycle; deployment and a complete case) and 14 new examples.

- New subpackage `datareconciliation.softsensors`: loaders of the debutanizer, sulphur recovery unit and Tennessee Eastman benchmarks (downloaded and cached on first use); `lagged`, `LagFeatures`, `cross_correlation_delay`, `vip_scores`; `BlockedSplit`, `ForwardSplit`, `chronological_split`, `regression_metrics`, `evaluate`; `SerialHybrid`, `ParallelHybrid`, `mixing_filter`; `RecursivePLS` (kernel PLS with forgetting), `MovingWindowRegressor`, `JustInTimeRegressor`; `ApplicabilityDomain`; `propagate` (GUM propagation of input uncertainty with Monte Carlo check); `Historian`, `SoftSensorRuntime`, `ShadowDeployment`, `opcua_write`.

- New benchmark: `simulate_polymer`, a polymerisation reactor with grade changes and the melt-index structure of McAuley and MacGregor (1991).

- `PCAMonitor`: no false Q alarms when all components are retained.

- Book: gallery and Colab links of the listings point to this package.

### 0.2.0 (December 2026)

A complete revision of the package and of the book, now *Data Reconciliation in Python: Where models meet measurements*.

- The book is set in the house style of the toolbox series (LaTeX, with web and EPUB editions) and rewritten: thirteen chapters in three parts, one notation, P&I-style flowsheets with orthogonal lines, a running teaching plant.

- New modules: `classify` (algebraic and graph-based observability and redundancy, equivalent sets), `thermo` (Antoine, Raoult, enthalpy), `identification` (errors in variables), `learning` (iterative PCA, constraint projection of predictions), `bayes` (Gaussian posteriors, bounded posterior sampling).

- Linear reconciliation with bounds (quadratic program) and with a covariance of model errors; nonlinear reconciliation with `trust-constr` and solver histories; moving-horizon estimation; backward elimination for sensor placement.

- Flowsheets are drawn with orthogonal lines and instrument bubbles from a layout stored in the `FlowNetwork`.

- Removed: the soft-sensor and data-fusion modules of 0.1 (`softsensor`, `fusion`); their reconciliation parts moved to `learning`.

- Examples are a sphinx-gallery collection; every computed figure of the book is produced by one of them.

### 0.1.0 (December 2026)

First release with the book *Data Reconciliation and Soft Sensors*.
