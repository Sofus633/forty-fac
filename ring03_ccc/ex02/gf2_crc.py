"""Ring 03 - ex02: Corps finis GF(2^n) et CRC."""

from __future__ import annotations


def poly_add(a: int, b: int) -> int:
    """Addition de deux polynomes dans F_2[X] (representation bitmask)."""
    raise NotImplementedError("TODO")


def poly_mul(a: int, b: int) -> int:
    """Multiplication sans retenue (carry-less) de deux polynomes dans F_2[X]."""
    raise NotImplementedError("TODO")


def poly_divmod(a: int, b: int) -> tuple[int, int]:
    """Division euclidienne dans F_2[X] : retourne (quotient, reste) avec deg(reste) < deg(b).

    Leve ZeroDivisionError si b == 0.
    """
    raise NotImplementedError("TODO")


def gf256_mul(a: int, b: int, mod: int = 0x11B) -> int:
    """Multiplication dans GF(2^8) modulo le polynome irreductible `mod` (defaut AES 0x11B)."""
    raise NotImplementedError("TODO")


def gf256_inv(a: int, mod: int = 0x11B) -> int:
    """Inverse multiplicatif de `a` dans GF(2^8) modulo `mod`.

    Leve ZeroDivisionError si a == 0.
    """
    raise NotImplementedError("TODO")


def crc_compute(message: int, generator: int) -> int:
    """Calcule le reste CRC R = (X^r * message) mod generator dans F_2[X].

    r = generator.bit_length() - 1 (degre de generator).
    Leve ValueError si generator <= 1.
    """
    raise NotImplementedError("TODO")


def crc_verify(frame: int, generator: int) -> bool:
    """Retourne True si `frame` est divisible par `generator` dans F_2[X].

    Leve ValueError si generator <= 1.
    """
    raise NotImplementedError("TODO")
