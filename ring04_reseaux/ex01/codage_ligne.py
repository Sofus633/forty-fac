"""Ring 04 - ex01: Codage en ligne (NRZ, RZ, NRZI, Manchester, Manchester diff., Miller)."""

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


def rz_encode(bits: str) -> list[int]:
    """Codage RZ (Return to Zero, Cours2 p. 30) : '1' -> [+1, 0], '0' -> [-1, 0].

    Leve ValueError si `bits` contient un caractere autre que '0' ou '1'.
    """
    raise NotImplementedError("TODO")


def rz_decode(signal: list[int]) -> str:
    """Decodage RZ (Cours2 p. 30) : [+1, 0] -> '1', [-1, 0] -> '0'.

    Leve ValueError si la longueur est impaire ou si une paire est invalide.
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
    """Codage Manchester (convention IEEE 802.3, Cours2 p. 33) :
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
    """Codage Manchester differentiel (Cours2 p. 34) :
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


def miller_encode(bits: str, init_level: int = 1) -> list[int]:
    """Codage de Miller (Delay Modulation, Cours2 p. 32) :
    - '1' : pas de transition au debut, transition au milieu ([prev, -prev]).
    - '0' : pas de transition au milieu ; transition au debut uniquement si le bit
      precedent etait aussi '0'.
    Leve ValueError si init_level not in (-1, 1) ou si `bits` est invalide.
    """
    raise NotImplementedError("TODO")


def miller_decode(signal: list[int], init_level: int = 1) -> str:
    """Decodage de Miller (Cours2 p. 32).

    Leve ValueError si la longueur est impaire, si init_level est invalide,
    ou si le signal ne respecte pas les regles de transition de Miller.
    """
    raise NotImplementedError("TODO")
