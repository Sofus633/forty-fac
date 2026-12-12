"""Ring 04 - ex05 (BONUS): Simulateur de Switch Ethernet (Table CAM & Aging)."""

from __future__ import annotations


class EthernetSwitch:
    """Simulateur de commutateur Ethernet couche 2 avec table CAM et vieillissement (TTL)."""

    def __init__(self, ports: list[int], ttl: float = 300.0) -> None:
        """Initialise le switch avec la liste des ports disponibles et le TTL en secondes.

        Leve ValueError si `ports` est vide ou si `ttl <= 0`.
        """
        raise NotImplementedError("TODO")

    def purge_expired(self, now: float) -> list[str]:
        """Supprime les entrees CAM expirees (now - last_seen > ttl).

        Retourne la liste triee des adresses MAC (en minuscules) supprimees.
        """
        raise NotImplementedError("TODO")

    def get_cam_table(self, now: float | None = None) -> dict[str, int]:
        """Retourne une copie de la table CAM active {mac_lower: port}.

        Si `now` est fourni, purge d'abord les entrees expirees a l'instant `now`.
        """
        raise NotImplementedError("TODO")

    def process_frame(
        self,
        ingress_port: int,
        src_mac: str,
        dst_mac: str,
        now: float,
    ) -> tuple[str, list[int]]:
        """Traite une trame arrivant sur `ingress_port` a l'instant `now`.

        Etapes :
        1. Valider que `ingress_port` est un port du switch et normaliser les MAC en minuscules.
        2. Purger les entrees expirees a l'instant `now`.
        3. Apprendre `src_mac -> (ingress_port, now)` uniquement si `src_mac` est unicast.
        4. Decider l'action pour `dst_mac` :
           - broadcast ou multicast -> ("flood", tous les ports != ingress_port tries)
           - present en table CAM sur le meme port -> ("filter", [])
           - present en table CAM sur un autre port `p` -> ("forward", [p])
           - inconnu en table CAM -> ("flood", tous les ports != ingress_port tries)
        """
        raise NotImplementedError("TODO")
