"""Ring 04 - ex02: Controle d'erreurs (Parite 2D, CRC) & CSMA/CD Backoff."""

from __future__ import annotations


def parity2d_encode(matrix: list[list[int]]) -> list[list[int]]:
    """Ajoute une colonne de parite paire (VRC) et une ligne de parite paire (LRC).

    Entree : matrice rectangulaire a x b de bits (0/1), non vide.
    Sortie : matrice (a + 1) x (b + 1) sans muter l'entree.
    Leve ValueError si la matrice est vide, non rectangulaire ou contient des valeurs != 0, 1.
    """
    raise NotImplementedError("TODO")


def parity2d_correct(matrix: list[list[int]]) -> tuple[list[list[int]], tuple[int, int] | None]:
    """Detecte et corrige au plus 1 erreur dans une matrice 2D (a + 1) x (b + 1) a parite paire.

    Retourne (donnees_a_x_b, error_pos) ou error_pos vaut None si aucune erreur,
    ou (row, col) si une erreur unique a ete localisee et corrigee.
    Leve ValueError si une erreur multiple non corrigible est detectee.
    """
    raise NotImplementedError("TODO")


def crc_encode(bits: str, generator: str) -> str:
    """Calcule le reste CRC sur `bits` avec le polynome `generator` (ex: '10011')
    et retourne la trame complete `bits + remainder`.

    Leve ValueError si `generator` est invalide (longueur < 2 ou premier bit != '1').
    """
    raise NotImplementedError("TODO")


def crc_check(frame: str, generator: str) -> bool:
    """Retourne True si la division de `frame` par `generator` dans F_2[X] donne un reste nul."""
    raise NotImplementedError("TODO")


def beb_window(collisions: int) -> int | None:
    """Fenetre maximale du Binary Exponential Backoff CSMA/CD (L2_MAC2021).

    Pour 1 <= collisions <= 15 : k = min(collisions, 10), retourne 2^k - 1.
    Pour collisions >= 16 : abandon de la transmission, retourne None.
    Leve ValueError si collisions <= 0.
    """
    raise NotImplementedError("TODO")
