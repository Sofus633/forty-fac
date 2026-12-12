"""Ring 04 - ex02: Couche Liaison - Framing HDLC, Parite 2D, Checksum Internet & CRC."""

from __future__ import annotations


def hdlc_bit_stuff(bits: str) -> str:
    """Bit-stuffing HDLC : insere un '0' immediatement apres chaque suite de cinq '1' consecutifs.

    Leve ValueError si `bits` contient autre chose que '0' ou '1'.
    """
    raise NotImplementedError("TODO")


def hdlc_bit_destuff(bits: str) -> str:
    """Bit-destuffing HDLC : retire le '0' insere apres cinq '1' consecutifs.

    Leve ValueError si six '1' consecutifs apparaissent ou si un caractere est invalide.
    """
    raise NotImplementedError("TODO")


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


def internet_checksum(data: bytes) -> int:
    """Calcule le Checksum Internet 16 bits en complement a 1 (RFC 1071)."""
    raise NotImplementedError("TODO")


def verify_internet_checksum(data: bytes, checksum: int) -> bool:
    """Retourne True si `checksum` correspond au Checksum Internet 16 bits de `data`."""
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
