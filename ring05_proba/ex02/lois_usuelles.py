"""Ring 05 - ex02: Les 5 Lois Usuelles Discrètes UPEC.

Bibliothèque standard Python uniquement (math, fractions, random).
Imports interdits : numpy, scipy, sympy, pandas.
"""

from __future__ import annotations


def uniform_pmf(k: int, n: int) -> float:
    """P(X = k) pour X ~ Unif({1, ..., n}), n >= 1."""
    raise NotImplementedError("TODO")


def uniform_cdf(k: int, n: int) -> float:
    """P(X <= k) pour X ~ Unif({1, ..., n}), n >= 1."""
    raise NotImplementedError("TODO")


def uniform_stats(n: int) -> tuple[float, float]:
    """Retourne (E[X], Var(X)) = ((n + 1)/2, (n^2 - 1)/12) pour Unif({1, ..., n})."""
    raise NotImplementedError("TODO")


def bernoulli_pmf(k: int, p: float) -> float:
    """P(X = k) pour X ~ Bernoulli(p), p in [0, 1]."""
    raise NotImplementedError("TODO")


def bernoulli_stats(p: float) -> tuple[float, float]:
    """Retourne (E[X], Var(X)) pour X ~ Bernoulli(p)."""
    raise NotImplementedError("TODO")


def binomial_pmf(k: int, n: int, p: float) -> float:
    """P(X = k) pour X ~ Bin(n, p), n >= 0, p in [0, 1]."""
    raise NotImplementedError("TODO")


def binomial_cdf(k: int, n: int, p: float) -> float:
    """P(X <= k) pour X ~ Bin(n, p)."""
    raise NotImplementedError("TODO")


def binomial_stats(n: int, p: float) -> tuple[float, float]:
    """Retourne (E[X], Var(X)) pour X ~ Bin(n, p)."""
    raise NotImplementedError("TODO")


def geometric_pmf(k: int, p: float) -> float:
    """P(X = k) = p * (1 - p)^(k - 1) pour X ~ Geom(p) sur N* = {1, 2, ...}, p in ]0, 1]."""
    raise NotImplementedError("TODO")


def geometric_cdf(k: int, p: float) -> float:
    """P(X <= k) pour X ~ Geom(p) sur N*."""
    raise NotImplementedError("TODO")


def geometric_stats(p: float) -> tuple[float, float]:
    """Retourne (E[X], Var(X)) = (1/p, (1-p)/p^2) pour X ~ Geom(p)."""
    raise NotImplementedError("TODO")


def poisson_pmf(k: int, lam: float) -> float:
    """P(X = k) = exp(-lam) * lam^k / k! pour X ~ Poi(lam), lam > 0."""
    raise NotImplementedError("TODO")


def poisson_cdf(k: int, lam: float) -> float:
    """P(X <= k) pour X ~ Poi(lam), lam > 0."""
    raise NotImplementedError("TODO")


def poisson_stats(lam: float) -> tuple[float, float]:
    """Retourne (E[X], Var(X)) = (lam, lam) pour X ~ Poi(lam)."""
    raise NotImplementedError("TODO")


def binomial_poisson_approx_error(n: int, p: float, k: int) -> float:
    """Retourne |P(Bin(n, p) = k) - P(Poi(n * p) = k)| (n >= 1, p in ]0, 1])."""
    raise NotImplementedError("TODO")
