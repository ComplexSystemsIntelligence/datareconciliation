"""Learning from reconciled data, and learning the constraints themselves.

* :class:`PCAConstraints` -- iterative principal component analysis (IPCA,
  Narasimhan and Shah 2008): estimates the linear constraints *and* the error
  variances from data when no model is available; with them it reconciles new
  samples exactly as :func:`~datareconciliation.linear.reconcile_linear` does
  with a known model.
* :class:`ReconcilingTransformer` -- a scikit-learn transformer that reconciles
  the measured inputs of a data-driven model, in training and in operation.
* :class:`ConstraintProjector` -- wraps any multi-output regressor and projects
  its predictions onto the constraints (the KKT projection of hard-constrained
  neural networks; Chen, Constante Flores and Li 2024), which can only reduce
  the error when the truth satisfies the constraints.
* :class:`ConformalRegressor` -- split-conformal prediction intervals.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import linalg
from sklearn.base import BaseEstimator, RegressorMixin, TransformerMixin, clone
from sklearn.linear_model import Ridge

from .linear import estimate_variances, project

__all__ = ["PCAConstraints", "ReconcilingTransformer", "ConstraintProjector", "ConformalRegressor"]


class PCAConstraints(BaseEstimator, TransformerMixin):
    """Linear constraints and error variances learned from data (iterative PCA).

    Parameters
    ----------
    n_constraints : number of linear constraints the true values satisfy (the
        number of eigenvalues at the noise level).
    min_std : lower bound of an estimated error standard deviation, as a
        fraction of the total standard deviation of the variable.
    iterative : if True (IPCA), alternate between PCA of the data scaled by the
        current error standard deviations and the indirect estimation of the
        variances from the residuals of the learned constraints; if False, plain
        PCA of autoscaled data (the variances are then unknown and the data are
        scaled by their total standard deviation).

    Attributes
    ----------
    A_ : (n_constraints, n) learned constraint matrix, ``A_ @ (x - mean_) = 0``.
    noise_std_ : estimated standard deviations of the measurement errors (IPCA).
    """

    def __init__(self, n_constraints: int, iterative: bool = True, max_iter: int = 200, tol: float = 1e-8,
                 min_std: float = 0.05):
        self.n_constraints = n_constraints
        self.iterative = iterative
        self.max_iter = max_iter
        self.tol = tol
        self.min_std = min_std

    def fit(self, Y, y=None):
        Y = np.asarray(Y, float)
        self.mean_ = Y.mean(0)
        Yc = Y - self.mean_
        m = self.n_constraints
        total = Yc.std(0, ddof=1)
        s = total.copy()
        for it in range(self.max_iter if self.iterative else 1):
            Z = Yc / s
            evals, evecs = np.linalg.eigh(np.cov(Z, rowvar=False))
            A = (evecs[:, :m] / s[:, None]).T                 # smallest eigenvalues -> constraints
            if not self.iterative:
                break
            # floor: a variance that the residuals cannot resolve is kept at a
            # small fraction of the total spread instead of collapsing to zero
            s_new = np.maximum(np.sqrt(np.clip(estimate_variances(A, Yc), 0, None)), self.min_std * total)
            if np.max(np.abs(s_new - s) / s) < self.tol:
                s = s_new
                break
            s = s_new
        self.n_iter_ = it + 1
        self.A_ = A
        self.noise_std_ = s if self.iterative else np.full(Y.shape[1], np.nan)
        self.eigenvalues_ = np.sort(evals)[::-1]
        self.scale_ = s
        return self

    def transform(self, Y):
        """Reconcile samples against the learned constraints (weights from the estimated variances)."""
        Y = np.asarray(Y, float)
        S = np.diag(self.scale_ ** 2)
        A = self.A_
        K = S @ A.T @ np.linalg.inv(A @ S @ A.T)
        R = (Y - self.mean_) @ A.T
        return Y - R @ K.T


class ConstraintProjector(BaseEstimator, RegressorMixin):
    """Make the predictions of a multi-output regressor satisfy ``A y = c``.

    The predictions are projected onto the constraint set in the metric of
    ``W`` (default identity): ``y_c = y - W A^T (A W A^T)^-1 (A y - c)``, the
    reconciliation formula with the predictions as measurements. If the true
    outputs satisfy the constraints, the projection never increases the
    ``W^-1``-weighted error of a prediction.
    """

    def __init__(self, estimator, A, c=None, W=None):
        self.estimator = estimator
        self.A = A
        self.c = c
        self.W = W

    def fit(self, X, Y):
        self.estimator_ = clone(self.estimator).fit(X, Y)
        A = np.atleast_2d(np.asarray(self.A, float))
        W = np.eye(A.shape[1]) if self.W is None else np.asarray(self.W, float)
        W = np.diag(W) if W.ndim == 1 else W
        self.K_ = W @ A.T @ np.linalg.inv(A @ W @ A.T)
        self.c_ = np.zeros(A.shape[0]) if self.c is None else np.asarray(self.c, float)
        self.A_ = A
        return self

    def predict(self, X):
        Y = np.atleast_2d(self.estimator_.predict(X))
        return Y - (Y @ self.A_.T - self.c_) @ self.K_.T


class ReconcilingTransformer(BaseEstimator, TransformerMixin):
    """Reconcile the measured columns of ``X`` against ``A x + b = 0``.

    Parameters
    ----------
    A : constraint matrix over the reconciled variables.
    sigma : measurement standard deviations of those variables.
    columns : indices (or names, for DataFrames) of the columns of ``X`` that
        are the variables of ``A``, in the same order. Other columns pass
        through unchanged. A transformer fitted on a DataFrame selects columns
        by name: later frames may order their columns differently (the output
        follows the order seen in fitting), but a missing or extra column raises
        ``ValueError``. A transformer fitted on an array requires arrays with
        the same number of columns.
    add_statistics : append the global test statistic and the standardised
        adjustments as extra features.
    """

    def __init__(self, A, sigma, columns=None, b=None, add_statistics: bool = False):
        self.A = A
        self.sigma = sigma
        self.columns = columns
        self.b = b
        self.add_statistics = add_statistics

    def fit(self, X, y=None):
        A = np.asarray(self.A, float)
        n = A.shape[1]
        P = project(A, np.ones(n, bool), self.b)
        S = np.diag(np.asarray(self.sigma, float) ** 2)
        G, c = P.G, P.c
        V = G @ S @ G.T
        self.Vi_ = linalg.pinv(V)
        self.K_ = S @ G.T @ self.Vi_
        self.G_, self.c_ = G, c
        W = self.K_ @ G @ S
        self.sd_adj_ = np.sqrt(np.clip(np.diag(W), 1e-300, None))
        if isinstance(X, pd.DataFrame):
            if X.columns.has_duplicates:
                raise ValueError("duplicate column names")
            cols = self.columns if self.columns is not None else list(X.columns[:n])
            self.col_idx_ = [X.columns.get_loc(c) for c in cols]
            self.feature_names_in_ = np.asarray(X.columns)
        else:
            self.col_idx_ = list(range(n)) if self.columns is None else list(self.columns)
        self.n_features_in_ = np.asarray(X).shape[1]
        return self

    def _aligned(self, X):
        if isinstance(X, pd.DataFrame) and hasattr(self, "feature_names_in_"):
            names = list(self.feature_names_in_)
            if X.columns.has_duplicates or set(X.columns) != set(names):
                missing = sorted(set(names) - set(X.columns))
                extra = sorted(set(X.columns) - set(names))
                raise ValueError(f"column set differs from fitting: missing {missing}, unexpected {extra}")
            return X[names]
        Xa = np.asarray(X)
        if Xa.ndim != 2 or Xa.shape[1] != self.n_features_in_:
            raise ValueError(f"expected {self.n_features_in_} columns, got shape {Xa.shape}")
        return X

    def transform(self, X):
        X = self._aligned(X)
        is_df = isinstance(X, pd.DataFrame)
        Xa = np.asarray(X, float).copy()
        Z = Xa[:, self.col_idx_]
        r = Z @ self.G_.T + self.c_
        adj = r @ self.K_.T
        Xa[:, self.col_idx_] = Z - adj
        if self.add_statistics:
            gamma = np.einsum("ij,jk,ik->i", r, self.Vi_, r)
            z = adj / self.sd_adj_
            Xa = np.column_stack([Xa, gamma, z])
        if is_df and not self.add_statistics:
            return pd.DataFrame(Xa, index=X.index, columns=X.columns)
        return Xa


class ConformalRegressor(BaseEstimator, RegressorMixin):
    """Split conformal prediction intervals around any regressor.

    A fraction of the training data is held out for calibration; the interval
    half-width is the ``k``-th smallest absolute calibration residual with
    ``k = ceil((n+1)(1-alpha))`` (Lei et al., 2018). When ``k > n`` the
    calibration set is too small for the requested level and the interval is
    infinite (``q_ = inf``) rather than silently narrower. Under exchangeability the coverage is at least
    ``1 - alpha``; drift breaks exchangeability, so falling coverage is itself
    a useful alarm.
    """

    def __init__(self, estimator=None, alpha: float = 0.1, calibration_size: float = 0.25,
                 random_state: int | None = 0, shuffle: bool = False):
        self.estimator = estimator
        self.alpha = alpha
        self.calibration_size = calibration_size
        self.random_state = random_state
        self.shuffle = shuffle

    def fit(self, X, y):
        Xa, ya = np.asarray(X, float), np.asarray(y, float)
        n = len(ya)
        idx = np.arange(n)
        if self.shuffle:
            np.random.default_rng(self.random_state).shuffle(idx)
        ncal = max(1, int(round(self.calibration_size * n)))
        tr, cal = idx[: n - ncal], idx[n - ncal:]
        self.estimator_ = clone(self.estimator) if self.estimator is not None else Ridge()
        self.estimator_.fit(Xa[tr], ya[tr])
        res = np.sort(np.abs(ya[cal] - np.ravel(self.estimator_.predict(Xa[cal]))))
        k = int(np.ceil((ncal + 1) * (1 - self.alpha) - 1e-12))
        self.n_calibration_ = ncal
        self.q_ = float(res[k - 1]) if k <= ncal else float("inf")
        return self

    def predict(self, X):
        return self.estimator_.predict(np.asarray(X, float))

    def predict_interval(self, X):
        p = self.predict(X)
        return p, p - self.q_, p + self.q_


