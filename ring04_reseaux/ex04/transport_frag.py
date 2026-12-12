"""Ring 04 - ex04: Ethernet, Fragmentation IPv4, UDP & TCP."""

from __future__ import annotations


def parse_mac(mac: str) -> bytes:
    """Parse une adresse MAC ('aa:bb:cc:dd:ee:ff' ou 'aa-bb-cc-dd-ee-ff') en 6 octets.

    Leve ValueError si le format est invalide.
    """
    raise NotImplementedError("TODO")


def is_broadcast_mac(mac: str) -> bool:
    """Retourne True si `mac` est l'adresse de broadcast Ethernet (ff:ff:ff:ff:ff:ff).

    Leve ValueError si `mac` n'est pas une adresse MAC valide.
    """
    raise NotImplementedError("TODO")


def build_ethernet_frame(
    dst_mac: str,
    src_mac: str,
    ethertype: int,
    payload: bytes,
) -> bytes:
    """Construit une trame Ethernet II (hors preambule et FCS) :
    dst_mac (6 o) | src_mac (6 o) | ethertype (2 o big-endian) | payload (46..1500 o).

    Si len(payload) < 46, padde a droite avec des octets 0x00 jusqu'a 46 octets.
    Leve ValueError si len(payload) > 1500 ou si ethertype hors [0, 0xFFFF].
    """
    raise NotImplementedError("TODO")


def build_udp_header(src_port: int, dst_port: int, payload_len: int) -> dict[str, int]:
    """Construit les champs d'un en-tete UDP (8 octets, td_transport_udp.pdf).

    Retourne {'src_port': ..., 'dst_port': ..., 'length': 8 + payload_len, 'header_len': 8}.
    Leve ValueError si un port est hors [0, 65535] ou payload_len hors [0, 65527].
    """
    raise NotImplementedError("TODO")


def ipv4_fragment(
    payload_len: int,
    mtu: int = 1500,
    ip_header_len: int = 20,
) -> list[dict[str, int]]:
    """Calcule la fragmentation IPv4 d'une charge utile de `payload_len` octets.

    Chaque fragment est un dict :
    {'offset_units': int, 'mf': 0 | 1, 'data_len': int, 'total_len': int}
    avec taille maximale de donnees par fragment multiple de 8 :
    ((mtu - ip_header_len) // 8) * 8.
    Leve ValueError si payload_len < 0, ip_header_len < 20, ip_header_len % 4 != 0,
    ou mtu < ip_header_len + 8.
    """
    raise NotImplementedError("TODO")


def tcp_segment_plan(
    data_len: int,
    mss: int = 1460,
    client_isn: int = 10000,
    server_isn: int = 3030,
) -> dict:
    """Planifie les numeros de sequence/ACK TCP (3-way handshake + donnees, TD7 Q2 & Q5).

    Retourne :
    {
        'handshake': {
            'syn': {'seq': client_isn},
            'syn_ack': {'seq': server_isn, 'ack': client_isn + 1},
            'ack': {'seq': client_isn + 1, 'ack': server_isn + 1},
        },
        'segments': [(seq, ack, length), ...],
        'final_ack': client_isn + 1 + data_len,
    }
    Leve ValueError si data_len < 0, mss <= 0, client_isn < 0 ou server_isn < 0.
    """
    raise NotImplementedError("TODO")
