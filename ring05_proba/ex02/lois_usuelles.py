"""Ring 05 - ex02: Lois Usuelles Discrètes.

Bibliothèque standard Python uniquement (math, fractions, random).
Imports interdits : numpy, scipy, sympy, pandas.
"""

from __future__ import annotations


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


def hypergeometric_pmf(k: int, N: int, K: int, n: int) -> float:
    """P(X = k) pour X ~ H(N, K, n) (tirage sans remise)."""
    raise NotImplementedError("TODO")


def hypergeometric_stats(N: int, K: int, n: int) -> tuple[float, float]:
    """Retourne (E[X], Var(X)) pour X ~ H(N, K, n), N >= 1."""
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
