"""Counter-current heat exchanger: thermal oil cooled by water (chapters 5 and 10).

Energy balance and rate equation Q = UA * LMTD; the oil heat capacity grows with
temperature, cp = 1.80 + 0.0036 T kJ/(kg K) (an illustrative correlation).
"""
import numpy as np

__all__ = ["CW", "h_oil", "lmtd", "exchanger", "steady_state"]

from ..thermo import enthalpy_poly

CW = 4.18                                    # kJ/(kg K), water


def h_oil(T):
    return enthalpy_poly(T, 1.80, 0.0036)    # kJ/kg


def lmtd(thi, tho, tci, tco):
    d1, d2 = thi - tco, tho - tci
    return (d1 - d2) / np.log(d1 / d2)


def exchanger(v, ua=None):
    """Energy balance and rate equation; v = (m_h, Th_in, Th_out, m_c, Tc_in, Tc_out[, UA])."""
    mh, thi, tho, mc, tci, tco = v[:6]
    UA = v[6] if ua is None else ua
    q_hot = mh * (h_oil(thi) - h_oil(tho))
    return np.array([q_hot - mc * CW * (tco - tci), q_hot - UA * lmtd(thi, tho, tci, tco)])


def steady_state(UA, mh=2.0, mc=2.0, thi=150.0, tci=20.0):
    """Outlet temperatures of the counter-current exchanger for given UA (solved numerically)."""
    from scipy.optimize import fsolve

    def eqs(z):
        tho, tco = z
        return exchanger(np.array([mh, thi, tho, mc, tci, tco]), ua=UA)

    tho, tco = fsolve(eqs, [90.0, 50.0])
    return np.array([mh, thi, tho, mc, tci, tco])
