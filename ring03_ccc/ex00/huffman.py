"""Ring 03 - ex00: Compression - Huffman, Huffman canonique & LZ77."""

from __future__ import annotations


def compression_ratio(original_bits: int, compressed_bits: int) -> float:
    """Calcule le taux de compression : compressed_bits / original_bits.

    Leve ValueError si original_bits <= 0 ou compressed_bits < 0.
    """
    raise NotImplementedError("TODO")


def is_prefix_code(codes: dict[str, str]) -> bool:
    """Verifie si le dictionnaire de mots de code forme un code prefixe valide.

    Un code est prefixe si aucun mot de code n'est prefixe d'un autre,
    si tous les mots sont non vides et composes uniquement de '0' et '1',
    et s'il n'y a pas deux symboles distincts avec le meme mot de code.
    """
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


def canonical_huffman_codes(code_lengths: dict[str, int]) -> dict[str, str]:
    """Construit la table de codes de Huffman canoniques a partir des longueurs.

    Trie les symboles par (longueur, symbole), assigne 0 au premier, puis pour
    chaque symbole suivant : code = (code + 1) << (longueur - longueur_prec).
    Leve ValueError si une longueur est <= 0 ou si les longueurs depassent Kraft.
    """
    raise NotImplementedError("TODO")


def lz77_encode(
    text: str,
    window_size: int | None = None,
) -> list[tuple[int, int, str | None]]:
    """Encode `text` en triplets LZ77 (distance, length, next_char).

    Convention gloutonne sans chevauchement (TD9) :
    - Cherche le plus long prefixe du texte restant present entierement dans
      la fenetre d'historique (taille `window_size`, ou illimitee si None).
    - En cas d'egalite de longueur, prefere la plus petite distance.
    - Litteral sans correspondance : (0, 0, ch).
    - Si la correspondance atteint la fin du texte : next_char vaut None.
    - Leve ValueError si window_size is not None et window_size <= 0.
    """
    raise NotImplementedError("TODO")


def lz77_decode(tokens: list[tuple[int, int, str | None]]) -> str:
    """Decode une liste de triplets LZ77 (distance, length, next_char) en texte.

    Leve ValueError si un triplet est invalide (distance hors historique, etc.).
    """
    raise NotImplementedError("TODO")
