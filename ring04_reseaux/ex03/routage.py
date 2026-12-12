"""Ring 04 - ex03: IPv4/CIDR, Tables de Routage & Vecteur de Distance."""

from __future__ import annotations


def ip_to_int(ip: str) -> int:
    """Convertit une adresse IPv4 pointee ('a.b.c.d') en entier non signe 32 bits.

    INTERDICTION d'importer le module `ipaddress`.
    Leve ValueError si la chaine n'est pas une adresse IPv4 valide.
    """
    raise NotImplementedError("TODO")


def int_to_ip(value: int) -> str:
    """Convertit un entier 32 bits (0 <= value <= 0xFFFFFFFF) en adresse IPv4 pointee.

    Leve ValueError si value est hors bornes.
    """
    raise NotImplementedError("TODO")


def cidr_info(cidr: str) -> dict:
    """Analyse un bloc CIDR IPv4 (ex: '192.168.10.77/26') sans `ipaddress`.

    Retourne un dictionnaire contenant :
    - 'network': adresse reseau (str)
    - 'broadcast': adresse de diffusion (str)
    - 'netmask': masque reseau (str)
    - 'first_host': premiere adresse hote (str ou None pour /31 et /32)
    - 'last_host': derniere adresse hote (str ou None pour /31 et /32)
    - 'num_hosts': nombre d'hotes adressables (int, 0 pour /31 et /32)
    - 'prefix': longueur de prefixe (int, 0..32)
    """
    raise NotImplementedError("TODO")


def same_subnet(ip1: str, ip2: str, prefix: int) -> bool:
    """Retourne True si ip1 et ip2 appartiennent au meme sous-reseau /prefix."""
    raise NotImplementedError("TODO")


def route_lookup(ip: str, table: list[tuple[str, str, str]]) -> tuple[str, str] | None:
    """Recherche de route par plus long prefixe (Longest Prefix Match).

    `table` est une liste d'entrees `(cidr_or_star, next_hop, iface)` ou
    `cidr_or_star` peut valoir '*' ou '0.0.0.0/0' pour la route par defaut.
    Retourne `(next_hop, iface)` de la route la plus specifique, ou None.
    """
    raise NotImplementedError("TODO")


def distance_vector(
    graph: dict[str, dict[str, int]],
) -> dict[str, dict[str, tuple[int, str | None]]]:
    """Algorithme de routage a vecteur de distance (Bellman-Ford, TD5).

    `graph` decrit les liens directs `{routeur: {voisin: cout}}`.
    Converge jusqu'au point fixe et retourne `{routeur: {dest: (cout, next_hop)}}`
    avec `(0, None)` pour `dest == routeur` (en cas d'egalite de cout, prefere
    le voisin lexicographiquement minimal).
    """
    raise NotImplementedError("TODO")
