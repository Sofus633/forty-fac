"""Ring 02 - ex03: Connexité, Cycles, Graphes Bipartis, Arbres & Euler.

Bibliothèque standard Python uniquement.
Imports interdits : networkx, igraph, scipy.
"""

from __future__ import annotations

from typing import Any


def connected_components(adj: dict[Any, list[Any]]) -> list[set[Any]]:
    """Retourne la liste des composantes connexes d'un graphe non orienté."""
    raise NotImplementedError("TODO")


def has_cycle_undirected(adj: dict[Any, list[Any]]) -> bool:
    """Retourne True si le graphe non orienté contient au moins un cycle."""
    raise NotImplementedError("TODO")


def is_bipartite(
    adj: dict[Any, list[Any]],
) -> tuple[bool, dict[Any, int] | None]:
    """Teste si un graphe non orienté est biparti (2-coloriable avec 0 et 1).

    Retourne (True, coloration) ou (False, None).
    """
    raise NotImplementedError("TODO")


def is_tree(adj: dict[Any, list[Any]]) -> bool:
    """Retourne True si le graphe non orienté est un arbre (non vide, connexe, sans cycle)."""
    raise NotImplementedError("TODO")


def is_forest(adj: dict[Any, list[Any]]) -> bool:
    """Retourne True si le graphe non orienté est une forêt (sans cycle)."""
    raise NotImplementedError("TODO")


def spanning_tree(adj: dict[Any, list[Any]]) -> dict[Any, list[Any]]:
    """Retourne un arbre couvrant (liste d'adjacence symétrique) d'un graphe connexe.

    Lève ValueError si le graphe est vide ou non connexe.
    """
    raise NotImplementedError("TODO")


def eulerian_status(adj: dict[Any, list[Any]]) -> str:
    """Applique le théorème d'Euler sur un graphe non orienté.

    Retourne 'cycle' (cycle eulérien), 'path' (chaîne eulérienne ouverte) ou 'none'.
    """
    raise NotImplementedError("TODO")
