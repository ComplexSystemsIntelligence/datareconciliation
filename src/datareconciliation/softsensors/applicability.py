"""The applicability domain of a data-driven soft sensor.

A data-driven model is an interpolator: its predictions are supported by data
only where the training inputs were. A new input can leave that region in two
ways (MacGregor and Kourti, 1995): along the directions of normal variation,
but further than seen before (large Hotelling T^2), or across them, breaking
the correlation structure of the training data (large Q). Either way the
prediction is an extrapolation and should be flagged, whatever its value.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from ..monitor import PCAMonitor

__all__ = ["ApplicabilityDomain"]


class ApplicabilityDomain(PCAMonitor):
    """PCA model of the training inputs with T^2, Q and their combined index.

    The combined index of Yue and Qin (2001), ``phi = T2 / T2_lim + Q / Q_lim``,
    gives one number per sample; values above 2 mean that at least one of the
    two statistics is far outside its limit. :meth:`inside` returns a boolean
    mask of samples within both limits.
    """

    def statistics(self, X) -> pd.DataFrame:
        s = super().statistics(X)
        s["phi"] = s["T2"] / self.t2_limit_ + (s["Q"] / self.q_limit_ if self.q_limit_ > 0 else 0.0)
        return s

    def inside(self, X) -> np.ndarray:
        return ~self.statistics(X)["alarm"].to_numpy()

    def leverage(self, X) -> np.ndarray:
        """Leverage ``h = 1/n + T2/(n-1)`` of new samples (Hotelling scale)."""
        return 1.0 / self.n_ + self.statistics(X)["T2"].to_numpy() / (self.n_ - 1)

    def fit(self, X):
        super().fit(X)
        self.n_ = len(np.asarray(X))
        return self

    def coverage(self, X) -> float:
        """Share of samples inside the domain."""
        return float(np.mean(self.inside(X)))

