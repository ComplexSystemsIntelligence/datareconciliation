"""A continuous polymerisation reactor with grade changes (melt index case).

A synthetic process with known truth, built on the structure that McAuley and
MacGregor (1991) used for the on-line inference of the melt index of an
industrial gas-phase polyethylene reactor:

* the *instantaneous* melt index of the polymer made at time t depends on the
  hydrogen-to-ethylene ratio ``r`` and the temperature ``T`` of the reactor,

      ln MI_i = a0 + a1 ln r + a2 (1/T - 1/T0);

* the polymer in the bed is a well-mixed blend of everything made over the
  last few residence times, and the logarithm of the melt index mixes
  linearly (a log-mixing rule),

      tau d ln MI / dt = ln MI_i - ln MI,     tau = W / P,

  with bed mass ``W`` and product discharge rate ``P``.

The plant is operated in grades (set points of ``r`` and ``T``) changed every
few days. The ethylene feed, the vent and the product discharge are metered;
the discharge meter is poor, but the mass balance ``E = P + V`` lets
reconciliation recover the discharge from the two good meters. The melt index
is measured in the laboratory every four hours. Coefficients are
illustrative, not those of a specific plant.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

__all__ = ["PolymerReactor", "simulate_polymer"]


@dataclass
class PolymerReactor:
    a0: float = 2.2
    a1: float = 1.15
    a2: float = -9000.0      # K
    T0: float = 358.0        # K
    W: float = 60.0          # t, bed mass
    grades: tuple = ((0.10, 356.0), (0.22, 358.0), (0.06, 354.0), (0.35, 360.0), (0.15, 357.0))

    def ln_mi_inst(self, r, T):
        return self.a0 + self.a1 * np.log(r) + self.a2 * (1.0 / T - 1.0 / self.T0)


def simulate_polymer(days: float = 40.0, dt: float = 0.1, grade_days: float = 3.0, lab_every: float = 4.0,
                     sigma: dict | None = None, lab_sigma: float = 0.04, seed: int | None = 0,
                     reactor: PolymerReactor | None = None, grade_order=None, shift=None) -> pd.DataFrame:
    """Simulate the reactor; time in hours, flows in t/h.

    Columns: true ``r``, ``T``, ``E``, ``V``, ``P``, ``tau``, ``lnMI_i``,
    ``lnMI``; measured ``r_meas``, ``T_meas``, ``E_meas``, ``V_meas``,
    ``P_meas``; laboratory ``lnMI_lab`` (NaN between samples) and the
    ``grade`` index. ``shift`` is an optional function of time (h) added to
    ``ln MI_i``: a change of the catalyst or of an impurity level that the
    online measurements do not see (concept drift).
    """
    m = reactor or PolymerReactor()
    rng = np.random.default_rng(seed)
    sd = {"r": 0.004, "T": 0.3, "E": 0.15, "V": 0.03, "P": 1.2}
    sd.update(sigma or {})
    t = np.arange(0.0, days * 24 + 1e-9, dt)
    n = len(t)
    order = list(grade_order) if grade_order is not None else None
    g = np.zeros(n, int)
    n_grades = int(np.ceil(t[-1] / (grade_days * 24))) + 1
    seq = order or [int(i % len(m.grades)) for i in range(n_grades)]
    for i, tk in enumerate(t):
        g[i] = seq[min(int(tk // (grade_days * 24)), len(seq) - 1)]
    r_sp = np.array([m.grades[k][0] for k in g])
    # within a grade the temperature set point is moved slowly (production-rate control)
    T_sp = np.array([m.grades[k][1] for k in g]) + 1.5 * np.sin(2 * np.pi * t / 41.0)
    # first-order approach to the set points (gas-phase composition and temperature control)
    r = np.empty(n)
    T = np.empty(n)
    r[0], T[0] = r_sp[0], T_sp[0]
    for k in range(1, n):
        r[k] = r[k - 1] + dt / 1.5 * (r_sp[k] - r[k - 1]) + 0.002 * np.sqrt(dt) * rng.standard_normal()
        T[k] = T[k - 1] + dt / 0.8 * (T_sp[k] - T[k - 1]) + 0.05 * np.sqrt(dt) * rng.standard_normal()
    r = np.clip(r, 0.02, None)
    # production rate varies with the load; vent is small
    E = 20.0 + 2.0 * np.sin(2 * np.pi * t / (24 * 5.3)) + np.cumsum(0.02 * np.sqrt(dt) * rng.standard_normal(n))
    V = 0.6 + 0.1 * np.sin(2 * np.pi * t / 17.0)
    P = E - V
    tau = m.W / P
    lni = m.ln_mi_inst(r, T)
    if shift is not None:
        lni = lni + np.asarray(shift(t), float)
    lnmi = np.empty(n)
    lnmi[0] = lni[0]
    for k in range(1, n):
        a = np.exp(-dt / tau[k])
        lnmi[k] = a * lnmi[k - 1] + (1 - a) * lni[k]
    df = pd.DataFrame({"t": t, "grade": g, "r": r, "T": T, "E": E, "V": V, "P": P, "tau": tau,
                       "lnMI_i": lni, "lnMI": lnmi})
    for c in ["r", "T", "E", "V", "P"]:
        df[f"{c}_meas"] = df[c] + rng.normal(0, sd[c], n)
    lab = np.full(n, np.nan)
    every = int(round(lab_every / dt))
    idx = np.arange(every, n, every)
    lab[idx] = lnmi[idx] + rng.normal(0, lab_sigma, len(idx))
    df["lnMI_lab"] = lab
    return df.set_index("t")
