"""Thermodynamic relations used as reconciliation constraints.

Only what the examples of the book need: the Antoine equation for vapour
pressures and Raoult's law for ideal vapour--liquid equilibrium, and a
polynomial enthalpy for sensible heat. The constants are the classical Antoine
constants in mmHg and degrees Celsius.
"""
from __future__ import annotations

import numpy as np

__all__ = ["ANTOINE", "antoine", "raoult_k", "bubble_composition", "enthalpy_poly"]

#: Antoine constants (log10 P[mmHg] = A - B / (C + T[degC]))
ANTOINE = {
    "benzene": (6.90565, 1211.033, 220.790),
    "toluene": (6.95464, 1344.800, 219.482),
}


def antoine(T, component: str):
    """Vapour pressure in mmHg at temperature ``T`` in degrees Celsius."""
    A, B, C = ANTOINE[component]
    return 10.0 ** (A - B / (C + np.asarray(T, float)))


def raoult_k(T, P, component: str):
    """Equilibrium ratio K = y/x of an ideal mixture (Raoult's law)."""
    return antoine(T, component) / P


def bubble_composition(T, P, light: str = "benzene", heavy: str = "toluene"):
    """Liquid and vapour mole fractions of the light component of an ideal binary at T, P."""
    pl, ph = antoine(T, light), antoine(T, heavy)
    x = (P - ph) / (pl - ph)
    return x, x * pl / P


def enthalpy_poly(T, cp0: float, cp1: float = 0.0, Tref: float = 0.0):
    """Sensible enthalpy (kJ/kg) for cp = cp0 + cp1 T (kJ/kg/K), relative to Tref (degC)."""
    T = np.asarray(T, float)
    return cp0 * (T - Tref) + 0.5 * cp1 * (T ** 2 - Tref ** 2)
