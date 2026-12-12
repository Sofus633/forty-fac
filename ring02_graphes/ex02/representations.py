"""Ring 02 - ex02: Représentations, Degrés, Sous-graphes & Puissances de Matrices.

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


def complement_graph(adj: dict[Any, list[Any]]) -> dict[Any, list[Any]]:
    """Retourne le graphe complémentaire G_bar d'un graphe simple non orienté (voisins triés)."""
    raise NotImplementedError("TODO")


def induced_subgraph(
    adj: dict[Any, list[Any]], subset: set[Any]
) -> dict[Any, list[Any]]:
    """Retourne le sous-graphe induit G(subset).

    Lève ValueError si subset contient un sommet absent de adj.
    """
    raise NotImplementedError("TODO")


def matrix_power_walks(matrix: list[list[int]], r: int) -> list[list[int]]:
    """Calcule la puissance A^r (nombre de chaînes de longueur r).

    Pour r == 0, retourne la matrice identité I_n.
    Lève ValueError si r < 0 ou si la matrice n'est pas carrée.
    """
    raise NotImplementedError("TODO")


def is_connected_matrix(matrix: list[list[int]]) -> bool:
    """Teste la connexité d'un graphe non orienté via la somme des puissances de A.

    Pour n <= 1 retourne True ; pour n >= 2, teste si sum_{i=1}^n A^i a tous ses
    coefficients strictement positifs.
    """
    raise NotImplementedError("TODO")
