"""Ring 02 - ex05 (BONUS): Arborescences & Validation Eulérien/Hamiltonien.

Bibliothèque standard Python uniquement.
Imports interdits : networkx, igraph, scipy.
"""

from __future__ import annotations

from typing import Any


def is_arborescence(adj: dict[Any, list[Any]]) -> bool:
    """Retourne True si le graphe orienté adj est une arborescence.

    Une arborescence (non vide) possède une unique racine r (d^-(r) == 0),
    tout autre sommet x vérifie d^-(x) == 1, tous les sommets sont accessibles
    depuis r et le graphe est sans circuit.
    """
    raise NotImplementedError("TODO")


def arborescence_root(adj: dict[Any, list[Any]]) -> Any | None:
    """Retourne la racine de l'arborescence adj, ou None si adj n'en est pas une."""
    raise NotImplementedError("TODO")


def arborescence_leaves(adj: dict[Any, list[Any]]) -> set[Any]:
    """Retourne l'ensemble des feuilles (d^+ == 0) de l'arborescence adj.

    Lève ValueError si adj n'est pas une arborescence.
    """
    raise NotImplementedError("TODO")


def arborescence_depths(adj: dict[Any, list[Any]]) -> dict[Any, int]:
    """Retourne {sommet: profondeur} depuis la racine (profondeur 0).

    Lève ValueError si adj n'est pas une arborescence.
    """
    raise NotImplementedError("TODO")


def sub_arborescence(
    adj: dict[Any, list[Any]], vertex: Any
) -> dict[Any, list[Any]]:
    """Retourne la sous-arborescence induite enracinée en vertex.

    Lève ValueError si adj n'est pas une arborescence ou si vertex n'est pas dans adj.
    """
    raise NotImplementedError("TODO")


def is_valid_eulerian_trail(
    adj: dict[Any, list[Any]], trail: list[Any]
) -> bool:
    """Vérifie si la séquence trail parcourt chaque arête du graphe non orienté une fois."""
    raise NotImplementedError("TODO")


def is_valid_hamiltonian_cycle(
    adj: dict[Any, list[Any]], cycle: list[Any]
) -> bool:
    """Vérifie si cycle est un cycle hamiltonien valide dans le graphe simple non orienté."""
    raise NotImplementedError("TODO")
