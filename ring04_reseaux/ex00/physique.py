"""Ring 04 - ex00: Couche Physique - Nyquist, Shannon, Bauds & Latences."""

from __future__ import annotations


def db_to_linear(snr_db: float) -> float:
    """Convertit un rapport Signal/Bruit en decibels (dB) vers S/B = 10^(dB/10)."""
    raise NotImplementedError("TODO")


def linear_to_db(snr_linear: float) -> float:
    """Convertit un rapport Signal/Bruit lineaire S/B (> 0) en decibels : 10 * log10(S/B).

    Leve ValueError si snr_linear <= 0.
    """
    raise NotImplementedError("TODO")


def nyquist_bitrate(bandwidth_hz: float, levels: int) -> float:
    """Debit binaire maximal sans bruit (Nyquist) : D_max = 2 * W * log2(V) en bit/s.

    Leve ValueError si bandwidth_hz < 0 ou levels < 2.
    """
    raise NotImplementedError("TODO")


def shannon_capacity(bandwidth_hz: float, snr_db: float) -> float:
    """Capacite maximale avec bruit (Shannon) : C = W * log2(1 + S/B) en bit/s.

    snr_db est donne en decibels. Leve ValueError si bandwidth_hz < 0.
    """
    raise NotImplementedError("TODO")


def modulation_rate(bitrate_bps: float, levels: int) -> float:
    """Rapidite de modulation R = D / log2(V) en bauds (TD2 Ex. 2-5).

    Leve ValueError si bitrate_bps < 0 ou levels < 2.
    """
    raise NotImplementedError("TODO")


def bitrate_from_bauds(bauds: float, levels: int) -> float:
    """Debit binaire D = R * log2(V) en bit/s a partir de la rapidite en bauds (TD2 Ex. 2-5).

    Leve ValueError si bauds < 0 ou levels < 2.
    """
    raise NotImplementedError("TODO")


def transmission_time(frame_bits: int, bitrate_bps: float) -> float:
    """Temps de transmission (emission) T_trans = L / D en secondes.

    Leve ValueError si frame_bits < 0 ou bitrate_bps <= 0.
    """
    raise NotImplementedError("TODO")


def propagation_time(distance_m: float, speed_mps: float) -> float:
    """Temps de propagation T_prop = d / v en secondes.

    Leve ValueError si distance_m < 0 ou speed_mps <= 0.
    """
    raise NotImplementedError("TODO")


def total_delivery_time(
    frame_bits: int,
    bitrate_bps: float,
    distance_m: float,
    speed_mps: float,
) -> float:
    """Temps total d'acheminement d'une trame : T_trans + T_prop (en secondes)."""
    raise NotImplementedError("TODO")
