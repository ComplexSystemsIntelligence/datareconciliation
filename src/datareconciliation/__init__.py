"""datareconciliation -- where models meet measurements.

Companion package of the open book *Data Reconciliation in Python* (Abonyi,
University of Pannonia). The main entry points:

>>> from datareconciliation import FlowNetwork, reconcile
>>> from datareconciliation.benchmarks import teaching_plant, make_measurements
>>> net, x = teaching_plant()
>>> y = make_measurements(x, sigma=1.0, seed=1).iloc[0]
>>> res = reconcile(net, y.to_dict(), sigma=1.0)
>>> bool(net.is_consistent(res.x_hat))
True
"""
from .network import ENV, FlowNetwork
from .linear import (ReconciliationError, ReconciliationResult, check_consistency, check_covariance, estimate_variances,
                     project, reconcile, reconcile_linear)
from .nonlinear import numerical_jacobian, reconcile_nonlinear, successive_linearization
from .robust import reconcile_robust
from .gross import (global_test, glr_test, measurement_test, nodal_test, power_simulation,
                    serial_compensation, serial_elimination, sidak)
from .dynamic import ExtendedKalmanFilter, KalmanFilter, MovingHorizonEstimator, augment_input_model, moving_window_reconciliation
from .steady import r_statistic, steady_segments, steady_state_mask
from .design import backward_elimination, enumerate_sensor_sets, evaluate_sensor_set, greedy_placement, pareto_front
from .monitor import BalanceMonitor, PageHinkley, PCAMonitor, cusum, ewma, population_stability_index, signal_quality
from .classify import (Classification, bias_circuits, classify, classify_graph, equivalency_classes,
                       equivalent_sets)
from .learning import ConformalRegressor, ConstraintProjector, PCAConstraints, ReconcilingTransformer
from .identification import EIVResult, errors_in_variables, profile_objective
from .bayes import gaussian_posterior, sample_bounded_posterior
from .hierarchical import Hierarchy, error_weights, reconcile_hierarchy
from .report import report_markdown, uncertainty_report

__version__ = "0.4.0"
