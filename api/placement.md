> Multi-objective sensor placement for data reconciliation. The functions of this module formalise the reconciliation-based sensor placement problem in the spirit of Dörgő and Abonyi (multi-objective optimal sensor placement for…

Source: https://complexsystemsintelligence.github.io/datareconciliation/api/placement.html

# Multi-objective sensor placement

Multi-objective sensor placement for data reconciliation.

The functions of this module formalise the reconciliation-based sensor placement problem in the spirit of Dörgő and Abonyi (multi-objective optimal sensor placement for data reconciliation) and Dörgő, Haragovics and Abonyi (2019):

- the balances, or their local linear models in several operating regimes, are the constraints `Ax=0`;

- a QR decomposition of the constraints gives the structural properties of a sensor set – observability, the degree of redundancy (the number of independent checks) and the degree of estimability of each variable (how many sensors must fail before it can no longer be computed);

- the *information matrix* of the independent flows integrates the precision of the sensors and the structure of the model; its eigenvalues measure the precision of the reconciled estimates (A-, D- and E-optimality);

- the *power of the measurement test* measures how well a bias in each sensor can be detected;

- the objectives are optimised together by multi-objective metaheuristics: NSGA-II (Deb et al., 2002), MOGA (Fonseca and Fleming, 1993) and a Pareto-archived simulated annealing (after Kirkpatrick et al., 1983, and Suppapitnarm et al., 2000).

A sensor set is a binary vector `q` over the variables (1: measured). Every objective is to be minimised.

QR structure, information-matrix criteria, detection power, NSGA-II, MOGA and simulated annealing.

## Classes

| [`SensorPlacementProblem`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.SensorPlacementProblem.html#datareconciliation.placement.SensorPlacementProblem)([A, sigma, cost, ...]) | The objectives of a sensor placement problem. |
|---|---|
| [`PlacementResult`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.PlacementResult.html#datareconciliation.placement.PlacementResult)(designs, F, history, ...) | Outcome of a metaheuristic: the archive of non-dominated feasible designs. |

## Functions

| [`null_basis`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.null_basis.html#datareconciliation.placement.null_basis)(A[, tol]) | Orthonormal basis `N`of the null space of `A`(`AN=0`). |
|---|---|
| [`information_matrix`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.information_matrix.html#datareconciliation.placement.information_matrix)(A, q, sigma[, N]) | Fisher information of the independent coordinates `z` of the flows. |
| [`placement_criteria`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.placement_criteria.html#datareconciliation.placement.placement_criteria)(A, q, sigma[, key, cost, ...]) | All criteria of one sensor set. |
| [`degree_of_estimability`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.degree_of_estimability.html#datareconciliation.placement.degree_of_estimability)(A, q, j[, max_order]) | Smallest number of measured variables whose loss makes variable `j` unobservable. |
| [`detection_power`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.detection_power.html#datareconciliation.placement.detection_power)(A, q, sigma[, bias, alpha, ...]) | Power of the measurement test for a bias of `bias` standard deviations (or of `bias` in the units of the variables if `absolute`). |
| [`nondominated`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.nondominated.html#datareconciliation.placement.nondominated)(F) | Boolean mask of the non-dominated rows of `F` (all objectives minimised). |
| [`hypervolume_2d`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.hypervolume_2d.html#datareconciliation.placement.hypervolume_2d)(F, ref) | Area dominated by the points `F` (two objectives, minimised) up to `ref`. |
| [`nsga2`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.nsga2.html#datareconciliation.placement.nsga2)(problem[, pop_size, generations, ...]) | NSGA-II of Deb, Pratap, Agarwal and Meyarivan (2002) on binary sensor vectors. |
| [`moga`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.moga.html#datareconciliation.placement.moga)(problem[, pop_size, generations, ...]) | Multi-objective GA of Fonseca and Fleming (1993). |
| [`mosa`](https://complexsystemsintelligence.github.io/datareconciliation/api/generated/datareconciliation.placement.mosa.html#datareconciliation.placement.mosa)(problem[, iterations, t0, t_end, ...]) | Pareto-archived multi-objective simulated annealing. |
