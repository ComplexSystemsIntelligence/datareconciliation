import numpy as np
import pandas as pd
from sklearn.cross_decomposition import PLSRegression
from sklearn.linear_model import LinearRegression

import datareconciliation.softsensors as ss
from datareconciliation.benchmarks import simulate_polymer


def _linear_data(n=400, seed=0, drift=False):
    rng = np.random.default_rng(seed)
    X = rng.standard_normal((n, 4))
    b = np.array([1.0, -2.0, 0.5, 0.0])
    y = X @ b + 0.05 * rng.standard_normal(n)
    if drift:
        y[n // 2:] += X[n // 2:, 0] * 1.5
    return X, y


def test_lagged_and_lagfeatures():
    X = pd.DataFrame({"a": np.arange(6.0), "b": np.arange(6.0) * 10})
    L = ss.lagged(X, {"a": [0, 2], "b": [1]})
    assert list(L.columns) == ["a[t]", "a[t-2]", "b[t-1]"]
    assert len(L) == 4 and L.iloc[0].tolist() == [2.0, 0.0, 10.0]
    T = ss.LagFeatures(2).fit(X).transform(X)
    assert T.shape == (6, 6)


def test_delay_estimate():
    rng = np.random.default_rng(1)
    x = rng.standard_normal(500)
    y = np.roll(x, 7) + 0.1 * rng.standard_normal(500)
    k, r = ss.cross_correlation_delay(x, y, 20)
    assert k == 7


def test_kernel_pls_matches_sklearn():
    X, y = _linear_data()
    Xc, yc = X - X.mean(0), y - y.mean()
    b = ss.kernel_pls(Xc.T @ Xc, Xc.T @ yc, 2)
    pls = PLSRegression(2, scale=False).fit(X, y)
    assert np.allclose(Xc @ b, pls.predict(X).ravel() - y.mean(), atol=1e-8)


def test_recursive_pls_tracks_drift():
    X, y = _linear_data(800, drift=True)
    m = ss.RecursivePLS(4, forgetting=0.98).fit(X[:300], y[:300])
    for i in range(300, 700):
        m.update(X[i:i + 1], y[i:i + 1])
    e = m.predict(X[700:]) - y[700:]
    assert np.sqrt(np.mean(e ** 2)) < 0.2


def test_moving_window_and_jit():
    X, y = _linear_data(600, drift=True)
    mw = ss.MovingWindowRegressor(LinearRegression(), window=100).fit(X[:300], y[:300])
    mw.update(X[300:500], y[300:500])
    assert np.sqrt(np.mean((mw.predict(X[500:]) - y[500:]) ** 2)) < 0.2
    jit = ss.JustInTimeRegressor(k=80).fit(X[:300], y[:300])
    assert np.sqrt(np.mean((jit.predict(X[:50]) - y[:50]) ** 2)) < 0.2


def test_hybrids():
    rng = np.random.default_rng(2)
    X = rng.uniform(1, 2, (300, 1))
    theta = 0.5 + 0.3 * X[:, 0]
    y = X[:, 0] * theta
    ser = ss.SerialHybrid(structure=lambda X, th: X[:, 0] * th, inverse=lambda X, y: y / X[:, 0],
                          estimator=LinearRegression()).fit(X, y)
    Xn = np.array([[3.0]])
    assert np.isclose(ser.predict(Xn)[0], 3.0 * 1.4)
    par = ss.ParallelHybrid(first_principles=lambda X: X[:, 0], estimator=LinearRegression()).fit(X, y + X[:, 0])
    assert np.allclose(par.predict(X), y + X[:, 0], atol=0.2)


def test_validation_splits_and_metrics():
    folds = list(ss.BlockedSplit(4, gap=5).split(np.zeros(100)))
    tr, te = folds[1]
    assert te.min() == 25 and not set(range(20, 35)).intersection(tr)
    fw = list(ss.ForwardSplit(3, gap=2).split(np.zeros(100)))
    assert all(tr.max() < te.min() - 1 for tr, te in fw)
    m = ss.regression_metrics([1, 2, 3], [1, 2, 4])
    assert np.isclose(m["max"], 1.0)


def test_applicability_and_propagation():
    X, y = _linear_data()
    ad = ss.ApplicabilityDomain(0.9, alpha=0.01).fit(X)
    assert ad.coverage(X) > 0.95
    assert not ad.inside(np.array([[8.0, -8, 8, 8]]))[0]
    lin = LinearRegression().fit(X, y)
    u = ss.propagate(lin.predict, X[0], np.eye(4) * 0.01, n_mc=4000)
    assert np.isclose(u["u_lin"], 0.1 * np.linalg.norm(lin.coef_), rtol=1e-4)
    assert abs(u["u_mc"] / u["u_lin"] - 1) < 0.05


def test_historian_runtime_and_shadow():
    X, y = _linear_data(60)
    lin = LinearRegression().fit(X, y)
    h = ss.Historian.from_frame(pd.DataFrame(X, columns=list("abcd")))
    from datareconciliation.lifecycle import SoftSensorService
    svc = SoftSensorService(lin, pd.DataFrame(X, columns=list("abcd")), 0.05)
    rt = ss.SoftSensorRuntime(svc, h, list("abcd"))
    h.advance(29)
    assert len(rt.poll()) == 30
    h.advance(59)
    assert len(rt.poll()) == 30
    assert np.allclose(h.read(["softsensor"])["softsensor"].to_numpy(), lin.predict(X))
    sh = ss.ShadowDeployment(lin, LinearRegression().fit(X[:, :2], y))
    sh.challenger = type("C", (), {"predict": lambda self, Z: Z[:, :2] @ np.ones(2)})()
    sh.predict(X, y)
    assert sh.verdict()["promote"] is False


def test_polymer_benchmark():
    df = simulate_polymer(days=6, seed=1)
    assert np.allclose(df["P"], df["E"] - df["V"])
    assert df["lnMI_lab"].notna().sum() == 36
