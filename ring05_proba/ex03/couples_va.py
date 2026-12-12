"""Ring 05 - ex03: Couples de Variables Aléatoires Discrètes.

Bibliothèque standard Python uniquement (math, fractions, random).
Imports interdits : numpy, scipy, sympy, pandas.
"""

from __future__ import annotations


def marginal_x(joint: dict[tuple[float, float], float]) -> dict[float, float]:
    """Retourne la loi marginale de X : {x: sum_y P(X=x, Y=y)}."""
    raise NotImplementedError("TODO")


def marginal_y(joint: dict[tuple[float, float], float]) -> dict[float, float]:
    """Retourne la loi marginale de Y : {y: sum_x P(X=x, Y=y)}."""
    raise NotImplementedError("TODO")


def conditional_x_given_y(
    joint: dict[tuple[float, float], float], y_val: float
) -> dict[float, float]:
    """Retourne la loi conditionnelle P(X=x | Y=y_val).

    Lève ValueError si la loi conjointe est invalide ou si P(Y=y_val) == 0.
    """
    raise NotImplementedError("TODO")


def are_va_independent(
    joint: dict[tuple[float, float], float], tol: float = 1e-6
) -> bool:
    """Teste si X et Y sont indépendantes sur toutes les cases (x, y) de X(Ω) x Y(Ω)."""
    raise NotImplementedError("TODO")


def sum_distribution(
    joint: dict[tuple[float, float], float]
) -> dict[float, float]:
    """Retourne la loi de S = X + Y à partir de la loi conjointe."""
    raise NotImplementedError("TODO")


def independent_convolution(
    pmf_x: dict[float, float], pmf_y: dict[float, float]
) -> dict[float, float]:
    """Retourne la loi exacte de X + Y pour deux VA indépendantes X et Y (convolution)."""
    raise NotImplementedError("TODO")
