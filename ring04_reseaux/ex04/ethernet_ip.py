"""Ring 04 - ex04: Trames Ethernet & Sous-reseaux IPv4/CIDR (sans module ipaddress)."""

from __future__ import annotations


def parse_mac(mac: str) -> bytes:
    """Parse et valide une adresse MAC ('aa:bb:cc:dd:ee:ff' ou 'AA-BB-CC-DD-EE-FF') en 6 octets.

    Leve ValueError si le format est invalide.
    """
    raise NotImplementedError("TODO")


def classify_mac(mac: str) -> str:
    """Classifie une adresse MAC : 'broadcast', 'multicast' ou 'unicast'.

    - 'broadcast' : ff:ff:ff:ff:ff:ff
    - 'multicast' : bit de poids faible du 1er octet == 1 (hors broadcast)
    - 'unicast'   : bit de poids faible du 1er octet == 0
    """
    raise NotImplementedError("TODO")


def build_ethernet_frame(
    dst_mac: str,
    src_mac: str,
    ethertype: int,
    payload: bytes,
) -> bytes:
    """Construit une trame Ethernet II (sans FCS) :
      MAC_dst (6 o) | MAC_src (6 o) | EtherType (2 o big-endian) | payload (46..1500 o).

    Si len(payload) < 46, complete a droite avec des octets 0x00 jusqu'a 46 octets.
    Leve ValueError si len(payload) > 1500 ou si ethertype hors [0, 0xFFFF].
    """
    raise NotImplementedError("TODO")


def ip_to_int(ip: str) -> int:
    """Convertit une adresse IPv4 'a.b.c.d' en entier non signe 32 bits.

    Leve ValueError si le format ou un octet (0..255) est invalide.
    """
    raise NotImplementedError("TODO")


def int_to_ip(value: int) -> str:
    """Convertit un entier non signe 32 bits (0 <= value <= 0xFFFFFFFF) en 'a.b.c.d'.

    Leve ValueError si value est hors bornes.
    """
    raise NotImplementedError("TODO")


def cidr_info(cidr: str) -> dict:
    """Analyse une notation CIDR IPv4 'a.b.c.d/k' (0 <= k <= 32) et retourne un dict :
    {
        "network": str,
        "broadcast": str,
        "netmask": str,
        "first_host": str | None,   # None si k >= 31
        "last_host": str | None,    # None si k >= 31
        "num_hosts": int,           # max(0, 2^(32 - k) - 2)
        "prefix": int,
    }
    """
    raise NotImplementedError("TODO")


def same_subnet(ip1: str, ip2: str, prefix: int) -> bool:
    """Retourne True si ip1 et ip2 appartiennent au meme sous-reseau /prefix."""
    raise NotImplementedError("TODO")


def vlsm_allocate(base_cidr: str, host_counts: list[int]) -> list[str]:
    """Decoupe `base_cidr` en sous-reseaux disjoints par VLSM pour chaque besoin de `host_counts`.

    Algorithme :
    - Allouer les sous-reseaux du plus grand besoin d'hotes au plus petit (stable en cas d'egalite),
      a partir de l'adresse reseau de `base_cidr`, avec le plus petit bloc aligne pouvant contenir
      `h + 2` adresses (prefixe maximal <= 30).
    - Retourner la liste des chaines CIDR allouees dans l'ORDRE INITIAL de `host_counts`.
    - Lever ValueError si un besoin <= 0 ou si l'espace d'adressage de `base_cidr` est insuffisant.
    """
    raise NotImplementedError("TODO")
