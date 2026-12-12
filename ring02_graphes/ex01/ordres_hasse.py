"""Ring 02 - ex01: Relations d'Ordre, Bornes, Hasse & Treillis.

Bibliothèque standard Python uniquement.
Imports interdits : networkx, igraph, scipy.
"""

from __future__ import annotations

from typing import Any


def is_order(universe: set[Any], rel: set[tuple[Any, Any]]) -> bool:
    """Retourne True si rel est une relation d'ordre sur universe."""
    raise NotImplementedError("TODO")


def is_total_order(universe: set[Any], rel: set[tuple[Any, Any]]) -> bool:
    """Retourne True si rel est une relation d'ordre total sur universe."""
    raise NotImplementedError("TODO")


def upper_bounds(
    universe: set[Any], rel: set[tuple[Any, Any]], subset: set[Any]
) -> set[Any]:
    """Retourne l'ensemble des majorants de subset dans (universe, rel).

    Lève ValueError si rel n'est pas un ordre ou si subset n'est pas inclus dans universe.
    """
    raise NotImplementedError("TODO")


def lower_bounds(
    universe: set[Any], rel: set[tuple[Any, Any]], subset: set[Any]
) -> set[Any]:
    """Retourne l'ensemble des minorants de subset dans (universe, rel).

    Lève ValueError si rel n'est pas un ordre ou si subset n'est pas inclus dans universe.
    """
    raise NotImplementedError("TODO")


def greatest_element(
    universe: set[Any], rel: set[tuple[Any, Any]], subset: set[Any]
) -> Any | None:
    """Retourne le plus grand élément (max) de subset, ou None s'il n'existe pas."""
    raise NotImplementedError("TODO")


def least_element(
    universe: set[Any], rel: set[tuple[Any, Any]], subset: set[Any]
) -> Any | None:
    """Retourne le plus petit élément (min) de subset, ou None s'il n'existe pas."""
    raise NotImplementedError("TODO")


def supremum(
    universe: set[Any], rel: set[tuple[Any, Any]], subset: set[Any]
) -> Any | None:
    """Retourne la borne supérieure sup(subset) dans (universe, rel), ou None."""
    raise NotImplementedError("TODO")


def infimum(
    universe: set[Any], rel: set[tuple[Any, Any]], subset: set[Any]
) -> Any | None:
    """Retourne la borne inférieure inf(subset) dans (universe, rel), ou None."""
    raise NotImplementedError("TODO")


def maximal_elements(
    universe: set[Any], rel: set[tuple[Any, Any]], subset: set[Any]
) -> set[Any]:
    """Retourne l'ensemble des éléments maximaux de subset dans (universe, rel)."""
    raise NotImplementedError("TODO")


def hasse_diagram(
    universe: set[Any], rel: set[tuple[Any, Any]]
) -> set[tuple[Any, Any]]:
    """Retourne la relation de couverture (diagramme de Hasse) de l'ordre rel.

    Supprime les boucles réflexives et les arcs déductibles par transitivité.
    Lève ValueError si rel n'est pas une relation d'ordre sur universe.
    """
    raise NotImplementedError("TODO")


def is_lattice(universe: set[Any], rel: set[tuple[Any, Any]]) -> bool:
    """Retourne True si (universe, rel) est un treillis.

    Un ensemble ordonné est un treillis ssi toute paire {x, y} admet un sup et un inf.
    """
    raise NotImplementedError("TODO")
