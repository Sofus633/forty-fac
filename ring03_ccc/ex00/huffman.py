"""Ring 03 - ex00: Theorie de l'information et codage de Huffman."""

from __future__ import annotations


def shannon_entropy(freqs: dict[str, int]) -> float:
    """Calcule l'entropie de Shannon H(S) en bits par symbole.

    Les symboles de frequence <= 0 sont ignores.
    Retourne 0.0 si le dictionnaire est vide ou si la somme des frequences est nulle.
    """
    raise NotImplementedError("TODO")


def is_prefix_code(codes: dict[str, str]) -> bool:
    """Verifie si le dictionnaire de mots de code forme un code prefixe valide.

    Un code est prefixe si aucun mot de code n'est prefixe d'un autre,
    si tous les mots sont non vides et composes uniquement de '0' et '1',
    et s'il n'y a pas deux symboles distincts avec le meme mot de code.
    """
    raise NotImplementedError("TODO")


def kraft_sum(code_lengths: list[int]) -> float:
    """Calcule la somme de Kraft-McMillan : sum(2^(-l) pour l dans code_lengths)."""
    raise NotImplementedError("TODO")


def average_code_length(freqs: dict[str, int], codes: dict[str, str]) -> float:
    """Calcule la longueur moyenne ponderee sum(p(s) * len(codes[s])).

    Retourne 0.0 si la somme des frequences positives est nulle.
    """
    raise NotImplementedError("TODO")


def build_huffman_codes(text: str) -> dict[str, str]:
    """Construit un code binaire de Huffman optimal pour le texte donne.

    Cas limites :
    - text == "" -> {}
    - un seul symbole distinct -> {symbole: "0"}
    """
    raise NotImplementedError("TODO")


def huffman_encode(text: str, codes: dict[str, str]) -> str:
    """Encode `text` en chaine binaire ('0'/'1') a l'aide de `codes`."""
    raise NotImplementedError("TODO")


def huffman_decode(bitstring: str, codes: dict[str, str]) -> str:
    """Decode `bitstring` en texte original a l'aide du code prefixe `codes`.

    Leve ValueError si `bitstring` ne peut pas etre decode proprement.
    """
    raise NotImplementedError("TODO")
