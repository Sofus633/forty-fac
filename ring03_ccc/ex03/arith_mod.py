"""Ring 03 - ex03: Arithmetique modulaire CCC (Euclide, PPCM, facteurs, Fermat)."""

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


def lcm(a: int, b: int) -> int:
    """Plus petit commun multiple de a et b (>= 0). Retourne 0 si a == 0 ou b == 0."""
    raise NotImplementedError("TODO")


def carmichael_lambda(p: int, q: int) -> int:
    """Fonction de Carmichael lambda(p * q) = lcm(p - 1, q - 1) pour p, q >= 2.

    Leve ValueError si p < 2 ou q < 2.
    """
    raise NotImplementedError("TODO")


def prime_factors(n: int) -> dict[int, int]:
    """Decomposition en facteurs premiers de n >= 1 sous forme {premier: exposant}.

    Retourne {} pour n == 1. Leve ValueError si n <= 0.
    """
    raise NotImplementedError("TODO")


def solve_linear_congruence(a: int, b: int, n: int) -> int:
    """Resout ax = b (mod n) et retourne l'unique solution x dans [0, n - 1].

    Leve ValueError si n <= 1 ou si gcd(a, n) != 1.
    """
    raise NotImplementedError("TODO")


def mod_inv_fermat(a: int, p: int) -> int:
    """Inverse de a modulo p premier via le petit theoreme de Fermat : a^(p-2) mod p.

    Utilise mod_pow (sans pow a 3 arguments). Leve ValueError si p < 2 ou a % p == 0.
    """
    raise NotImplementedError("TODO")
