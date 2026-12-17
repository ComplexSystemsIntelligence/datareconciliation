"""Non-isothermal continuous stirred-tank reactor (A -> B, exothermic).

The classical textbook model (Seborg, Edgar, Mellichamp and Doyle, *Process
Dynamics and Control*; the same parameter set is widely used in the
control and estimation literature):

    dCA/dt = q/V (CAf - CA) - k0 exp(-E/(R T)) CA
    dT/dt  = q/V (Tf - T) + (-dH)/(rho Cp) k0 exp(-E/(R T)) CA + UA/(V rho Cp) (Tc - T)

Units: L, min, mol, K, J. The coolant temperature ``Tc`` is the manipulated
input; the feed concentration and temperature are disturbances.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from scipy.integrate import solve_ivp

__all__ = ["CSTR", "simulate_cstr"]


@dataclass
class CSTR:
    q: float = 100.0        # L/min
    V: float = 100.0        # L
    rho: float = 1000.0     # g/L
    Cp: float = 0.239       # J/(g K)
    dH: float = -5.0e4      # J/mol
    E_R: float = 8750.0     # K
    k0: float = 7.2e10      # 1/min
    UA: float = 5.0e4       # J/(min K)

    def rhs(self, t, x, CAf, Tf, Tc):
        CA, T = x
        r = self.k0 * np.exp(-self.E_R / T) * CA
        dCA = self.q / self.V * (CAf - CA) - r
        dT = (self.q / self.V * (Tf - T) + (-self.dH) / (self.rho * self.Cp) * r
              + self.UA / (self.V * self.rho * self.Cp) * (Tc - T))
        return [dCA, dT]

    def steady_state(self, CAf=1.0, Tf=350.0, Tc=300.0, x0=(0.5, 350.0)):
        from scipy.optimize import fsolve

        return fsolve(lambda x: self.rhs(0, x, CAf, Tf, Tc), x0)


def simulate_cstr(t_end: float = 60.0, dt: float = 0.1, Tc=None, CAf=None, Tf=None,
                  noise: dict | None = None, x0=None, seed: int | None = 0, model: CSTR | None = None
                  ) -> pd.DataFrame:
    """Simulate the CSTR with piecewise-constant inputs sampled every ``dt``.

    ``Tc``, ``CAf`` and ``Tf`` are callables of time or constants. ``noise`` maps
    column names to measurement standard deviations; noisy columns get the
    suffix ``_meas``.
    """
    m = model or CSTR()
    f = lambda v, d: (v if callable(v) else (lambda t, c=(d if v is None else v): c))
    Tc_f, CAf_f, Tf_f = f(Tc, 300.0), f(CAf, 1.0), f(Tf, 350.0)
    t = np.arange(0.0, t_end + 1e-9, dt)
    x = np.array(x0 if x0 is not None else m.steady_state(CAf_f(0), Tf_f(0), Tc_f(0)), float)
    rows = []
    for k, tk in enumerate(t):
        u = (CAf_f(tk), Tf_f(tk), Tc_f(tk))
        rows.append([tk, *x, *u])
        if k < len(t) - 1:
            sol = solve_ivp(m.rhs, (tk, tk + dt), x, args=u, rtol=1e-8, atol=1e-10)
            x = sol.y[:, -1]
    df = pd.DataFrame(rows, columns=["t", "CA", "T", "CAf", "Tf", "Tc"])
    rng = np.random.default_rng(seed)
    for col, sd in (noise or {}).items():
        df[f"{col}_meas"] = df[col] + rng.normal(0, sd, len(df))
    return df
