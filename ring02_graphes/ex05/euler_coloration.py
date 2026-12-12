"""Ring 02 - ex05 (BONUS): Graphes Eulériens & Coloration.

Bibliothèque standard Python uniquement.
Imports interdits : networkx, igraph, scipy.
"""

from __future__ import annotations

from typing import Any


def eulerian_status(adj: dict[Any, list[Any]]) -> str:
    """Détermine si un graphe non orienté possède un cycle ou une chaîne eulérienne.

    Retourne 'cycle', 'path' ou 'none'.
    """
    raise NotImplementedError("TODO")


def hierholzer(adj: dict[Any, list[Any]]) -> list[Any] | None:
    """Trouve une chaîne ou un cycle eulérien par l'algorithme de Hierholzer.

    Retourne la suite de sommets [v0, ..., vm] ou None si impossible.
    """
    raise NotImplementedError("TODO")


def welsh_powell_coloring(adj: dict[Any, list[Any]]) -> dict[Any, int]:
    """Coloration gloutonne Welsh-Powell (couleurs 0, 1, 2, ...)."""
    raise NotImplementedError("TODO")


def is_valid_coloring(adj: dict[Any, list[Any]], coloring: dict[Any, int]) -> bool:
    """Vérifie que coloring est une coloration propre de tous les sommets de adj."""
    raise NotImplementedError("TODO")
