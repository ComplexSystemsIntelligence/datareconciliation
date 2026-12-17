"""Data fusion for soft sensors built on several analysers (e.g. MIR and Raman spectra).

Three classical levels are implemented as scikit-learn estimators:

* low level  -- the blocks are scaled and concatenated, one model is trained;
* mid level  -- features (PCA scores) are extracted per block and concatenated;
* high level -- one model per block, the predictions are combined, either by
  averaging, by inverse-variance weighting (the reconciliation estimator of two
  "measurements" of the same quantity) or by a second-layer learner (stacking).

The complex-level ensemble fusion of Hanzelik et al. (2025) is a two-layer
stacking of several block models and fusion levels; :class:`StackedFusion`
covers it when the first layer receives the low-, mid- and per-block models.
"""
from __future__ import annotations

from typing import Sequence

import numpy as np
from sklearn.base import BaseEstimator, RegressorMixin, clone
from sklearn.decomposition import PCA
from sklearn.linear_model import Ridge
from sklearn.model_selection import KFold, cross_val_predict
from sklearn.preprocessing import StandardScaler

__all__ = ["BlockScaler", "LowLevelFusion", "MidLevelFusion", "HighLevelFusion", "StackedFusion",
           "inverse_variance_fusion"]


def _split(X, blocks):
    X = np.asarray(X, float)
    out, start = [], 0
    for b in blocks:
        out.append(X[:, start:start + b])
        start += b
    return out


class BlockScaler:
    """Autoscale every block and divide it by sqrt(block size) so that each block
    has the same total variance (block scaling)."""

    def __init__(self, blocks: Sequence[int]):
        self.blocks = list(blocks)

    def fit(self, X):
        self.scalers_ = [StandardScaler().fit(B) for B in _split(X, self.blocks)]
        return self

    def transform(self, X):
        return np.hstack([s.transform(B) / np.sqrt(B.shape[1])
                          for s, B in zip(self.scalers_, _split(X, self.blocks))])


class LowLevelFusion(BaseEstimator, RegressorMixin):
    def __init__(self, blocks: Sequence[int], estimator=None):
        self.blocks = blocks
        self.estimator = estimator

    def fit(self, X, y):
        self.scaler_ = BlockScaler(self.blocks).fit(X)
        self.est_ = clone(self.estimator) if self.estimator is not None else Ridge(1.0)
        self.est_.fit(self.scaler_.transform(X), y)
        return self

    def predict(self, X):
        return self.est_.predict(self.scaler_.transform(X))


class MidLevelFusion(BaseEstimator, RegressorMixin):
    def __init__(self, blocks: Sequence[int], n_components: int | Sequence[int] = 5, estimator=None):
        self.blocks = blocks
        self.n_components = n_components
        self.estimator = estimator

    def _features(self, X):
        return np.hstack([p.transform(s.transform(B)) for p, s, B in
                          zip(self.pcas_, self.scalers_, _split(X, self.blocks))])

    def fit(self, X, y):
        nc = self.n_components if isinstance(self.n_components, (list, tuple)) else [self.n_components] * len(self.blocks)
        parts = _split(X, self.blocks)
        self.scalers_ = [StandardScaler().fit(B) for B in parts]
        self.pcas_ = [PCA(min(k, B.shape[1], len(B) - 1)).fit(s.transform(B))
                      for k, s, B in zip(nc, self.scalers_, parts)]
        self.est_ = clone(self.estimator) if self.estimator is not None else Ridge(1.0)
        self.est_.fit(self._features(X), y)
        return self

    def predict(self, X):
        return self.est_.predict(self._features(X))


def inverse_variance_fusion(predictions: np.ndarray, variances: Sequence[float]) -> np.ndarray:
    """Minimum-variance combination of unbiased predictions of the same quantity.

    This is the reconciliation of several redundant 'measurements' of one
    variable: the weights are proportional to the inverse error variances.
    """
    P = np.atleast_2d(np.asarray(predictions, float))
    w = 1.0 / np.asarray(variances, float)
    return P @ (w / w.sum())


class HighLevelFusion(BaseEstimator, RegressorMixin):
    """One model per block, predictions combined by inverse-variance weights
    estimated with cross-validation."""

    def __init__(self, blocks: Sequence[int], estimators=None, cv: int = 5):
        self.blocks = blocks
        self.estimators = estimators
        self.cv = cv

    def fit(self, X, y):
        parts = _split(X, self.blocks)
        ests = self.estimators or [Ridge(1.0) for _ in parts]
        self.models_, var = [], []
        for e, B in zip(ests, parts):
            m = clone(e)
            p = cross_val_predict(m, B, y, cv=KFold(self.cv))
            var.append(np.var(np.asarray(y) - p))
            self.models_.append(m.fit(B, y))
        self.var_ = np.asarray(var)
        return self

    def predict(self, X):
        P = np.column_stack([m.predict(B) for m, B in zip(self.models_, _split(X, self.blocks))])
        return inverse_variance_fusion(P, self.var_)


class StackedFusion(BaseEstimator, RegressorMixin):
    """Two-layer stacking. First-layer models are ``(estimator, column_selector)``
    pairs, where the selector is a slice or index array of the input columns;
    their out-of-fold predictions train the second-layer model."""

    def __init__(self, base_models, meta=None, cv: int = 5):
        self.base_models = base_models
        self.meta = meta
        self.cv = cv

    def fit(self, X, y):
        X = np.asarray(X, float)
        Z, self.fitted_ = [], []
        for est, cols in self.base_models:
            Xi = X[:, cols]
            Z.append(cross_val_predict(clone(est), Xi, y, cv=KFold(self.cv)))
            self.fitted_.append((clone(est).fit(Xi, y), cols))
        self.meta_ = clone(self.meta) if self.meta is not None else Ridge(1e-3, positive=True)
        self.meta_.fit(np.column_stack(Z), y)
        return self

    def predict(self, X):
        X = np.asarray(X, float)
        Z = np.column_stack([m.predict(X[:, cols]) for m, cols in self.fitted_])
        return self.meta_.predict(Z)
