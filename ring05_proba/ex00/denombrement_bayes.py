"""Ring 05 - ex00: Dénombrement & Formule de Bayes.

Bibliothèque standard Python uniquement (math, fractions, random).
Imports interdits : numpy, scipy, sympy, pandas.
"""

from __future__ import annotations


def arrangements(n: int, k: int) -> int:
    """Calcule le nombre d'arrangements A(n, k) = n! / (n - k)!.

    Retourne 0 si k > n >= 0. Lève ValueError si n < 0 ou k < 0.
    """
    raise NotImplementedError("TODO")


def combinations(n: int, k: int) -> int:
    """Calcule le coefficient binomial C(n, k) = n! / (k! (n - k)!).

    Retourne 0 si k > n >= 0. Lève ValueError si n < 0 ou k < 0.
    """
    raise NotImplementedError("TODO")


def permutations_with_repetition(n: int, counts: list[int]) -> int:
    """Calcule le coefficient multinomial n! / (k_1! * ... * k_r!).

    Lève ValueError si n < 0, un count < 0 ou sum(counts) != n.
    """
    raise NotImplementedError("TODO")


def total_probability(priors: list[float], conditionals: list[float]) -> float:
    """Calcule P(A) = sum_i P(A | B_i) * P(B_i).

    Lève ValueError si les listes sont vides, de longueurs différentes,
    contiennent des probabilités hors [0, 1] ou si sum(priors) != 1.
    """
    raise NotImplementedError("TODO")


def bayes_theorem(
    priors: list[float], conditionals: list[float], index: int
) -> float:
    """Calcule P(B_index | A) par la formule de Bayes.

    Lève ValueError si les entrées sont invalides, index hors bornes ou P(A) == 0.
    """
    raise NotImplementedError("TODO")


def are_independent(
    p_a: float, p_b: float, p_a_and_b: float, tol: float = 1e-9
) -> bool:
    """Teste l'indépendance de deux événements : |P(A ∩ B) - P(A)P(B)| <= tol.

    Lève ValueError si une probabilité est hors [0, 1].
    """
    raise NotImplementedError("TODO")
