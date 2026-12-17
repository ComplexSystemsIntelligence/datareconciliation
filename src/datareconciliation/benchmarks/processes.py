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

__all__ = ["simulate_blending", "simulate_positioning"]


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
