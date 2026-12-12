"""Ring 04 - ex03: Couche MAC - ALOHA, Slotted ALOHA & CSMA/CD."""

from __future__ import annotations


def pure_aloha_throughput(g: float) -> float:
    """Debit efficace ALOHA pur : S = G * exp(-2 * G).

    Leve ValueError si g < 0.
    """
    raise NotImplementedError("TODO")


def slotted_aloha_throughput(g: float) -> float:
    """Debit efficace Slotted ALOHA : S = G * exp(-G).

    Leve ValueError si g < 0.
    """
    raise NotImplementedError("TODO")


def csma_cd_min_frame_bits(
    distance_m: float,
    speed_mps: float,
    bitrate_bps: float,
) -> float:
    """Taille minimale de trame Ethernet pour detecter toute collision :
      L_min = 2 * tau * D = 2 * (distance_m / speed_mps) * bitrate_bps (en bits).

    Leve ValueError si distance_m < 0, speed_mps <= 0 ou bitrate_bps <= 0.
    """
    raise NotImplementedError("TODO")


def csma_cd_efficiency(t_prop: float, t_trans: float) -> float:
    """Efficacite du canal CSMA/CD : eta = 1 / (1 + 5 * a), avec a = t_prop / t_trans.

    Leve ValueError si t_prop < 0 ou t_trans <= 0.
    """
    raise NotImplementedError("TODO")


def beb_window(collisions: int) -> tuple[int, int] | None:
    """Fenetre de contention du Binary Exponential Backoff (IEEE 802.3 / cours MAC).

    - Pour 1 <= collisions <= 15 : k = min(collisions, 10), retourne (0, 2^k - 1).
    - Pour collisions >= 16 : abandon de la transmission, retourne None.
    - Pour collisions < 1 : leve ValueError.
    """
    raise NotImplementedError("TODO")
