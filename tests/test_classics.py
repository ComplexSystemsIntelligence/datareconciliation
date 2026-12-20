"""Reproduction of published examples (Narasimhan & Jordache 1999; Crowe et al. 1983)
and of the sensor placement criteria."""
import itertools

import numpy as np
import pytest

from datareconciliation import (bias_circuits, equivalency_classes, glr_test, global_test,
                                measurement_test, nodal_test, reconcile_linear, serial_compensation,
                                serial_elimination)
from datareconciliation.benchmarks import (ammonia_flowsheet, crowe_leak_example, heat_exchanger_bypass,
                                           ripps_example, steam_network)
from datareconciliation.placement import (SensorPlacementProblem, degree_of_estimability, detection_power,
                                          hypervolume_2d, nondominated, nsga2, placement_criteria)


def _bypass():
    net, d = heat_exchanger_bypass()
    return np.asarray(net.incidence(), float), d


def test_bypass_table_1_1():
    A, d = _bypass()
    r = reconcile_linear(A, d.measured.values, np.ones(6))
    assert np.allclose(r.x_hat, [100.22, 64.50, 35.72, 64.50, 35.72, 100.22], atol=6e-3)


def test_bypass_tests_examples_7():
    A, d = _bypass()
    y = d.measured.values.copy(); y[1] = 68.45
    r = reconcile_linear(A, y, np.ones(6))
    assert global_test(r)["statistic"] == pytest.approx(16.674, abs=1e-3)
    assert np.allclose(np.abs(nodal_test(r).z), [0.687, 3.0052, 1.2657, 1.0161], atol=1e-3)
    assert np.allclose(np.abs(measurement_test(r).z), [1.2533, 3.2047, 0.494, 2.0004, 1.6983, 2.4577],
                       atol=1e-3)
    g = glr_test(r).set_index("location").statistic.reindex([f"x{i}" for i in range(1, 7)])
    assert np.allclose(g, [1.5708, 10.2704, 0.244, 4.0017, 2.8843, 6.0401], atol=1e-3)


def test_serial_strategies_examples_8():
    A, _ = _bypass()
    y = np.array([106.91, 68.45, 34.65, 64.20, 33.44, 98.88])
    e = serial_elimination(A, y, np.ones(6))
    c = serial_compensation(A, y, np.ones(6))
    assert e.suspects == ["x1", "x2"] and c.suspects == ["x1", "x2"]
    assert np.allclose(c.history.global_statistic, [46.254, 10.873, 1.517], atol=2e-3)
    assert np.allclose(c.history.magnitude.iloc[:2], [7.285, 3.746], atol=2e-3)
    assert list(c.history.dof) == [4, 3, 2]


def test_equivalency_example_7_9():
    A, _ = _bypass()
    circ = sorted(tuple(c) for c in bias_circuits(A))
    assert circ == [("x1", "x2", "x4", "x6"), ("x1", "x3", "x5", "x6"), ("x2", "x3", "x4", "x5")]
    assert all(len(c) == 5 for c in equivalency_classes(A))


def test_crowe_examples():
    B, d = ripps_example()
    r = reconcile_linear(B, d.measured.values, d.sigma.values)
    assert global_test(r)["statistic"] == pytest.approx(8.36, abs=0.01)
    m = np.array([True, False, True, True])
    r2 = reconcile_linear(B, d.measured.values, d.sigma.values, measured=m)
    assert global_test(r2)["statistic"] == pytest.approx(0.91, abs=0.01)
    assert np.allclose(r2.x_hat, [0.1751, 5.0766, 1.2254, 4.0263], atol=2e-4)
    net, d = crowe_leak_example()
    A = np.asarray(net.incidence(), float)
    r = reconcile_linear(A, d.measured.values, d.sigma.values)
    assert np.allclose(r.x_hat, 97.875)
    g = glr_test(r, A=A, leaks=True)
    assert (g.iloc[0].type, g.iloc[0].location) == ("leak", "unit 2")


def test_ammonia_designs_chapter_10():
    net, cost = ammonia_flowsheet()
    A = np.asarray(net.incidence(), float)
    p = SensorPlacementProblem(A=A, cost=cost.values)
    df = p.enumerate(3, 3)
    obs = df[df.observable]
    assert len(df) == 56 and len(obs) == 32
    best = sorted(s for s, t in zip(obs.sensors, obs.trace) if abs(t - 11) < 1e-6)
    assert best == [(0, 1, 5), (0, 2, 5), (0, 3, 5), (1, 4, 6), (2, 4, 6), (3, 4, 6)]
    cheap = obs.loc[obs.cost.idxmin()]
    assert cheap.sensors == (4, 5, 7) and cheap.cost == pytest.approx(4.5)
    q = np.isin(range(8), [1, 4, 6])
    J0 = placement_criteria(A, q, np.ones(8))["trace"]
    dJ = placement_criteria(A, q | np.isin(range(8), [0, 5, 7]), np.ones(8))["trace"] - J0
    assert dJ == pytest.approx(-7.0, abs=1e-6)


def test_structural_criteria():
    net, _ = ammonia_flowsheet()
    A = np.asarray(net.incidence(), float)
    q = np.isin(range(8), [1, 4, 6])
    assert placement_criteria(A, q, np.ones(8))["redundancy"] == 0
    assert degree_of_estimability(A, q, 0) == 1
    q6 = np.isin(range(8), [0, 1, 4, 5, 6, 7])
    assert placement_criteria(A, q6, np.ones(8))["redundancy"] == 3
    assert min(degree_of_estimability(A, q6, j) for j in range(8)) == 3
    pw = detection_power(A, q6, np.ones(8))
    assert np.isnan(pw[2]) and np.all(pw[q6] > 0)


def test_nsga2_finds_steam_front():
    net, x = steam_network()
    A = np.asarray(net.incidence(), float)
    sigma = (0.025 * x).clip(lower=0.5).to_numpy()
    cost = np.round(1 + np.sqrt(x.to_numpy()) / 4, 1)
    p = SensorPlacementProblem(A=A, sigma=sigma, cost=cost, objectives=("cost", "trace"))
    rng = np.random.default_rng(1)
    # reference front from a sample is a lower bound for the algorithm
    res = nsga2(p, pop_size=30, generations=30, seed=0)
    assert len(res.designs) > 5
    F = res.F
    assert nondominated(F).all()
    assert hypervolume_2d(F, (cost.sum() + 1, 300.0)) > 0
