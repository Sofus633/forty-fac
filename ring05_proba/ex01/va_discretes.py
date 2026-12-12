"""Ring 05 - ex01: Variables Aléatoires Discrètes & Transfert.

Bibliothèque standard Python uniquement (math, fractions, random).
Imports interdits : numpy, scipy, sympy, pandas.
"""

from __future__ import annotations

from typing import Callable


def is_valid_pmf(pmf: dict[float, float], tol: float = 1e-6) -> bool:
    """Retourne True si pmf est une loi de probabilité discrète valide."""
    raise NotImplementedError("TODO")


def cdf(pmf: dict[float, float], x: float) -> float:
    """Calcule la fonction de répartition F_X(x) = P(X <= x)."""
    raise NotImplementedError("TODO")


def interval_prob(pmf: dict[float, float], a: float, b: float) -> float:
    """Calcule P(a < X <= b) = F_X(b) - F_X(a) (retourne 0.0 si a >= b)."""
    raise NotImplementedError("TODO")


def expectation(pmf: dict[float, float]) -> float:
    """Calcule l'espérance E[X] = sum_x x * P(X = x)."""
    raise NotImplementedError("TODO")


def moment(pmf: dict[float, float], k: int) -> float:
    """Calcule le moment d'ordre k >= 0 : E[X^k] = sum_x (x**k) * P(X = x)."""
    raise NotImplementedError("TODO")


def variance(pmf: dict[float, float]) -> float:
    """Calcule la variance Var(X) = E[X^2] - E[X]^2 (Koenig-Huygens)."""
    raise NotImplementedError("TODO")


def std_dev(pmf: dict[float, float]) -> float:
    """Calcule l'écart-type sigma_X = sqrt(Var(X))."""
    raise NotImplementedError("TODO")


def transfer_expectation(
    pmf: dict[float, float], g: Callable[[float], float]
) -> float:
    """Calcule E[g(X)] = sum_x g(x) * P(X = x) (théorème de transfert)."""
    raise NotImplementedError("TODO")


def transform_pmf(
    pmf: dict[float, float], g: Callable[[float], float]
) -> dict[float, float]:
    """Calcule la loi exacte (PMF) de la variable transformée Y = g(X)."""
    raise NotImplementedError("TODO")
