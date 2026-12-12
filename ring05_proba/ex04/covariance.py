"""Ring 05 - ex04: Covariance, Corrélation & Inégalités (Markov / Bienaymé-Tchebychev).

Bibliothèque standard Python uniquement (math, fractions, random).
Imports interdits : numpy, scipy, sympy, pandas.
"""

from __future__ import annotations


def expectation_product(joint: dict[tuple[float, float], float]) -> float:
    """Calcule E[XY] = sum_{x, y} x * y * P(X=x, Y=y)."""
    raise NotImplementedError("TODO")


def covariance(joint: dict[tuple[float, float], float]) -> float:
    """Calcule Cov(X, Y) = E[XY] - E[X] * E[Y]."""
    raise NotImplementedError("TODO")


def correlation(joint: dict[tuple[float, float], float]) -> float:
    """Calcule le coefficient de corrélation linéaire rho(X, Y).

    Lève ValueError si Var(X) == 0 ou Var(Y) == 0.
    """
    raise NotImplementedError("TODO")


def linear_combination_expectation(
    joint: dict[tuple[float, float], float], a: float, b: float, c: float = 0.0
) -> float:
    """Calcule E[aX + bY + c] = a*E[X] + b*E[Y] + c."""
    raise NotImplementedError("TODO")


def linear_combination_variance(
    joint: dict[tuple[float, float], float], a: float, b: float, c: float = 0.0
) -> float:
    """Calcule Var(aX + bY + c) = a^2 Var(X) + b^2 Var(Y) + 2ab Cov(X, Y)."""
    raise NotImplementedError("TODO")


def markov_bound(expectation_val: float, a: float) -> float:
    """Calcule la borne de Markov min(1.0, E[X] / a) pour X >= 0 et a > 0.

    Lève ValueError si expectation_val < 0 ou a <= 0.
    """
    raise NotImplementedError("TODO")


def chebyshev_bound(variance_val: float, epsilon: float) -> float:
    """Calcule la borne supérieure de Bienaymé-Tchebychev min(1.0, Var(X) / epsilon^2).

    Lève ValueError si variance_val < 0 ou epsilon <= 0.
    """
    raise NotImplementedError("TODO")
