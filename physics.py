"""
Classical Darcy friction-factor correlations for internal pipe flow.

All functions take Reynolds number `re` and relative roughness `eD`
(= roughness height / pipe diameter, i.e. the inverse of "1/e") and
return the Darcy friction factor f.
"""

import numpy as np
from scipy.optimize import brentq

LAMINAR_LIMIT = 2300
TURBULENT_LIMIT = 4000


def laminar(re: float) -> float:
    """Hagen-Poiseuille: exact solution for laminar flow."""
    return 64.0 / re


def colebrook_white(re: float, eD: float) -> float:
    """Implicit Colebrook-White equation, solved numerically (the
    reference equation the Moody chart is drawn from)."""
    if re < LAMINAR_LIMIT:
        return laminar(re)

    def residual(f):
        return 1 / np.sqrt(f) + 2 * np.log10(eD / 3.7 + 2.51 / (re * np.sqrt(f)))

    return brentq(residual, 1e-5, 1.0)


def swamee_jain(re: float, eD: float) -> float:
    """Explicit approximation to Colebrook-White, accurate to ~1-2%
    over 5000 < Re < 1e8 and 1e-6 < eD < 1e-2."""
    if re < LAMINAR_LIMIT:
        return laminar(re)
    return 0.25 / (np.log10(eD / 3.7 + 5.74 / re ** 0.9)) ** 2


def haaland(re: float, eD: float) -> float:
    """Explicit Haaland approximation to Colebrook-White."""
    if re < LAMINAR_LIMIT:
        return laminar(re)
    return (-1.8 * np.log10((eD / 3.7) ** 1.11 + 6.9 / re)) ** -2


def flow_regime(re: float) -> str:
    if re < LAMINAR_LIMIT:
        return "Laminar"
    if re < TURBULENT_LIMIT:
        return "Transitional"
    return "Turbulent"


def moody_curve(eD: float, re_min: float = 600, re_max: float = 1e8, n: int = 200):
    """Return (re_values, f_values) for one relative-roughness curve,
    spanning laminar + turbulent Colebrook-White, for Moody-chart plotting."""
    re_values = np.logspace(np.log10(re_min), np.log10(re_max), n)
    f_values = np.array([colebrook_white(re, eD) for re in re_values])
    return re_values, f_values
