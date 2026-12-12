"""Ring 03 - ex03: Arithmetique modulaire (Euclide etendu, exp. rapide, CRT, Euler)."""

from __future__ import annotations


def egcd(a: int, b: int) -> tuple[int, int, int]:
    """Algorithme d'Euclide etendu : retourne (g, u, v) avec g >= 0 et a*u + b*v == g."""
    raise NotImplementedError("TODO")


def mod_inv(a: int, m: int) -> int:
    """Inverse modulaire de a modulo m (dans [0, m - 1]).

    Leve ValueError si m <= 1 ou si gcd(a, m) != 1.
    """
    raise NotImplementedError("TODO")


def mod_pow(base: int, exp: int, mod: int) -> int:
    """Exponentiation rapide modulaire (square-and-multiply).

    INTERDICTION d'utiliser pow(a, b, m) a 3 arguments !
    Leve ValueError si exp < 0 ou mod <= 0.
    """
    raise NotImplementedError("TODO")


def crt(remainders: list[int], moduli: list[int]) -> tuple[int, int]:
    """Theoreme des restes chinois pour des modules deux a deux premiers entre eux.

    Retourne (x, M) avec M = produit(moduli), 0 <= x < M et x % m_i == r_i % m_i.
    Leve ValueError si les listes sont vides, de tailles differentes, ou si les modules
    ne sont pas strictement positifs et deux a deux premiers entre eux.
    """
    raise NotImplementedError("TODO")


def euler_phi(n: int) -> int:
    """Indicatrice d'Euler phi(n) pour n >= 1.

    Leve ValueError si n <= 0.
    """
    raise NotImplementedError("TODO")
