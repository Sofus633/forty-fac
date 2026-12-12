"""Ring 02 - ex04: Graphes Orientés (Sources/Puits, Circuits, Tri Topologique & CFC).

Bibliothèque standard Python uniquement.
Imports interdits : networkx, igraph, scipy.
"""

from __future__ import annotations

from typing import Any


def sources_and_sinks(
    adj: dict[Any, list[Any]],
) -> tuple[set[Any], set[Any]]:
    """Retourne (sources, puits) d'un graphe orienté (d^- == 0 et d^+ == 0)."""
    raise NotImplementedError("TODO")


def underlying_undirected(
    adj: dict[Any, list[Any]],
) -> dict[Any, list[Any]]:
    """Retourne le graphe simple non orienté sous-jacent (sans boucles ni doublons, trié)."""
    raise NotImplementedError("TODO")


def has_cycle_directed(adj: dict[Any, list[Any]]) -> bool:
    """Retourne True si le graphe orienté contient au moins un circuit."""
    raise NotImplementedError("TODO")


def topological_sort(adj: dict[Any, list[Any]]) -> list[Any] | None:
    """Calcule un ordre topologique par retrait itératif des sources.

    Retourne None si le graphe orienté contient un circuit.
    """
    raise NotImplementedError("TODO")


def strongly_connected_components(
    adj: dict[Any, list[Any]],
) -> list[set[Any]]:
    """Retourne la liste des composantes fortement connexes (CFC) d'un graphe orienté."""
    raise NotImplementedError("TODO")
