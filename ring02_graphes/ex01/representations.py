"""Ring 02 - ex01: Représentations, Degrés & Graphes Spéciaux.

Bibliothèque standard Python uniquement.
Imports interdits : networkx, igraph, scipy.
"""

from __future__ import annotations

from typing import Any


def matrix_to_adj_list(matrix: list[list[int]]) -> dict[int, list[int]]:
    """Convertit une matrice d'adjacence n x n en liste d'adjacence {i: [voisins triés]}."""
    raise NotImplementedError("TODO")


def adj_list_to_matrix(
    adj: dict[int, list[int]], n: int | None = None
) -> list[list[int]]:
    """Convertit une liste d'adjacence en matrice d'adjacence binaire n x n."""
    raise NotImplementedError("TODO")


def degrees_undirected(adj: dict[Any, list[Any]]) -> dict[Any, int]:
    """Retourne le dictionnaire {sommet: degré} d'un graphe simple non orienté."""
    raise NotImplementedError("TODO")


def in_out_degrees(adj: dict[Any, list[Any]]) -> dict[Any, tuple[int, int]]:
    """Retourne {sommet: (degre_entrant, degre_sortant)} d'un graphe orienté."""
    raise NotImplementedError("TODO")


def verify_handshaking(
    adj: dict[Any, list[Any]], directed: bool = False
) -> tuple[bool, int, int]:
    """Vérifie le lemme des poignées de main.

    - Non orienté : vérifie sum(d(x)) == 2*m, retourne (valide, sum_deg, m).
    - Orienté     : vérifie sum(d^-) == sum(d^+) == m, retourne (valide, sum_out, m).
    """
    raise NotImplementedError("TODO")


def is_simple_graph(matrix: list[list[int]]) -> bool:
    """Retourne True si la matrice représente un graphe simple non orienté."""
    raise NotImplementedError("TODO")


def is_regular(adj: dict[Any, list[Any]]) -> tuple[bool, int | None]:
    """Retourne (True, k) si le graphe non orienté est k-régulier, (False, None) sinon."""
    raise NotImplementedError("TODO")


def is_complete(adj: dict[Any, list[Any]]) -> bool:
    """Retourne True si le graphe simple non orienté est complet (K_n)."""
    raise NotImplementedError("TODO")


def transpose_graph(adj: dict[Any, list[Any]]) -> dict[Any, list[Any]]:
    """Retourne le graphe orienté transposé G^T (listes de voisins triées)."""
    raise NotImplementedError("TODO")
