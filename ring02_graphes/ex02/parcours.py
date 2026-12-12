"""Ring 02 - ex02: Parcours BFS, DFS, Connexité & Cycles.

Bibliothèque standard Python uniquement.
Imports interdits : networkx, igraph, scipy.
"""

from __future__ import annotations

from typing import Any


def bfs(adj: dict[Any, list[Any]], start: Any) -> tuple[list[Any], dict[Any, int]]:
    """Parcours en largeur déterministe (voisins triés par ordre croissant).

    Retourne (ordre_visite, distances).
    """
    raise NotImplementedError("TODO")


def dfs(adj: dict[Any, list[Any]], start: Any) -> list[Any]:
    """Parcours en profondeur déterministe préfixe (voisins triés par ordre croissant)."""
    raise NotImplementedError("TODO")


def connected_components(adj: dict[Any, list[Any]]) -> list[set[Any]]:
    """Retourne la liste des composantes connexes d'un graphe non orienté."""
    raise NotImplementedError("TODO")


def has_cycle_undirected(adj: dict[Any, list[Any]]) -> bool:
    """Retourne True si le graphe non orienté contient au moins un cycle."""
    raise NotImplementedError("TODO")


def has_cycle_directed(adj: dict[Any, list[Any]]) -> bool:
    """Retourne True si le graphe orienté contient au moins un circuit."""
    raise NotImplementedError("TODO")


def is_bipartite(
    adj: dict[Any, list[Any]]
) -> tuple[bool, dict[Any, int] | None]:
    """Teste si le graphe non orienté est biparti (2-coloriable avec 0 et 1).

    Retourne (True, coloration) si biparti, (False, None) sinon.
    """
    raise NotImplementedError("TODO")
