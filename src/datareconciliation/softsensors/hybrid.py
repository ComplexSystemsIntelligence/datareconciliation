"""Hybrid (semi-mechanistic) soft sensors.

Two structures cover most applications (Psichogios and Ungar, 1992; Thompson
and Kramer, 1994; von Stosch et al., 2014):

* :class:`ParallelHybrid` -- a first-principles prediction plus a data-driven
  correction learned from its residuals, ``y = f(x) + g(x)``.
* :class:`SerialHybrid` -- a data-driven model supplies a quantity that the
  first-principles structure needs but cannot compute (a rate, a
  correlation, an efficiency), ``y = f(x, g(x))``. The training targets of
  ``g`` are obtained by inverting ``f`` on the training data.

Both are scikit-learn regressors, so they can be validated, wrapped in
conformal intervals and deployed like any other model.
"""
from __future__ import annotations

from typing import Callable

import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.linear_model import Ridge

__all__ = ["ParallelHybrid", "SerialHybrid", "mixing_filter"]


class ParallelHybrid(BaseEstimator, RegressorMixin):
    """``y = first_principles(X) + estimator(X)``.

    ``first_principles`` maps an input array to a prediction. With
    ``augment=True`` the first-principles prediction is also given to the
    corrector as an extra input.
    """

    def __init__(self, first_principles: Callable | None = None, estimator=None, augment: bool = False):
        self.first_principles = first_principles
        self.estimator = estimator
        self.augment = augment

    def _z(self, X, f):
        return np.column_stack([X, f]) if self.augment else X

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y, float).ravel()
        f = np.ravel(self.first_principles(X))
        self.estimator_ = clone(self.estimator) if self.estimator is not None else Ridge(1e-3)
        self.estimator_.fit(self._z(X, f), y - f)
        return self

    def predict(self, X):
        X = np.asarray(X, float)
        f = np.ravel(self.first_principles(X))
        return f + np.ravel(self.estimator_.predict(self._z(X, f)))


class SerialHybrid(BaseEstimator, RegressorMixin):
    """``y = structure(X, theta)`` with ``theta = estimator(X[:, inputs])``.

    Parameters
    ----------
    structure : callable ``(X, theta) -> y``, the known part of the model.
    inverse : callable ``(X, y) -> theta``, the value of the unknown quantity
        that makes ``structure`` reproduce ``y`` (used to build training targets).
    estimator : regressor learning ``theta`` from the inputs.
    inputs : column indices given to the estimator (default: all).
    transform, inverse_transform : optional monotone maps (e.g. ``np.log`` and
        ``np.exp``) in which ``theta`` is learned, to keep it positive.
    """

    def __init__(self, structure: Callable | None = None, inverse: Callable | None = None, estimator=None,
                 inputs=None, transform: Callable | None = None, inverse_transform: Callable | None = None):
        self.structure = structure
        self.inverse = inverse
        self.estimator = estimator
        self.inputs = inputs
        self.transform = transform
        self.inverse_transform = inverse_transform

    def _x(self, X):
        return X if self.inputs is None else X[:, self.inputs]

    def fit(self, X, y):
        X, y = np.asarray(X, float), np.asarray(y, float).ravel()
        theta = np.ravel(self.inverse(X, y))
        ok = np.isfinite(theta)
        target = self.transform(theta[ok]) if self.transform else theta[ok]
        self.estimator_ = clone(self.estimator) if self.estimator is not None else Ridge(1e-3)
        self.estimator_.fit(self._x(X)[ok], target)
        return self

    def predict_theta(self, X):
        g = np.ravel(self.estimator_.predict(self._x(np.asarray(X, float))))
        return self.inverse_transform(g) if self.inverse_transform else g

    def predict(self, X):
        X = np.asarray(X, float)
        return np.ravel(self.structure(X, self.predict_theta(X)))


def mixing_filter(Z, tau, dt: float, z0=None) -> np.ndarray:
    """Pass every column of ``Z`` through a well-mixed vessel with residence time ``tau``.

    Solves ``tau(t) dz/dt = Z(t) - z`` exactly for inputs held constant over
    each sampling interval ``dt``; ``tau`` may vary in time (a scalar or one
    value per sample). This is the known dynamic part of a serial hybrid model
    of a property that mixes linearly in a continuous stirred vessel (the
    logarithm of the melt index in a polymerisation reactor, a concentration
    in a buffer tank). Because the filter is linear, a model that is linear in
    its parameters before the filter stays linear after it.
    """
    Z = np.asarray(Z, float)
    one = Z.ndim == 1
    Z = Z[:, None] if one else Z
    tau = np.broadcast_to(np.asarray(tau, float), (len(Z),))
    a = np.exp(-dt / tau)
    out = np.empty_like(Z)
    out[0] = Z[0] if z0 is None else z0
    for k in range(1, len(Z)):
        out[k] = a[k] * out[k - 1] + (1 - a[k]) * Z[k]
    return out[:, 0] if one else out
