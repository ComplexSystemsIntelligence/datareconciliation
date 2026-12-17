# Changelog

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
