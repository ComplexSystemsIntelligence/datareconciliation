import numpy as np
import pandas as pd
import pytest

import datareconciliation as dr
from datareconciliation.benchmarks import (make_measurements, mixer_splitter, recycle_plant, simulate_blending,
                                           simulate_cstr, simulate_polymer_grade, simulate_positioning,
                                           simulate_spectra, utility_network)


def test_incidence_and_consistency():
    net, x = mixer_splitter()
    A = net.incidence()
    assert A.shape == (3, 6)
    assert net.is_consistent(x.to_numpy())


def test_full_measurement_closed_form():
    net, x = mixer_splitter()
    y = make_measurements(x, 1.0, seed=3).iloc[0].to_numpy()
    res = dr.reconcile_linear(net.incidence(), y, np.ones(6))
    A = net.incidence()
    # closed form for full measurement: x = y - A^T (A A^T)^-1 A y  (equal variances)
    ref = y - A.T @ np.linalg.solve(A @ A.T, A @ y)
    assert np.allclose(res.x_hat, ref)
    assert res.dof == 3
    assert np.all(res.std_hat <= 1 + 1e-12)


def test_unmeasured_observability():
    net, x = recycle_plant()
    y = x.copy()
    y[["F3", "F6"]] = np.nan
    res = dr.reconcile(net, y.to_dict(), sigma=1.0)
    assert res.observable.all()
    assert np.allclose(res.x_hat, x.to_numpy())
    # remove two measurements on the same unit -> unobservable pair
    y2 = x.copy()
    y2[["F2", "F3"]] = np.nan
    y2[["F5", "F6", "F7"]] = np.nan
    res2 = dr.reconcile(net, y2.to_dict(), sigma=1.0)
    assert not res2.observable.all()


def test_global_test_size():
    net, x = utility_network()
    A = net.incidence()
    s = 0.02 * x.to_numpy()
    rng = np.random.default_rng(0)
    rej = 0
    for _ in range(800):
        y = x.to_numpy() + rng.normal(0, s)
        rej += dr.reconcile_linear(A, y, s).global_test(0.05)[2]
    assert 0.03 < rej / 800 < 0.075


def test_serial_elimination_finds_bias():
    net, x = utility_network()
    A = net.incidence()
    s = 0.02 * x.to_numpy()
    y = make_measurements(x, s, seed=11, bias={"S6": 12 * s[5]}).iloc[0].to_numpy()
    rep = dr.serial_elimination(A, y, s, names=net.stream_names)
    assert rep.suspects[:1] == ["S6"]
    glr = dr.glr_test(rep.result)  # after removal nothing is suspect
    assert not glr["suspect"].any()


def test_glr_leak():
    net, x = mixer_splitter()
    A = net.incidence()
    xt = x.to_numpy().copy()
    xt[3] -= 10  # 10 units leave the heater
    y = xt + np.random.default_rng(1).normal(0, 0.5, 6)
    res = dr.reconcile_linear(A, y, 0.5 * np.ones(6), names=net.stream_names)
    g = dr.glr_test(res, A=A, leaks=True)
    top = g.iloc[0]
    assert top["suspect"]


def test_robust_downweights_outlier():
    net, x = utility_network()
    A = net.incidence()
    s = 0.02 * x.to_numpy()
    y = make_measurements(x, s, seed=2, bias={"S12": 15 * s[11]}).iloc[0].to_numpy()
    res = dr.reconcile_robust(A, y, s, estimator="cauchy", names=net.stream_names)
    w = res.info["weights"]
    assert np.argmin(w) == 11


