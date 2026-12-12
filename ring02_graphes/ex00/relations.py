"""Ring 02 - ex00: Relations Binaires, Composition & Équivalence.

Bibliothèque standard Python uniquement.
Imports interdits : networkx, igraph, scipy.
"""

from __future__ import annotations

from typing import Any


def is_reflexive(universe: set[Any], rel: set[tuple[Any, Any]]) -> bool:
    """Retourne True si la relation rel est réflexive sur universe."""
    raise NotImplementedError("TODO")


def is_symmetric(universe: set[Any], rel: set[tuple[Any, Any]]) -> bool:
    """Retourne True si la relation rel est symétrique sur universe."""
    raise NotImplementedError("TODO")


def is_antisymmetric(universe: set[Any], rel: set[tuple[Any, Any]]) -> bool:
    """Retourne True si la relation rel est antisymétrique sur universe."""
    raise NotImplementedError("TODO")


def is_transitive(universe: set[Any], rel: set[tuple[Any, Any]]) -> bool:
    """Retourne True si la relation rel est transitive sur universe."""
    raise NotImplementedError("TODO")


def relation_to_matrix(
    ordered_universe: list[Any], rel: set[tuple[Any, Any]]
) -> list[list[int]]:
    """Retourne la matrice booléenne (0/1) M_R associée à rel sur ordered_universe."""
    raise NotImplementedError("TODO")


def compose_relations(
    r2: set[tuple[Any, Any]], r1: set[tuple[Any, Any]]
) -> set[tuple[Any, Any]]:
    """Calcule la composition R2 o R1 = {(a, c) | ∃b, (a, b) ∈ R1 et (b, c) ∈ R2}."""
    raise NotImplementedError("TODO")


def relation_power(
    universe: set[Any], rel: set[tuple[Any, Any]], n: int
) -> set[tuple[Any, Any]]:
    """Calcule R^n sur universe (R^0 = diagonale Δ_A). Lève ValueError si n < 0."""
    raise NotImplementedError("TODO")


def is_equivalence(universe: set[Any], rel: set[tuple[Any, Any]]) -> bool:
    """Retourne True si rel est une relation d'équivalence sur universe."""
    raise NotImplementedError("TODO")


def equivalence_classes(
    universe: set[Any], rel: set[tuple[Any, Any]]
) -> list[frozenset[Any]]:
    """Retourne la partition en classes d'équivalence de universe par rel.

    Lève ValueError si rel n'est pas une relation d'équivalence sur universe.
    """
    raise NotImplementedError("TODO")
