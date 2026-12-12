"""Ring 03 - ex01: Codes correcteurs lineaires, Hamming(7,4) et SECDED."""

from __future__ import annotations


def hamming_distance(a: str, b: str) -> int:
    """Calcule la distance de Hamming entre deux chaines binaires de meme longueur.

    Leve ValueError si len(a) != len(b).
    """
    raise NotImplementedError("TODO")


def min_distance(codewords: list[str]) -> int:
    """Retourne la distance minimale d_min d'un code (au moins 2 mots de code).

    Leve ValueError si len(codewords) < 2 ou si les longueurs different.
    """
    raise NotImplementedError("TODO")


def code_capabilities(d_min: int) -> tuple[int, int]:
    """Retourne (erreurs_detectables, erreurs_corrigibles) = (d_min - 1, (d_min - 1) // 2).

    Leve ValueError si d_min < 1.
    """
    raise NotImplementedError("TODO")


def hamming74_encode(data_bits: list[int]) -> list[int]:
    """Encode 4 bits de donnees [d1, d2, d3, d4] en mot de Hamming(7,4).

    Positions 1..7 : [p1, p2, d1, p4, d2, d3, d4]
      p1 = d1 ^ d2 ^ d4
      p2 = d1 ^ d3 ^ d4
      p4 = d2 ^ d3 ^ d4

    Leve ValueError si len(data_bits) != 4 ou si un bit n'est pas 0 ou 1.
    """
    raise NotImplementedError("TODO")


def hamming74_syndrome(received: list[int]) -> int:
    """Calcule le syndrome entier (0..7) d'un mot recu de 7 bits [r1..r7].

      s1 = r1 ^ r3 ^ r5 ^ r7
      s2 = r2 ^ r3 ^ r6 ^ r7
      s4 = r4 ^ r5 ^ r6 ^ r7
      syndrome = s1 + 2 * s2 + 4 * s4

    Leve ValueError si len(received) != 7 ou si un bit n'est pas 0 ou 1.
    """
    raise NotImplementedError("TODO")


def hamming74_decode(received: list[int]) -> tuple[list[int], int]:
    """Corrige au plus 1 erreur sur un mot Hamming(7,4) et retourne ([d1, d2, d3, d4], error_pos).

    error_pos vaut 0 s'il n'y a aucune erreur, sinon la position 1..7 du bit corrige.
    Ne doit pas modifier la liste `received` en place.
    """
    raise NotImplementedError("TODO")


def secded_diagnose(syndrome: int, global_parity: int) -> str:
    """Diagnostic SECDED a partir du syndrome et de la parite globale (0 ou 1).

    Retourne l'une des chaines suivantes :
    - "OK"                si syndrome == 0 et global_parity == 0
    - "SINGLE_DATA_ERROR" si syndrome != 0 et global_parity == 1
    - "PARITY_BIT_ERROR"  si syndrome == 0 et global_parity == 1
    - "DOUBLE_ERROR"      si syndrome != 0 et global_parity == 0
    """
    raise NotImplementedError("TODO")