def test_nonlinear_matches_linear_and_bilinear():
    net, x = mixer_splitter()
    A = net.incidence()
    y = make_measurements(x, 1.0, seed=4).iloc[0].to_numpy()
    lin = dr.reconcile_linear(A, y, np.ones(6))
    nl = dr.reconcile_nonlinear(lambda z: A @ z, y, np.ones(6), y)
    assert np.allclose(nl.x_hat, lin.x_hat, atol=1e-5)
    sl = dr.successive_linearization(lambda z: A @ z, y, np.ones(6), y)
    assert np.allclose(sl.x_hat, lin.x_hat, atol=1e-8)

    # bilinear: mixer with compositions F1 w1 + F2 w2 = F3 w3
    def f(z):
        F1, F2, F3, w1, w2, w3 = z
        return np.array([F1 + F2 - F3, F1 * w1 + F2 * w2 - F3 * w3])
    truth = np.array([60, 40, 100, 0.5, 0.2, 0.38])
    y = truth + np.array([1.0, -0.8, 0.5, 0.01, -0.005, 0.004])
    sd = np.array([1, 1, 1, 0.01, 0.01, 0.01])
    r = dr.reconcile_nonlinear(f, y, sd, y)
    assert np.max(np.abs(f(r.x_hat))) < 1e-8
    r2 = dr.successive_linearization(f, y, sd, y)
    assert np.allclose(r.x_hat, r2.x_hat, atol=1e-5)


def test_kalman_constraint_and_inputs():
    df = simulate_blending(n=300)
    a = df.attrs
    assert (df["h"] > 0).all()
    F = np.eye(1)
    kf = dr.KalmanFilter(F=np.eye(2), H=np.eye(2), Q=np.eye(2) * 1e-4, R=np.eye(2) * 0.01,
                         D=np.array([[1.0, -1.0]]), d=np.zeros(1), x=np.zeros(2))
    out = kf.run(np.column_stack([np.ones(50), np.ones(50) * 1.2]))
    assert np.allclose(out["x1"], out["x2"])
    Fa, Ha, Qa, Ra = dr.augment_input_model(F, np.ones((1, 2)), np.eye(1), np.eye(1) * 1e-4, np.eye(2) * 0.01,
                                            1e-3, input_measured=[True, False])
    assert Fa.shape == (3, 3) and Ha.shape == (2, 3)
    del a


def test_steady_state_detection():
    rng = np.random.default_rng(0)
    x = np.r_[np.zeros(200), np.linspace(0, 5, 100), 5 * np.ones(200)] + rng.normal(0, 0.1, 500)
    ok = dr.steady_state_mask(x)
    assert ok[150:200].mean() > 0.8
    assert ok[230:300].mean() < 0.2


def test_sensor_design():
    net, x = mixer_splitter()
    A = net.incidence()
    df = dr.enumerate_sensor_sets(A, np.ones(6), min_size=3, max_size=6)
    front = dr.pareto_front(df)
    assert front["cost"].is_monotonic_increasing
    assert front["mean_sd_key"].is_monotonic_decreasing
    g = dr.greedy_placement(A, np.ones(6))
    assert g.iloc[-1]["observable"]


def test_pca_monitor_and_charts():
    rng = np.random.default_rng(0)
    L = rng.normal(size=(2, 6))
    X = rng.normal(size=(500, 2)) @ L + 0.1 * rng.normal(size=(500, 6))
    m = dr.PCAMonitor(2, alpha=0.01).fit(X)
    st = m.statistics(X)
    assert st["alarm"].mean() < 0.05
    Xf = X[:50].copy()
    Xf[:, 3] += 3
    assert m.statistics(Xf)["alarm"].mean() > 0.8
    assert dr.population_stability_index(X[:, 0], X[:, 0]) < 0.01
    assert dr.cusum(np.r_[np.zeros(50), np.ones(50)], sigma=0.5)["alarm"].iloc[-1]


def test_reconciling_transformer_matches_reconcile():
    net, x = mixer_splitter()
    A = net.incidence()
    Y = make_measurements(x, 1.0, n=20, seed=5)
    t = dr.ReconcilingTransformer(A, np.ones(6)).fit(Y)
    Z = t.transform(Y)
    ref = dr.reconcile_linear(A, Y.iloc[7].to_numpy(), np.ones(6)).x_hat
    assert np.allclose(Z.iloc[7].to_numpy(), ref)
    t2 = dr.ReconcilingTransformer(A, np.ones(6), add_statistics=True).fit(Y)
    assert t2.transform(Y).shape == (20, 6 + 1 + 6)


