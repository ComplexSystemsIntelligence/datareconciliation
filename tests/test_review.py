"""Edge cases from the external review of version 0.3 (December 2026)."""
import numpy as np
import pandas as pd
import pytest

from datareconciliation import (ConformalRegressor, ReconciliationError, ReconcilingTransformer, global_test,
                                reconcile_linear)


# ------------------------------------------------------------------ references
def test_book_mixer_reference():
    """Section 1.2: the reference numbers of the reviewer, to four decimals."""
    res = reconcile_linear([[1, 1, -1]], [61.2, 39.1, 103.0], [1.0, 1.0, 1.5])
    assert np.allclose(res.x_hat, [61.8353, 39.7353, 101.5706], atol=5e-5)
    assert np.allclose(res.std_hat, [0.8745, 0.8745, 1.0290], atol=5e-5)
    g = global_test(res)
    assert np.isclose(g["statistic"], 1.7153, atol=5e-5) and res.info["max_violation"] < 1e-10


# ------------------------------------------------------------------ P0: linear solver
def test_contradictory_constraints_rejected():
    with pytest.raises(ReconciliationError, match="inconsistent"):
        reconcile_linear([[1.0], [1.0]], [0.0], [1.0], b=[0.0, -2.0])


def test_repeated_consistent_constraint_allowed():
    r1 = reconcile_linear([[1, -1]], [4.0, 2.0], [1.0, 1.0])
    r2 = reconcile_linear([[1, -1], [1, -1]], [4.0, 2.0], [1.0, 1.0])
    assert np.allclose(r1.x_hat, r2.x_hat) and r2.dof == 1


@pytest.mark.parametrize("sigma", [np.array([[1.0, 2.0], [2.0, 1.0]]), np.array([1.0, -1.0]),
                                   np.array([1.0, np.nan]), np.array([[1.0, 0.2], [0.0, 1.0]])])
def test_invalid_covariance_rejected(sigma):
    with pytest.raises(ReconciliationError):
        reconcile_linear([[1, -1]], [4.0, 2.0], sigma)


def test_infeasible_bounds_raise():
    with pytest.raises(ReconciliationError, match="bounded reconciliation failed"):
        reconcile_linear([[1, 1]], [0.5, 0.5], [1.0, 1.0], c=[-1.0], bounds=([0, 0], [10, 10]))


def test_bounds_with_model_errors_not_supported():
    with pytest.raises(NotImplementedError):
        reconcile_linear([[1.0]], [10.0], [1.0], model_cov=[2.0], bounds=([0.0], [5.0]))


def test_unmeasured_with_model_errors_not_supported():
    with pytest.raises(NotImplementedError):
        reconcile_linear([[1.0, -1.0]], [10.0, np.nan], [1.0, 1.0], model_cov=[2.0])


def test_dof_with_model_errors_is_rank_of_V():
    res = reconcile_linear([[1, -1], [1, -1]], [4.0, 2.0], [1.0, 1.0], model_cov=[1.0, 1.0])
    assert res.dof == 2


def test_unit_invariance():
    A = np.array([[1.0, 1.0, -1.0]])
    y = np.array([61.2, 39.1, 103.0])
    s = np.array([1.0, 1.0, 1.5])
    r1 = reconcile_linear(A, y, s)
    r2 = reconcile_linear(A, y / 1000, s / 1000)
    assert np.allclose(r1.x_hat / 1000, r2.x_hat)
    assert np.isclose(global_test(r1)["statistic"], global_test(r2)["statistic"])


def test_zero_variance_fixed_value():
    res = reconcile_linear([[1, -1]], [5.0, 3.0], [0.0, 1.0])
    assert np.allclose(res.x_hat, [5.0, 5.0])


# ------------------------------------------------------------------ P0/P1: learning and operation
def test_reconciling_transformer_selects_by_name():
    X = pd.DataFrame({"a": [4.0], "b": [2.0], "other": [100.0]})
    tr = ReconcilingTransformer(np.array([[1.0, -1.0]]), [1.0, 1.0], columns=["a", "b"]).fit(X)
    out1 = np.asarray(tr.transform(X))
    out2 = np.asarray(tr.transform(X[["other", "b", "a"]]))
    assert np.allclose(out1, out2)
    assert np.allclose(out1[0], [3.0, 3.0, 100.0])
    with pytest.raises(ValueError):
        tr.transform(X[["b", "other"]])


def test_conformal_uses_finite_sample_quantile():
    from sklearn.base import BaseEstimator

    class Ident(BaseEstimator):
        def fit(self, X, y):
            return self

        def predict(self, X):
            return np.zeros(len(X))
    X = np.zeros((10, 1))
    y = np.array([0, 0, 0, 0, 0, 1, 2, 3, 4, 5], float)   # last five are calibration errors 1..5
    cp = ConformalRegressor(Ident(), alpha=0.1, calibration_size=0.5, shuffle=False).fit(X, y)
    assert np.isinf(cp.q_)                                   # ceil(6*0.9) = 6 > 5
    cp = ConformalRegressor(Ident(), alpha=0.2, calibration_size=0.5, shuffle=False).fit(X, y)
    assert cp.q_ == 5.0                                      # ceil(6*0.8) = 5


def test_shadow_verdict_empty():
    from datareconciliation.softsensors import ShadowDeployment
    v = ShadowDeployment(None, None).verdict()
    assert v["n"] == 0 and v["promote"] is False


def test_late_laboratory_value_is_attached():
    from sklearn.linear_model import LinearRegression

    from datareconciliation.lifecycle import SoftSensorService
    from datareconciliation.softsensors import Historian, SoftSensorRuntime
    X = pd.DataFrame({"u": np.arange(10.0)})
    model = LinearRegression().fit(X.to_numpy(), 2 * X["u"].to_numpy())
    h = Historian.from_frame(X)
    rt = SoftSensorRuntime(SoftSensorService(model, X, 0.1), h, ["u"], lab_tag="lab")
    h.advance(4)
    rt.poll()
    h.write(1, {"lab": 2.5})                                # result for sample 1 arrives late
    h.advance(9)
    rt.poll()
    log = rt.service.frame()
    assert log.loc[log.index[1], "lab"] == 2.5 and log["lab"].notna().sum() == 1
    h.advance(9)
    rt.poll()                                              # no double counting
    assert rt.service.frame()["lab"].notna().sum() == 1
