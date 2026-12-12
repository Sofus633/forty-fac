"""Ring 02 - ex04: Plus Courts Chemins & Arbres Couvrants.

Bibliothèque standard Python uniquement.
Imports interdits : networkx, igraph, scipy.
"""

from __future__ import annotations

from typing import Any


def dijkstra(
    adj: dict[Any, list[tuple[Any, float]]], start: Any
) -> tuple[dict[Any, float], dict[Any, Any | None]]:
    """Algorithme de Dijkstra depuis start (poids >= 0).

    Lève ValueError si un poids d'arc est strictement négatif.
    Retourne (distances, predecesseurs).
    """
    raise NotImplementedError("TODO")


def reconstruct_path(
    predecessors: dict[Any, Any | None], start: Any, target: Any
) -> list[Any] | None:
    """Reconstruit le chemin [start, ..., target] à partir de predecessors, ou None."""
    raise NotImplementedError("TODO")


def bellman_ford(
    adj: dict[Any, list[tuple[Any, float]]], start: Any
) -> tuple[dict[Any, float], dict[Any, Any | None]] | None:
    """Algorithme de Bellman-Ford depuis start.

    Retourne (distances, predecesseurs), ou None si un cycle absorbant est accessible.
    """
    raise NotImplementedError("TODO")


def kruskal_mst(
    vertices: list[Any], edges: list[tuple[Any, Any, float]]
) -> tuple[list[tuple[Any, Any, float]], float]:
    """Algorithme de Kruskal (Union-Find) pour l'arbre/forêt couvrant(e) minimal(e).

    Retourne (aretes_acm, poids_total).
    """
    raise NotImplementedError("TODO")