def test_hybrid_and_conformal():
    rng = np.random.default_rng(0)
    X = rng.uniform(0, 1, (400, 2))
    y = 3 * X[:, 0] + np.sin(4 * X[:, 1]) + rng.normal(0, 0.05, 400)
    from sklearn.ensemble import RandomForestRegressor

    h = dr.HybridRegressor(lambda Z: 3 * np.asarray(Z)[:, 0], RandomForestRegressor(50, random_state=0))
    h.fit(X[:300], y[:300])
    assert dr.regression_report(y[300:], h.predict(X[300:]))["R2"] > 0.95
    c = dr.ConformalRegressor(RandomForestRegressor(50, random_state=0), alpha=0.1).fit(X[:300], y[:300])
    p, lo, hi = c.predict_interval(X[300:])
    assert dr.regression_report(y[300:], p, lo, hi)["coverage"] > 0.8


def test_hierarchy_equals_mint():
    h = dr.Hierarchy({"Total": ["A", "B"], "A": ["A1", "A2"], "B": ["B1", "B2"]})
    S = h.summing_matrix()
    rng = np.random.default_rng(0)
    yhat = S @ rng.uniform(1, 2, 4) + rng.normal(0, 0.1, 7)
    W = np.diag(rng.uniform(0.01, 0.05, 7))
    Wi = np.linalg.inv(W)
    mint = S @ np.linalg.solve(S.T @ Wi @ S, S.T @ Wi @ yhat)
    rec = dr.reconcile_hierarchy(h, yhat, W)
    assert np.allclose(rec, mint)
    assert h.coherence_error(rec)[0] < 1e-10


def test_fusion_runs():
    from datareconciliation.fusion import HighLevelFusion, LowLevelFusion, MidLevelFusion

    d = simulate_spectra(n=150)
    X = np.hstack([d["X_a"], d["X_b"]])
    blocks = [d["X_a"].shape[1], d["X_b"].shape[1]]
    for m in (LowLevelFusion(blocks), MidLevelFusion(blocks, 5), HighLevelFusion(blocks)):
        m.fit(X[:100], d["y"][:100])
        assert dr.regression_report(d["y"][100:], m.predict(X[100:]))["R2"] > 0.5


def test_simulators():
    c = simulate_cstr(t_end=5, noise={"T": 0.5})
    assert {"CA", "T", "T_meas"} <= set(c.columns)
    p = simulate_polymer_grade(400)
    assert p["MFI_lab"].notna().sum() == 100
    q = simulate_positioning(100)
    assert np.allclose(np.hypot(q.x2 - q.x1, q.y2 - q.y1), 1.2)


def test_registry_and_policy(tmp_path):
    from sklearn.linear_model import LinearRegression

    from datareconciliation.lifecycle import ModelCard, ModelRegistry, RetrainPolicy

    reg = ModelRegistry(tmp_path)
    m = LinearRegression().fit([[0], [1]], [0, 1])
    card = ModelCard("mfi", 0, "MFI", ["x"], "abc", ("0", "1"), {"rmse": 0.1}, {"sigma": [1]})
    v1 = reg.register(m, card).version
    v2 = reg.register(m, ModelCard("mfi", 0, "MFI", ["x"], "abd", ("0", "1"), {"rmse": 0.09}, {})).version
    reg.promote("mfi", v1, "production")
    reg.promote("mfi", v2, "production")
    v = reg.versions("mfi").set_index("version")
    assert v.loc[v1, "stage"] == "archived" and v.loc[v2, "stage"] == "production"
    d = RetrainPolicy().evaluate(0.5, np.full(10, 0.3), 0.1)
    assert d.action == "check_instruments" and "postponed" in d.reasons[-1]
    assert RetrainPolicy().evaluate(0.0, np.zeros(10), 0.1).action == "none"


def test_report():
    net, x = mixer_splitter()
    res = dr.reconcile(net, x.to_dict(), sigma=1.0)
    rep = dr.uncertainty_report(res)
    assert (rep["U rec."] <= rep["U meas."] + 1e-12).all()
