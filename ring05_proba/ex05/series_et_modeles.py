"""Ring 05 - ex05 (BONUS): Séries Numériques & Études de Cas UPEC.

Bibliothèque standard Python uniquement (math, fractions, random).
Imports interdits : numpy, scipy, sympy, pandas.
"""

from __future__ import annotations

from typing import Any


def geometric_series_sum(x: float) -> float:
    """Calcule la somme de la série géométrique sum_{k=0}^{+inf} x^k = 1 / (1 - x).

    Lève ValueError si |x| >= 1.
    """
    raise NotImplementedError("TODO")


def riemann_converges(alpha: float) -> bool:
    """Retourne True si la série de Riemann sum_{k>=1} 1 / k^alpha converge (alpha > 1)."""
    raise NotImplementedError("TODO")


def partial_sum_riemann(alpha: float, n: int) -> float:
    """Calcule la somme partielle sum_{k=1}^n 1 / k^alpha. Lève ValueError si n < 1."""
    raise NotImplementedError("TODO")


def exp_series_approx(x: float, n: int) -> float:
    """Calcule la somme partielle sum_{k=0}^n x^k / k!. Lève ValueError si n < 0."""
    raise NotImplementedError("TODO")


def complete_joint_table(
    partial_joint: dict[tuple[float, float], float],
    missing_key: tuple[float, float],
) -> dict[tuple[float, float], float]:
    """Complète un tableau de loi conjointe en calculant p_manquant = 1 - sum(p).

    Lève ValueError si missing_key est déjà présente, si une proba est négative
    ou si la somme des probabilités connues dépasse 1.
    """
    raise NotImplementedError("TODO")


def affine_gain_analysis(
    pmf: dict[float, float], a: float, b: float
) -> dict[str, Any]:
    """Analyse le gain affine G = aX + b pour une VA discrète X de loi pmf.

    Retourne un dictionnaire contenant les clés :
    - "pmf" : loi exacte de G = aX + b ;
    - "expectation" : E[G] = a*E[X] + b ;
    - "variance" : Var(G) = a^2 * Var(X) ;
    - "risk_negative" : P(G < 0).
    Lève ValueError si pmf est invalide.
    """
    raise NotImplementedError("TODO")
