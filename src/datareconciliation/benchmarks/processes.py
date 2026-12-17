"""Further simulated processes used in the book.

* :func:`simulate_blending` -- a two-feed blending tank (mass and component
  balances); the feed flows drift and must be estimated recursively.
* :func:`simulate_polymer_grade` -- an illustrative melt flow index (MFI)
  process for soft sensor examples: MFI follows a log-linear law of the
  hydrogen-to-monomer ratio and the reactor temperature, with first-order
  mixing dynamics and sparse, delayed laboratory analyses. It is a teaching
  model in the spirit of published polyolefin MFI soft sensors, not a model
  of any particular plant.
* :func:`simulate_spectra` -- two synthetic spectroscopic instruments (a broad
  "MIR-like" and a sharp "Raman-like" one) measuring three-component mixtures.
* :func:`simulate_positioning` -- two indoor positioning tags mounted at a
  fixed distance on one forklift (the constraint behind the warehouse example).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

__all__ = ["simulate_blending", "simulate_polymer_grade", "simulate_spectra", "simulate_positioning"]


def simulate_blending(n: int = 600, dt: float = 1.0, area: float = 2.0, k_out: float = 0.8,
                      seed: int | None = 0, sd=(0.03, 0.02, 0.01, 0.004)) -> pd.DataFrame:
    """Tank with feeds F1 (concentration c1) and F2 (c2) and gravity outflow.

    Mass:      area dh/dt = F1 + F2 - k_out sqrt(h)
    Component: area h dc/dt = F1 (c1 - c) + F2 (c2 - c)

    Measured: level h, outflow Fout, product concentration c and feed flow F1.
    F2 is unmeasured and drifts (random walk with a step at the middle).
    """
    rng = np.random.default_rng(seed)
    c1, c2 = 0.8, 0.2
    F1 = 0.6 + 0.05 * np.sin(np.arange(n) * dt / 60.0)
    F2 = 0.5 + np.cumsum(rng.normal(0, 0.002, n))
    F2[n // 2:] += 0.15
    h = np.empty(n)
    c = np.empty(n)
    h[0] = ((F1[0] + F2[0]) / k_out) ** 2
    c[0] = (F1[0] * c1 + F2[0] * c2) / (F1[0] + F2[0])
    for k in range(n - 1):
        Fo = k_out * np.sqrt(h[k])
        h[k + 1] = h[k] + dt / area * (F1[k] + F2[k] - Fo)
        c[k + 1] = c[k] + dt / (area * h[k]) * (F1[k] * (c1 - c[k]) + F2[k] * (c2 - c[k]))
    Fout = k_out * np.sqrt(h)
    df = pd.DataFrame({"t": np.arange(n) * dt, "F1": F1, "F2": F2, "h": h, "Fout": Fout, "c": c})
    for col, s in zip(["h", "Fout", "c", "F1"], sd):
        df[f"{col}_meas"] = df[col] + rng.normal(0, s, n)
    df.attrs.update({"c1": c1, "c2": c2, "area": area, "k_out": k_out, "dt": dt})
    return df


def simulate_polymer_grade(n_hours: int = 2000, seed: int | None = 0, lab_every: int = 4,
                           lab_delay: int = 2, tau: float = 3.0, drift: float = 0.0,
                           drift_start: float = 0.5) -> pd.DataFrame:
    """Hourly data of an illustrative polyolefin reactor.

    ln MFI = a + b ln(H2/C3) + c (T - 343) + d (catalyst - 1), a = 9.0, b = 1.1

    Inputs (measured every hour, with noise): propylene flow (two independent
    meters, ``C3_meas`` on the feed line and ``C3b_meas`` at the reactor inlet),
    hydrogen flow, reactor temperature, catalyst feed and the bleed flow. The
    flows satisfy ``C3 = C3b`` and ``C3b + H2 = bleed`` (simplified balance), so
    they can be reconciled and a faulty meter can be identified.
    The laboratory MFI is available every ``lab_every`` hours, ``lab_delay``
    hours after sampling. ``drift`` adds a slow, *unmeasured* change of ln MFI
    (for example a change of catalyst batch or a slow poisoning) that starts at
    the fraction ``drift_start`` of the horizon: concept drift.
    """
    rng = np.random.default_rng(seed)
    t = np.arange(n_hours)
    grades = np.repeat(rng.choice([0.9, 1.6, 2.4], size=n_hours // 200 + 1), 200)[:n_hours]
    C3 = 20.0 + rng.normal(0, 0.3, n_hours).cumsum() * 0.05 + 1.0 * np.sin(t / 50)
    H2 = grades * C3 * 1e-3 * (1 + 0.03 * rng.standard_normal(n_hours))
    T = 343.0 + 1.5 * np.sin(t / 37.0) + rng.normal(0, 0.2, n_hours)
    cat = 1.0 + 0.05 * np.sin(t / 120.0)
    hidden = np.zeros(n_hours)
    if drift:
        start = int(drift_start * n_hours)
        hidden[start:] = drift * np.linspace(0, 1, n_hours - start)
    a, b, c, d = 9.0, 1.1, 0.025, 0.8
    ln_mfi_inst = a + b * np.log(H2 / C3) + c * (T - 343.0) + d * (cat - 1.0) + hidden
    ln_mfi = np.empty(n_hours)
    ln_mfi[0] = ln_mfi_inst[0]
    for k in range(1, n_hours):
        ln_mfi[k] = ln_mfi[k - 1] + (ln_mfi_inst[k] - ln_mfi[k - 1]) / tau
    mfi = np.exp(ln_mfi)
    bleed = C3 + H2  # total feed leaves with the bleed (simplified balance)
    df = pd.DataFrame({"C3": C3, "H2": H2, "T": T, "catalyst": cat, "bleed": bleed, "MFI": mfi},
                      index=pd.Index(t, name="hour"))
    meas_sd = {"C3": 0.25, "H2": 0.0012, "T": 0.3, "catalyst": 0.02, "bleed": 0.25}
    for col, s in meas_sd.items():
        df[f"{col}_meas"] = df[col] + rng.normal(0, s, n_hours)
    # a second, independent propylene meter at the reactor inlet (redundant with C3_meas)
    df["C3b_meas"] = df["C3"] + rng.normal(0, 0.3, n_hours)
    meas_sd["C3b"] = 0.3
    lab = np.full(n_hours, np.nan)
    idx = np.arange(0, n_hours, lab_every)
    lab[idx] = mfi[idx] * np.exp(rng.normal(0, 0.03, len(idx)))
    df["MFI_lab"] = lab
    df["lab_available_at"] = np.where(np.isfinite(lab), t + lab_delay, np.nan)
    df.attrs["meas_sd"] = meas_sd
    return df


def simulate_spectra(n: int = 300, seed: int | None = 0, noise=(0.01, 0.02)) -> dict:
    """Three-component mixtures seen by two instruments.

    Returns ``{"wl_a", "X_a", "wl_b", "X_b", "C", "y"}`` where ``y`` is the
    concentration of component 1 and the instruments have different, partly
    complementary sensitivity: instrument A has broad, overlapping bands;
    instrument B sharp bands but a strong baseline and more noise.
    """
    rng = np.random.default_rng(seed)
    C = rng.dirichlet([2, 2, 2], size=n)
    wl_a = np.linspace(800, 1800, 200)
    wl_b = np.linspace(200, 1800, 300)
    g = lambda w, m, s: np.exp(-0.5 * ((w - m) / s) ** 2)
    Sa = np.vstack([g(wl_a, 1100, 90) + 0.4 * g(wl_a, 1500, 80),
                    g(wl_a, 1180, 100) + 0.5 * g(wl_a, 1450, 90),
                    g(wl_a, 1300, 120)])
    Sb = np.vstack([g(wl_b, 600, 8) + 0.3 * g(wl_b, 1000, 10),
                    g(wl_b, 640, 9) + 0.6 * g(wl_b, 1600, 12),
                    g(wl_b, 1200, 15)])
    base = rng.normal(0, 0.2, (n, 1)) * np.linspace(0, 1, len(wl_b))
    Xa = C @ Sa * (1 + rng.normal(0, 0.05, (n, 1))) + rng.normal(0, noise[0], (n, len(wl_a)))
    Xb = C @ Sb + base + rng.normal(0, noise[1], (n, len(wl_b)))
    return {"wl_a": wl_a, "X_a": Xa, "wl_b": wl_b, "X_b": Xb, "C": C, "y": C[:, 0]}


def simulate_positioning(n: int = 400, distance: float = 1.2, sd: float = 0.15, seed: int | None = 0,
                         outlier_zone=(4.0, 6.0), outlier_bias: float = 0.6) -> pd.DataFrame:
    """Two tags on a forklift moving along a track, measured with noise.

    The tags are mounted ``distance`` metres apart along the direction of
    travel, so ``x2 - x1 = distance * cos(heading)`` and
    ``y2 - y1 = distance * sin(heading)``. Inside ``outlier_zone`` (x coordinate
    of the truck) the second tag has a layout-related bias, e.g. a metal rack.
    """
    rng = np.random.default_rng(seed)
    s = np.linspace(0, 20, n)
    x = s
    y = 2.0 * np.sin(s / 4.0)
    heading = np.arctan2(np.gradient(y), np.gradient(x))
    x2, y2 = x + distance * np.cos(heading), y + distance * np.sin(heading)
    df = pd.DataFrame({"x1": x, "y1": y, "x2": x2, "y2": y2, "heading": heading})
    for c in ["x1", "y1", "x2", "y2"]:
        df[f"{c}_meas"] = df[c] + rng.normal(0, sd, n)
    zone = (x > outlier_zone[0]) & (x < outlier_zone[1])
    df.loc[zone, "y2_meas"] += outlier_bias
    df["in_zone"] = zone
    df.attrs.update({"distance": distance, "sd": sd})
    return df
