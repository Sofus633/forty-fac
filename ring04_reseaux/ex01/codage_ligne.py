"""Ring 04 - ex01: Codage en ligne (NRZ, NRZI, Manchester, Manchester diff., 4B/5B)."""

from __future__ import annotations


def nrz_encode(bits: str) -> list[int]:
    """Codage NRZ polaire : '1' -> +1, '0' -> -1.

    Leve ValueError si `bits` contient un caractere autre que '0' ou '1'.
    """
    raise NotImplementedError("TODO")


def nrz_decode(signal: list[int]) -> str:
    """Decodage NRZ polaire : +1 -> '1', -1 -> '0'.

    Leve ValueError si un niveau n'est ni +1 ni -1.
    """
    raise NotImplementedError("TODO")


def nrzi_encode(bits: str, init_level: int = -1) -> list[int]:
    """Codage NRZI : '1' inverse le niveau courant, '0' maintient le niveau courant.

    Leve ValueError si init_level not in (-1, 1) ou si `bits` est invalide.
    """
    raise NotImplementedError("TODO")


def nrzi_decode(signal: list[int], init_level: int = -1) -> str:
    """Decodage NRZI : transition -> '1', maintien -> '0'."""
    raise NotImplementedError("TODO")


def manchester_encode(bits: str) -> list[int]:
    """Codage Manchester (convention IEEE 802.3) :
    - '0' -> [+1, -1] (front descendant)
    - '1' -> [-1, +1] (front montant)
    """
    raise NotImplementedError("TODO")


def manchester_decode(signal: list[int]) -> str:
    """Decodage Manchester (convention IEEE 802.3).

    Leve ValueError si la longueur est impaire ou si une paire n'est pas [+1, -1] ou [-1, +1].
    """
    raise NotImplementedError("TODO")


def diff_manchester_encode(bits: str, init_level: int = -1) -> list[int]:
    """Codage Manchester differentiel :
    - Transition systematique au milieu de chaque periode bit.
    - '0' : transition au debut de la periode bit (premier demi-bit = -prev).
    - '1' : pas de transition au debut de la periode bit (premier demi-bit = prev).
    """
    raise NotImplementedError("TODO")


def diff_manchester_decode(signal: list[int], init_level: int = -1) -> str:
    """Decodage Manchester differentiel.

    Leve ValueError si la longueur est impaire ou si une periode n'a pas de transition mediane.
    """
    raise NotImplementedError("TODO")


def encode_4b5b(bits: str) -> str:
    """Encode une chaine binaire (multiple de 4) selon la table 4B/5B standard (FDDI/Fast Ethernet).

    Leve ValueError si la longueur n'est pas multiple de 4 ou si un caractere est invalide.
    """
    raise NotImplementedError("TODO")


def decode_4b5b(encoded: str) -> str:
    """Decode une chaine binaire (longueur multiple de 5) selon la table 4B/5B standard.

    Leve ValueError si la longueur n'est pas multiple de 5 ou si un symbole 5 bits est invalide.
    """
    raise NotImplementedError("TODO")
