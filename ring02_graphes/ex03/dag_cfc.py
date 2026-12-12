"""Ring 02 - ex03: Tri Topologique & Composantes Fortement Connexes.

Bibliothèque standard Python uniquement.
Imports interdits : networkx, igraph, scipy.
"""

from __future__ import annotations

from typing import Any


def kahn_topological_sort(adj: dict[Any, list[Any]]) -> list[Any] | None:
    """Tri topologique de Kahn (tie-breaking par plus petite étiquette).

    Retourne la liste triée topologiquement, ou None si un circuit existe.
    """
    raise NotImplementedError("TODO")


def strongly_connected_components(adj: dict[Any, list[Any]]) -> list[set[Any]]:
    """Retourne la liste des composantes fortement connexes (Kosaraju ou Tarjan)."""
    raise NotImplementedError("TODO")


def condensation_graph(
    adj: dict[Any, list[Any]]
) -> tuple[list[frozenset[Any]], dict[int, set[int]]]:
    """Construit le graphe condensé (DAG des CFC).

    Retourne (composantes, dag) où composantes est une liste de frozenset
    et dag[i] est l'ensemble des indices j != i accessibles en un arc depuis composantes[i].
    """
    raise NotImplementedError("TODO")
