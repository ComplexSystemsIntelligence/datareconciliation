"""Soft sensors built on reconciled data.

The subpackage collects what Part IV of the book needs beyond reconciliation
itself: benchmark data sets, dynamic regressors, time-aware validation,
hybrid structures, adaptive models, the applicability domain of a model,
propagation of input uncertainty and the pieces that connect a model to the
plant's information systems.

>>> from datareconciliation.softsensors import lagged
>>> import pandas as pd
>>> list(lagged(pd.DataFrame({"u": [1.0, 2.0, 3.0]}), 1).columns)
['u[t]', 'u[t-1]']
"""
from .adaptive import JustInTimeRegressor, MovingWindowRegressor, RecursivePLS, kernel_pls
from .applicability import ApplicabilityDomain
from .datasets import TEP_FAULTS, TEP_VARIABLES, data_home, load_debutanizer, load_sru, load_tep
from .deploy import Historian, ShadowDeployment, SoftSensorRuntime, opcua_write
from .features import LagFeatures, cross_correlation_delay, lagged, vip_scores
from .hybrid import ParallelHybrid, SerialHybrid, mixing_filter
from .uncertainty import model_jacobian, propagate
from .validation import BlockedSplit, ForwardSplit, chronological_split, evaluate, regression_metrics

__all__ = [
    "load_debutanizer", "load_sru", "load_tep", "data_home", "TEP_FAULTS", "TEP_VARIABLES",
    "lagged", "LagFeatures", "cross_correlation_delay", "vip_scores",
    "BlockedSplit", "ForwardSplit", "chronological_split", "regression_metrics", "evaluate",
    "ParallelHybrid", "SerialHybrid", "mixing_filter",
    "MovingWindowRegressor", "RecursivePLS", "JustInTimeRegressor", "kernel_pls",
    "ApplicabilityDomain", "model_jacobian", "propagate",
    "Historian", "SoftSensorRuntime", "ShadowDeployment", "opcua_write",
]
