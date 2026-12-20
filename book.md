> Data Reconciliation in Python: Where models meet measurements is the companion book of the package.

Source: https://complexsystemsintelligence.github.io/datareconciliation/book.html

# The book

[![Cover of Data Reconciliation in Python](https://complexsystemsintelligence.github.io/datareconciliation/_images/book-cover.png)](https://complexsystemsintelligence.github.io/datareconciliation/datareconciliation-book.pdf)

*Data Reconciliation in Python: Where models meet measurements* is the companion book of the package. It develops the methods in one notation and illustrates each of them with the scripts of the [example gallery](https://complexsystemsintelligence.github.io/datareconciliation/auto_examples/index.html), so the book, the documentation and the code show the same results. The book is published under the CC BY-NC-SA 4.0 license: read the [web edition](https://complexsystemsintelligence.github.io/datareconciliation/book/index.html) or download the [PDF](https://complexsystemsintelligence.github.io/datareconciliation/datareconciliation-book.pdf) or the [EPUB](https://complexsystemsintelligence.github.io/datareconciliation/datareconciliation-book.epub) edition.

## Contents

Part I, Foundations

1. Where models meet measurements: disagreement is information, the idea in one example, the fields, what reconciliation is not

2. Measurements, errors and the assumptions behind reconciliation: error components, the statistical model, seven assumptions, variance estimation

3. From flowsheet to equations: the teaching plant, graphs and incidence matrices, observability and redundancy meter by meter

Part II, Reconciliation

1. Linear reconciliation: all measured, the projection method, precision, the PCA view, reconciliation as optimisation

2. Nonlinear reconciliation: bilinear balances, energy balances, phase equilibrium, positioning, solvers

3. When the assumptions fail: smearing, statistical tests, identification and power, robust estimation, model errors

4. Dynamic reconciliation: steady-state detection, the Kalman filter, moving-horizon estimation

5. Hierarchical and multi-scale reconciliation: metering hierarchies, temporal hierarchies, reconciling predictions

6. Designing measurement networks: criteria, Pareto fronts, greedy placement, operating regimes

Part III, Reconciliation and modelling

1. Reconciliation and parameter estimation: parameters as unknowns, errors in variables, tracking fouling

2. Learning models and constraints from reconciled data: iterative PCA, training on reconciled data, projecting predictions

3. Bayesian and learning-based reconciliation: priors, posteriors near bounds, learning-based variants, choosing a method

4. Reconciliation in operation: the service cycle, drift monitoring, maintenance decisions, reproducibility

Part IV, Soft sensors built on reconciled data

1. Data-driven soft sensors: the debutanizer column, delays and dynamic regressors, validation that respects time, model families

2. Reconciliation before and beside the soft sensor: propagation of input uncertainty, conformal intervals, a failing meter

3. Hybrid soft sensors: serial and parallel structures, extrapolation on the CSTR, a melt-index soft sensor, state estimators

4. Monitoring, diagnosis and the applicability domain: T² and Q, the Tennessee Eastman benchmark, contributions, the domain of a soft sensor

5. Adaptive soft sensors and their lifecycle: kinds of drift, adaptation mechanisms, model versions and shadow tests

6. Deployment and a complete case: architecture, runtime, a month of a soft sensor in operation

Appendices: mathematical background, API reference and catalogue of the example scripts.
