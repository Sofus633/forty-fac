"""Ring 05 - ex05 (BONUS): Simulateur Monte Carlo & Convergence.

Bibliothèque standard Python uniquement (math, fractions, random).
Imports interdits : numpy, scipy, sympy, pandas.
"""

from __future__ import annotations


def sample_bernoulli(p: float, n_samples: int, seed: int = 42) -> list[int]:
    """Génère n_samples tirages de Bernoulli(p) avec random.Random(seed)."""
    raise NotImplementedError("TODO")


def sample_binomial(
    n: int, p: float, n_samples: int, seed: int = 42
) -> list[int]:
    """Génère n_samples tirages de Bin(n, p) avec random.Random(seed)."""
    raise NotImplementedError("TODO")


def sample_geometric(p: float, n_samples: int, seed: int = 42) -> list[int]:
    """Génère n_samples tirages de Geom(p) sur N* = {1, 2, ...} avec random.Random(seed)."""
    raise NotImplementedError("TODO")


def sample_discrete(
    pmf: dict[float, float], n_samples: int, seed: int = 42
) -> list[float]:
    """Génère n_samples tirages d'une loi discrète arbitraire par inversion de CDF."""
    raise NotImplementedError("TODO")


def empirical_stats(samples: list[float]) -> tuple[float, float]:
    """Retourne (moyenne_empirique, variance_empirique). Lève ValueError si vide."""
    raise NotImplementedError("TODO")


def verify_lln(
    pmf: dict[float, float], n_samples: int, tol: float, seed: int = 42
) -> tuple[bool, float, float]:
    """Vérifie la Loi des Grands Nombres.

    Retourne (abs(emp_mean - theo_mean) <= tol, emp_mean, theo_mean).
    """
    raise NotImplementedError("TODO")
