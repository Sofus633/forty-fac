"""Ring 02 - ex00: Relations Binaires & Propriétés.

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


def is_order(universe: set[Any], rel: set[tuple[Any, Any]]) -> bool:
    """Retourne True si rel est une relation d'ordre (partiel ou total) sur universe."""
    raise NotImplementedError("TODO")


def minimal_maximal_elements(
    universe: set[Any], rel: set[tuple[Any, Any]]
) -> tuple[set[Any], set[Any]]:
    """Retourne (elements_minimaux, elements_maximaux) pour l'ordre rel sur universe.

    Lève ValueError si rel n'est pas une relation d'ordre sur universe.
    """
    raise NotImplementedError("TODO")


def transitive_closure(
    universe: set[Any], rel: set[tuple[Any, Any]]
) -> set[tuple[Any, Any]]:
    """Calcule la fermeture transitive de rel sur universe (Roy-Warshall)."""
    raise NotImplementedError("TODO")
