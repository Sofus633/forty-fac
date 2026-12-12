"""Ring 03 - ex04: Cryptosysteme RSA pedagogique (cles Carmichael, chiffrement, signature)."""

from __future__ import annotations


def is_prime(n: int) -> bool:
    """Test de primalite exact pour les entiers usuels (et Miller-Rabin / deterministe)."""
    raise NotImplementedError("TODO")


def rsa_keygen(p: int, q: int, e: int) -> tuple[int, int, int]:
    """Genere les cles RSA (n, e, d) selon la convention Carmichael du cours :

      n = p * q
      lambda(n) = lcm(p - 1, q - 1)
      d = e^(-1) mod lambda(n)  avec 0 < d < lambda(n)

    Leve ValueError si p ou q n'est pas premier, si p == q, ou si gcd(e, lambda(n)) != 1.
    """
    raise NotImplementedError("TODO")


def rsa_encrypt_int(m: int, e: int, n: int) -> int:
    """Chiffre un entier m (0 <= m < n) : c = m^e mod n.

    Leve ValueError si m < 0 ou m >= n.
    """
    raise NotImplementedError("TODO")


def rsa_decrypt_int(c: int, d: int, n: int) -> int:
    """Dechiffre un entier c (0 <= c < n) : m = c^d mod n.

    Leve ValueError si c < 0 ou c >= n.
    """
    raise NotImplementedError("TODO")


def rsa_encrypt_bytes(data: bytes, e: int, n: int) -> list[int]:
    """Chiffre `data` octet par octet avec (n, e) (requiert n > 255)."""
    raise NotImplementedError("TODO")


def rsa_decrypt_bytes(cipher_blocks: list[int], d: int, n: int) -> bytes:
    """Dechiffre une liste de blocs entiers en bytes."""
    raise NotImplementedError("TODO")


def rsa_sign(msg_hash: int, d: int, n: int) -> int:
    """Calcule la signature RSA pedagogique s = (msg_hash mod n)^d mod n."""
    raise NotImplementedError("TODO")


def rsa_verify(msg_hash: int, signature: int, e: int, n: int) -> bool:
    """Verifie une signature RSA pedagogique : (signature^e mod n) == (msg_hash mod n)."""
    raise NotImplementedError("TODO")
