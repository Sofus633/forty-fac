"""Ring 03 - ex05 (BONUS): GHASH et authentification dans GF(2^128)."""

from __future__ import annotations


def gf128_mul(a: int, b: int) -> int:
    """Multiplication dans GF(2^128) = F_2[X] / (X^128 + X^7 + X^2 + X + 1).

    Convention polynomiale standard du cours (TD5) :
    - Le bit k de l'entier represente le coefficient de X^k (0 <= k < 128).
    - P = (1 << 128) | 0x87.
    """
    raise NotImplementedError("TODO")


def ghash_blocks(h: int, blocks: list[int]) -> int:
    """Calcule GHASH sur une liste de blocs 128 bits :

      Y_0 = 0
      Y_i = gf128_mul(Y_{i-1} ^ X_i, h)
    """
    raise NotImplementedError("TODO")


def ghash(h: int, aad: bytes, ciphertext: bytes) -> int:
    """Calcule GHASH(h, aad, ciphertext) :

    1. Padder `aad` et `ciphertext` a droite avec des octets 0x00 jusqu'a un multiple de 16 octets.
    2. Decouper chaque tampon en blocs de 16 octets convertis en entiers 128 bits big-endian.
    3. Ajouter le bloc final de longueurs en bits :
         len_block = ((len(aad) * 8) << 64) | (len(ciphertext) * 8)
    4. Appliquer ghash_blocks(h, all_blocks).
    """
    raise NotImplementedError("TODO")


def verify_ghash_tag(
    h: int,
    aad: bytes,
    ciphertext: bytes,
    s_mask: int,
    tag: int,
) -> bool:
    """Verifie l'integrite d'un tag GCM simplifie : tag == (ghash(h, aad, ciphertext) ^ s_mask)."""
    raise NotImplementedError("TODO")
