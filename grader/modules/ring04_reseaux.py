"""Moulinette grader plugin for Ring 04: Reseaux (Couches Basses)."""

from __future__ import annotations

import ast
import json
import subprocess
import sys
import textwrap
import time
from pathlib import Path
from typing import Dict, List, Tuple

from grader.types import (
    ExerciseGradeResult,
    ExerciseSpec,
    ModuleSpec,
    TestCaseResult,
)

MODULE_ID = "ring04_reseaux"
MODULE_DIR = "ring04_reseaux"
TIMEOUT_SECONDS = 10

FORBIDDEN_IMPORTS = {
    "ipaddress",
    "scapy",
    "netaddr",
    "zlib",
    "binascii",
}

EXERCISES: List[ExerciseSpec] = [
    ExerciseSpec(
        ex_id="ex00",
        title="Couche Physique : Debits, Nyquist, Shannon & Latences",
        files=["ex00/physique.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Conversion dB : S/B = 10**(snr_db / 10) et snr_db = 10 * math.log10(snr_linear).",
            "Nyquist : 2 * W * math.log2(V) ; Shannon : W * math.log2(1 + db_to_linear(snr_db)).",
            "T_trans = L / D, T_prop = d / v, total = T_trans + T_prop, BDP = D * RTT. Validez les bornes (ValueError).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Codage en Ligne (NRZ, NRZI, Manchester, 4B/5B)",
        files=["ex01/codage_ligne.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Manchester IEEE 802.3 : '0' -> [+1, -1], '1' -> [-1, +1]. Chaque bit produit 2 echantillons.",
            "Manchester differentiel : '0' inverse au debut [-prev, prev], '1' maintient au debut [prev, -prev] ; mettez a jour prev avec le second demi-bit.",
            "Pour 4B/5B, definissez le dictionnaire des 16 nibbles et son inverse ; verifiez la divisibilite par 4 (ou 5).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Couche Liaison : Framing HDLC, Parite 2D, Checksum & CRC",
        files=["ex02/liaison.py"],
        points=20,
        is_bonus=False,
        hints=[
            "HDLC : comptez les '1' consecutifs ; apres 5 '1', inserez '0' (stuff) ou sautez le '0' suivant (destuff, ValueError si c'est un '1').",
            "Parite 2D : une erreur unique produit exactement 1 ligne impaire et 1 colonne impaire ; l'intersection (r, c) est le bit errone.",
            "Checksum Internet (RFC 1071) : paddez avec b'\\x00' si longueur impaire, sommez les mots 16 bits big-endian, repliez les retenues (s & 0xFFFF) + (s >> 16), puis (~s) & 0xFFFF.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex03",
        title="Couche MAC : ALOHA & CSMA/CD",
        files=["ex03/mac_layer.py"],
        points=20,
        is_bonus=False,
        hints=[
            "ALOHA pur : g * math.exp(-2 * g) ; Slotted ALOHA : g * math.exp(-g).",
            "CSMA/CD : L_min = 2 * (distance_m / speed_mps) * bitrate_bps ; efficacite = 1 / (1 + 5 * (t_prop / t_trans)).",
            "BEB : pour 1 <= n <= 15, k = min(n, 10) et fenetre (0, (1 << k) - 1) ; pour n >= 16, retournez None.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex04",
        title="Trames Ethernet & Sous-reseaux IPv4/CIDR",
        files=["ex04/ethernet_ip.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Sans ipaddress : le masque /k sur 32 bits vaut (0xFFFFFFFF << (32 - k)) & 0xFFFFFFFF (ou 0 si k == 0).",
            "network = ip_int & mask ; broadcast = network | (~mask & 0xFFFFFFFF) ; pour k >= 31, first_host = last_host = None et num_hosts = 0.",
            "Pour VLSM, triez les indices par besoin decroissant (tri stable), calculez block_size = 1 << max(2, (h + 2 - 1).bit_length()), allouez sequentiellement puis replacez dans l'ordre initial.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex05",
        title="Simulateur de Switch Ethernet & Table CAM (BONUS)",
        files=["ex05/switch_sim.py"],
        points=25,
        is_bonus=True,
        hints=[
            "Stockez la table CAM sous forme {mac_lower: (port, last_seen)}. Une entree expire si (now - last_seen) > self.ttl.",
            "Normalisez toujours les MAC en minuscules et n'apprenez jamais une MAC source broadcast ou multicast (premier octet impair).",
            "Decision : dst broadcast/multicast ou inconnue -> ('flood', ports != ingress tries) ; connue sur meme port -> ('filter', []) ; connue sur autre port p -> ('forward', [p]).",
        ],
    ),
]

EXERCISE_MAP: Dict[str, ExerciseSpec] = {ex.ex_id: ex for ex in EXERCISES}


def _check_ast(source_path: Path) -> Tuple[str | None, str]:
    """Check syntax and forbidden imports via AST."""
    try:
        source = source_path.read_text(encoding="utf-8")
    except OSError as exc:
        return "MISSING_FILE", f"Cannot read file: {exc}"

    try:
        tree = ast.parse(source, filename=str(source_path))
    except SyntaxError as exc:
        return "COMPILE_ERROR", f"SyntaxError line {exc.lineno}: {exc.msg}"

    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                top = alias.name.split(".")[0]
                if top in FORBIDDEN_IMPORTS:
                    return "FORBIDDEN", f"Forbidden import: '{alias.name}' (line {node.lineno})"
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                top = node.module.split(".")[0]
                if top in FORBIDDEN_IMPORTS:
                    return "FORBIDDEN", f"Forbidden import: 'from {node.module}' (line {node.lineno})"
        elif isinstance(node, ast.Call):
            func_name = None
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                func_name = node.func.attr
            if func_name in ("__import__", "import_module") and node.args:
                arg0 = node.args[0]
                if isinstance(arg0, ast.Constant) and isinstance(arg0.value, str):
                    top = arg0.value.split(".")[0]
                    if top in FORBIDDEN_IMPORTS:
                        return "FORBIDDEN", f"Forbidden dynamic import: '{arg0.value}' (line {node.lineno})"

    return None, ""


_RUNNER_SCRIPT = textwrap.dedent(
    r"""
    import importlib.util
    import json
    import math
    import sys
    import traceback

    ex_id = sys.argv[1]
    file_path = sys.argv[2]

    spec = importlib.util.spec_from_file_location("student_mod", file_path)
    if spec is None or spec.loader is None:
        print(json.dumps({"fatal": "COMPILE_ERROR", "trace": "Unable to load module spec"}))
        sys.exit(0)

    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except NotImplementedError as exc:
        print(json.dumps({"fatal": "NOT_IMPLEMENTED", "trace": str(exc)}))
        sys.exit(0)
    except Exception:
        print(json.dumps({"fatal": "CRASH", "trace": traceback.format_exc()}))
        sys.exit(0)

    results = []

    def run_test(name, fn):
        try:
            fn()
            results.append({"name": name, "passed": True, "status": "OK", "message": "", "expected": "", "got": ""})
        except NotImplementedError as exc:
            results.append({"name": name, "passed": False, "status": "NOT_IMPLEMENTED", "message": str(exc) or "Not implemented", "expected": "", "got": ""})
        except AssertionError as exc:
            results.append({"name": name, "passed": False, "status": "KO", "message": str(exc), "expected": "", "got": ""})
        except Exception:
            results.append({"name": name, "passed": False, "status": "CRASH", "message": traceback.format_exc(limit=4), "expected": "", "got": ""})

    def assert_eq(got, expected, label=""):
        if got != expected:
            prefix = f"{label}: " if label else ""
            raise AssertionError(f"{prefix}expected {expected!r}, got {got!r}")

    def assert_close(got, expected, tol=1e-5, label=""):
        if not isinstance(got, (int, float)) or abs(got - expected) > tol:
            prefix = f"{label}: " if label else ""
            raise AssertionError(f"{prefix}expected ~{expected!r} (tol={tol}), got {got!r}")

    def assert_raises(exc_type, fn, *args, **kwargs):
        try:
            res = fn(*args, **kwargs)
        except exc_type:
            return
        raise AssertionError(f"expected {exc_type.__name__} to be raised, got {res!r}")

    # ---------------- ex00: Couche Physique ----------------
    if ex_id == "ex00":
        def t_db_conversions():
            assert_close(mod.db_to_linear(0), 1.0)
            assert_close(mod.db_to_linear(10), 10.0)
            assert_close(mod.db_to_linear(30), 1000.0)
            assert_close(mod.db_to_linear(-3), 10 ** (-0.3), tol=1e-6)
            assert_close(mod.linear_to_db(1.0), 0.0)
            assert_close(mod.linear_to_db(100.0), 20.0)
            assert_close(mod.linear_to_db(1000.0), 30.0)
            assert_raises(ValueError, mod.linear_to_db, 0)
            assert_raises(ValueError, mod.linear_to_db, -5.0)

        def t_nyquist_shannon():
            assert_close(mod.nyquist_bitrate(3000, 2), 6000.0, label="Cours2 Nyquist 3000Hz V=2")
            assert_close(mod.nyquist_bitrate(3000, 16), 24000.0, label="Nyquist V=16")
            assert_close(mod.shannon_capacity(3100, 30), 3100 * math.log2(1001), tol=1e-3, label="Cours2 phone line")
            assert_close(mod.shannon_capacity(1e6, 0), 1e6, tol=1e-3, label="SNR 0dB -> S/B=1")
            assert_raises(ValueError, mod.nyquist_bitrate, -100, 2)
            assert_raises(ValueError, mod.nyquist_bitrate, 1000, 1)
            assert_raises(ValueError, mod.shannon_capacity, -10, 20)

        def t_delays_bdp():
            assert_close(mod.transmission_time(12000, 10e6), 0.0012, tol=1e-9)
            assert_close(mod.propagation_time(2000, 2e8), 1e-5, tol=1e-12)
            assert_close(mod.total_delivery_time(12000, 10e6, 2000, 2e8), 0.00121, tol=1e-9)
            assert_close(mod.bandwidth_delay_product(100e6, 0.05), 5e6, tol=1e-3)
            assert_raises(ValueError, mod.transmission_time, -1, 1000)
            assert_raises(ValueError, mod.transmission_time, 100, 0)
            assert_raises(ValueError, mod.propagation_time, -1, 2e8)
            assert_raises(ValueError, mod.propagation_time, 100, 0)
            assert_raises(ValueError, mod.bandwidth_delay_product, -1, 0.1)

        run_test("db_linear_conversions", t_db_conversions)
        run_test("nyquist_shannon", t_nyquist_shannon)
        run_test("delays_and_bdp", t_delays_bdp)

    # ---------------- ex01: Codage en ligne ----------------
    elif ex_id == "ex01":
        def t_nrz_nrzi():
            assert_eq(mod.nrz_encode("10110"), [1, -1, 1, 1, -1])
            assert_eq(mod.nrz_decode([1, -1, 1, 1, -1]), "10110")
            assert_eq(mod.nrz_encode(""), [])
            assert_eq(mod.nrz_decode([]), "")
            assert_raises(ValueError, mod.nrz_encode, "102")
            assert_raises(ValueError, mod.nrz_decode, [1, 0, -1])

            assert_eq(mod.nrzi_encode("10110", init_level=-1), [1, 1, -1, 1, 1])
            assert_eq(mod.nrzi_decode([1, 1, -1, 1, 1], init_level=-1), "10110")
            assert_eq(mod.nrzi_encode("0101", init_level=1), [1, -1, -1, 1])
            assert_eq(mod.nrzi_decode([1, -1, -1, 1], init_level=1), "0101")
            assert_raises(ValueError, mod.nrzi_encode, "10", init_level=0)

        def t_manchester():
            assert_eq(mod.manchester_encode("0101"), [1, -1, -1, 1, 1, -1, -1, 1])
            assert_eq(mod.manchester_decode([1, -1, -1, 1, 1, -1, -1, 1]), "0101")
            assert_raises(ValueError, mod.manchester_decode, [1, -1, 1])
            assert_raises(ValueError, mod.manchester_decode, [1, 1])

        def t_diff_manchester():
            # init=-1:
            # '0' -> transition at start -> [1, -1], end=-1
            # '1' -> no transition at start -> [-1, 1], end=1
            # '1' -> no transition at start -> [1, -1], end=-1
            # '0' -> transition at start -> [1, -1], end=-1
            sig = mod.diff_manchester_encode("0110", init_level=-1)
            assert_eq(sig, [1, -1, -1, 1, 1, -1, 1, -1])
            assert_eq(mod.diff_manchester_decode(sig, init_level=-1), "0110")
            sig2 = mod.diff_manchester_encode("101001", init_level=1)
            assert_eq(mod.diff_manchester_decode(sig2, init_level=1), "101001")
            assert_raises(ValueError, mod.diff_manchester_decode, [1, 1], init_level=-1)
            assert_raises(ValueError, mod.diff_manchester_decode, [1, -1, 1], init_level=-1)

        def t_4b5b():
            all_4b = "".join(f"{i:04b}" for i in range(16))
            expected_5b = (
                "11110" "01001" "10100" "10101"
                "01010" "01011" "01110" "01111"
                "10010" "10011" "10110" "10111"
                "11010" "11011" "11100" "11101"
            )
            enc = mod.encode_4b5b(all_4b)
            assert_eq(enc, expected_5b, "all 16 4B/5B symbols")
            assert_eq(mod.decode_4b5b(enc), all_4b, "4B/5B round-trip")
            assert_raises(ValueError, mod.encode_4b5b, "101")
            assert_raises(ValueError, mod.decode_4b5b, "00000")
            assert_raises(ValueError, mod.decode_4b5b, "1111")

        run_test("nrz_and_nrzi", t_nrz_nrzi)
        run_test("manchester_ieee802_3", t_manchester)
        run_test("diff_manchester", t_diff_manchester)
        run_test("4b5b_table", t_4b5b)

    # ---------------- ex02: Couche Liaison ----------------
    elif ex_id == "ex02":
        def t_hdlc():
            s = "01111110111110"
            stuffed = mod.hdlc_bit_stuff(s)
            assert_eq(stuffed, "0111110101111100", "HDLC bit-stuff")
            assert_eq(mod.hdlc_bit_destuff(stuffed), s, "HDLC destuff round-trip")
            assert_eq(mod.hdlc_bit_stuff("1111111111"), "111110111110")
            assert_eq(mod.hdlc_bit_destuff("111110111110"), "1111111111")
            assert_raises(ValueError, mod.hdlc_bit_destuff, "01111110")
            assert_raises(ValueError, mod.hdlc_bit_stuff, "012")

        def t_parity2d():
            # Cours3_erreurs example: E, V, A (7-bit ASCII)
            data = [
                [1, 0, 1, 0, 0, 0, 1],
                [0, 1, 1, 0, 1, 0, 1],
                [1, 0, 0, 0, 0, 0, 1],
            ]
            orig_snap = [row[:] for row in data]
            enc = mod.parity2d_encode(data)
            assert_eq(data, orig_snap, "input matrix must not be mutated")
            assert_eq(len(enc), 4)
            assert_eq(len(enc[0]), 8)
            assert_eq(enc[0], [1, 0, 1, 0, 0, 0, 1, 1], "row 0 VRC")
            assert_eq(enc[1], [0, 1, 1, 0, 1, 0, 1, 0], "row 1 VRC")
            assert_eq(enc[2], [1, 0, 0, 0, 0, 0, 1, 0], "row 2 VRC")
            assert_eq(enc[3], [0, 1, 0, 0, 1, 0, 1, 1], "LRC row")

            dec, err = mod.parity2d_correct(enc)
            assert_eq((dec, err), (data, None), "clean matrix")

            # Flip 1 bit in payload
            noisy = [row[:] for row in enc]
            noisy[1][4] ^= 1
            dec2, err2 = mod.parity2d_correct(noisy)
            assert_eq((dec2, err2), (data, (1, 4)), "1-bit payload error corrected")

            # Flip 1 bit in parity corner
            noisy_p = [row[:] for row in enc]
            noisy_p[3][7] ^= 1
            dec3, err3 = mod.parity2d_correct(noisy_p)
            assert_eq((dec3, err3), (data, (3, 7)), "1-bit parity error corrected")

            # 2-bit error in same row -> uncorrectable
            dbl = [row[:] for row in enc]
            dbl[0][0] ^= 1
            dbl[0][1] ^= 1
            assert_raises(ValueError, mod.parity2d_correct, dbl)

        def t_internet_checksum():
            # RFC 1071 standard IPv4 header example:
            # 4500 0073 0000 4000 4011 0000 c0a8 0001 c0a8 00c7 -> checksum 0xb861
            hdr = bytes.fromhex("450000730000400040110000c0a80001c0a800c7")
            cs = mod.internet_checksum(hdr)
            assert_eq(cs, 0xB861, "RFC 1071 IPv4 header checksum")
            assert_eq(mod.verify_internet_checksum(hdr, 0xB861), True)
            assert_eq(mod.verify_internet_checksum(hdr, 0xB860), False)
            # Odd length payload
            odd = b"ABC"
            cs_odd = mod.internet_checksum(odd)
            # 0x4142 + 0x4300 = 0x8442 -> ~0x8442 & 0xFFFF = 0x7BBD
            assert_eq(cs_odd, 0x7BBD, "odd-length checksum")
            assert_eq(mod.verify_internet_checksum(odd, 0x7BBD), True)

        def t_crc():
            frame = mod.crc_encode("1101011011", "10011")
            assert_eq(frame, "11010110111110", "CRC encode")
            assert_eq(mod.crc_check(frame, "10011"), True, "CRC check valid")
            flipped = frame[:5] + ("1" if frame[5] == "0" else "0") + frame[6:]
            assert_eq(mod.crc_check(flipped, "10011"), False, "CRC check corrupted")
            assert_eq(mod.crc_encode("1101", "1011"), "1101001")
            assert_raises(ValueError, mod.crc_encode, "101", "011")
            assert_raises(ValueError, mod.crc_encode, "101", "1")

        run_test("hdlc_bit_stuffing", t_hdlc)
        run_test("parity2d_vrc_lrc", t_parity2d)
        run_test("internet_checksum_rfc1071", t_internet_checksum)
        run_test("crc_encode_check", t_crc)

    # ---------------- ex03: Couche MAC ----------------
    elif ex_id == "ex03":
        def t_aloha():
            assert_close(mod.pure_aloha_throughput(0.0), 0.0)
            assert_close(mod.pure_aloha_throughput(0.5), 0.5 * math.exp(-1.0), tol=1e-6, label="Pure ALOHA max ~0.1839")
            assert_close(mod.slotted_aloha_throughput(1.0), math.exp(-1.0), tol=1e-6, label="Slotted ALOHA max ~0.3679")
            assert_close(mod.slotted_aloha_throughput(0.5), 0.5 * math.exp(-0.5), tol=1e-6)
            assert_raises(ValueError, mod.pure_aloha_throughput, -0.1)
            assert_raises(ValueError, mod.slotted_aloha_throughput, -0.1)

        def t_csma_cd():
            # 10 Mbps Ethernet, d=2500m, v=2e8 m/s -> tau = 12.5 us -> L_min = 2 * 12.5e-6 * 10e6 = 250 bits
            assert_close(mod.csma_cd_min_frame_bits(2500, 2e8, 10e6), 250.0, tol=1e-6)
            # 51.2 us RTT at 10 Mbps -> 512 bits (64 bytes)
            assert_close(mod.csma_cd_min_frame_bits(5120, 2e8, 10e6), 512.0, tol=1e-6)
            assert_close(mod.csma_cd_efficiency(1e-5, 1e-4), 1.0 / 1.5, tol=1e-6, label="a=0.1 -> 1/1.5")
            assert_close(mod.csma_cd_efficiency(0.0, 1e-4), 1.0, tol=1e-6)
            assert_raises(ValueError, mod.csma_cd_min_frame_bits, -1, 2e8, 10e6)
            assert_raises(ValueError, mod.csma_cd_efficiency, 1e-5, 0)

        def t_beb():
            assert_eq(mod.beb_window(1), (0, 1))
            assert_eq(mod.beb_window(2), (0, 3))
            assert_eq(mod.beb_window(5), (0, 31))
            assert_eq(mod.beb_window(10), (0, 1023))
            assert_eq(mod.beb_window(12), (0, 1023), "capped at k=10")
            assert_eq(mod.beb_window(15), (0, 1023), "last attempt before abort")
            assert_eq(mod.beb_window(16), None, "abort at 16 collisions")
            assert_eq(mod.beb_window(20), None, "abort > 16")
            assert_raises(ValueError, mod.beb_window, 0)
            assert_raises(ValueError, mod.beb_window, -2)

        run_test("aloha_pure_and_slotted", t_aloha)
        run_test("csma_cd_min_frame_efficiency", t_csma_cd)
        run_test("beb_window", t_beb)

    # ---------------- ex04: Ethernet & IPv4/CIDR ----------------
    elif ex_id == "ex04":
        def t_mac_and_ethernet():
            assert_eq(mod.parse_mac("aa:bb:cc:dd:ee:ff"), bytes.fromhex("aabbccddeeff"))
            assert_eq(mod.parse_mac("00-1A-2B-3C-4D-5E"), bytes.fromhex("001a2b3c4d5e"))
            assert_raises(ValueError, mod.parse_mac, "aa:bb:cc:dd:ee")
            assert_raises(ValueError, mod.parse_mac, "zz:bb:cc:dd:ee:ff")
            assert_eq(mod.classify_mac("ff:ff:ff:ff:ff:ff"), "broadcast")
            assert_eq(mod.classify_mac("01:00:5e:00:00:01"), "multicast")
            assert_eq(mod.classify_mac("00:1a:2b:3c:4d:5e"), "unicast")

            frame = mod.build_ethernet_frame("ff:ff:ff:ff:ff:ff", "00:11:22:33:44:55", 0x0806, b"ARP")
            assert_eq(len(frame), 60, "padded to 14 + 46 = 60 bytes")
            assert_eq(frame[0:6], bytes.fromhex("ffffffffffff"), "dst MAC first")
            assert_eq(frame[6:12], bytes.fromhex("001122334455"), "src MAC second")
            assert_eq(frame[12:14], b"\x08\x06", "EtherType big-endian")
            assert_eq(frame[14:17], b"ARP")
            assert_eq(frame[17:], b"\x00" * 43, "zero padding")
            assert_raises(ValueError, mod.build_ethernet_frame, "ff:ff:ff:ff:ff:ff", "00:11:22:33:44:55", 0x0800, b"x" * 1501)
            assert_raises(ValueError, mod.build_ethernet_frame, "ff:ff:ff:ff:ff:ff", "00:11:22:33:44:55", 0x10000, b"ok")

        def t_ip_cidr_td4():
            assert_eq(mod.ip_to_int("192.168.10.77"), (192 << 24) | (168 << 16) | (10 << 8) | 77)
            assert_eq(mod.int_to_ip(0xC0A80A4D), "192.168.10.77")
            assert_raises(ValueError, mod.ip_to_int, "256.0.0.1")
            assert_raises(ValueError, mod.ip_to_int, "1.2.3")
            assert_raises(ValueError, mod.int_to_ip, -1)
            assert_raises(ValueError, mod.int_to_ip, 1 << 32)

            # Auto-test from res.html
            info = mod.cidr_info("192.168.10.77/26")
            assert_eq(info, {
                "network": "192.168.10.64",
                "broadcast": "192.168.10.127",
                "netmask": "255.255.255.192",
                "first_host": "192.168.10.65",
                "last_host": "192.168.10.126",
                "num_hosts": 62,
                "prefix": 26,
            }, "res.html auto-test /26")

            # TD4 examples
            assert_eq(mod.cidr_info("85.170.85.171/20")["network"], "85.170.80.0")
            assert_eq(mod.cidr_info("85.170.85.171/28")["network"], "85.170.85.160")
            assert_eq(mod.same_subnet("170.85.170.85", "170.85.171.85", 23), True, "TD4 Q2 /23")
            assert_eq(mod.same_subnet("170.85.170.85", "170.85.171.85", 24), False, "TD4 Q2 /24")
            assert_eq(mod.same_subnet("143.2.128.1", "143.2.131.1", 22), True, "TD3 Q3 /22")
            assert_eq(mod.same_subnet("143.2.128.1", "143.2.132.3", 22), False, "TD3 Q3 /22 diff")

            # /32 edge case
            info32 = mod.cidr_info("10.0.0.1/32")
            assert_eq(info32["first_host"], None)
            assert_eq(info32["last_host"], None)
            assert_eq(info32["num_hosts"], 0)

        def t_vlsm():
            # Needs [10, 50, 25] inside 192.168.1.0/24:
            # Sorted desc: 50 -> /26 (192.168.1.0/26), 25 -> /27 (192.168.1.64/27), 10 -> /28 (192.168.1.96/28)
            # Returned in input order:
            alloc = mod.vlsm_allocate("192.168.1.0/24", [10, 50, 25])
            assert_eq(alloc, ["192.168.1.96/28", "192.168.1.0/26", "192.168.1.64/27"], "VLSM order & blocks")
            assert_raises(ValueError, mod.vlsm_allocate, "192.168.1.0/26", [50, 50])
            assert_raises(ValueError, mod.vlsm_allocate, "192.168.1.0/24", [0])

        run_test("mac_and_ethernet_frame", t_mac_and_ethernet)
        run_test("ipv4_cidr_td4", t_ip_cidr_td4)
        run_test("vlsm_allocate", t_vlsm)

    # ---------------- ex05 (BONUS): Switch CAM ----------------
    elif ex_id == "ex05":
        def t_switch_learning_forward_flood_filter():
            sw = mod.EthernetSwitch(ports=[1, 2, 3, 4], ttl=60.0)
            # Unknown dst -> flood
            act, out = sw.process_frame(1, "AA:BB:CC:00:00:01", "AA:BB:CC:00:00:02", now=10.0)
            assert_eq((act, out), ("flood", [2, 3, 4]), "unknown unicast floods")
            assert_eq(sw.get_cam_table(), {"aa:bb:cc:00:00:01": 1}, "learned src MAC lowercased")

            # Reply from port 2 -> known dst on port 1 -> forward
            act, out = sw.process_frame(2, "aa:bb:cc:00:00:02", "aa:bb:cc:00:00:01", now=12.0)
            assert_eq((act, out), ("forward", [1]), "known unicast forwards")
            assert_eq(sw.get_cam_table(), {"aa:bb:cc:00:00:01": 1, "aa:bb:cc:00:00:02": 2})

            # Broadcast -> flood
            act, out = sw.process_frame(3, "aa:bb:cc:00:00:03", "ff:ff:ff:ff:ff:ff", now=15.0)
            assert_eq((act, out), ("flood", [1, 2, 4]), "broadcast floods")

            # Same-port dst -> filter
            act, out = sw.process_frame(1, "aa:bb:cc:00:00:04", "aa:bb:cc:00:00:01", now=16.0)
            assert_eq((act, out), ("filter", []), "same-port unicast filtered")

            # Multicast src must NOT be learned
            act, out = sw.process_frame(4, "01:00:5e:00:00:01", "aa:bb:cc:00:00:02", now=17.0)
            assert_eq((act, out), ("forward", [2]))
            assert "01:00:5e:00:00:01" not in sw.get_cam_table(), "multicast src must not be learned"

        def t_switch_aging_and_migration():
            sw = mod.EthernetSwitch(ports=[1, 2, 3], ttl=10.0)
            sw.process_frame(1, "00:00:00:00:00:01", "ff:ff:ff:ff:ff:ff", now=0.0)
            sw.process_frame(2, "00:00:00:00:00:02", "00:00:00:00:00:01", now=5.0)
            # At t=10.0, age of mac1 is 10.0 (not > 10.0 -> still valid)
            assert_eq(sw.get_cam_table(now=10.0), {"00:00:00:00:00:01": 1, "00:00:00:00:00:02": 2})
            # At t=10.5, mac1 expires (10.5 - 0.0 > 10.0), mac2 stays
            expired = sw.purge_expired(now=10.5)
            assert_eq(expired, ["00:00:00:00:00:01"], "mac1 expired")
            assert_eq(sw.get_cam_table(), {"00:00:00:00:00:02": 2})

            # Port migration: mac2 moves from port 2 to port 3
            sw.process_frame(3, "00:00:00:00:00:02", "00:00:00:00:00:99", now=11.0)
            assert_eq(sw.get_cam_table(), {"00:00:00:00:00:02": 3}, "port migration updated")

            assert_raises(ValueError, sw.process_frame, 99, "00:00:00:00:00:01", "ff:ff:ff:ff:ff:ff", 12.0)
            assert_raises(ValueError, mod.EthernetSwitch, [], 10.0)
            assert_raises(ValueError, mod.EthernetSwitch, [1, 2], 0.0)

        run_test("switch_learning_forward_flood_filter", t_switch_learning_forward_flood_filter)
        run_test("switch_aging_and_migration", t_switch_aging_and_migration)

    print(json.dumps({"results": results}))
    """
)


def grade_exercise(project_root: str, ex_id: str) -> ExerciseGradeResult:
    """Grade one exercise of ring04_reseaux inside an isolated subprocess."""
    start = time.monotonic()
    ex = EXERCISE_MAP.get(ex_id)
    if ex is None:
        return ExerciseGradeResult(
            ex_id=ex_id,
            title=ex_id,
            status="KO",
            score=0,
            max_score=0,
            trace=f"Unknown exercise: {ex_id}",
        )

    target_file = Path(project_root) / MODULE_DIR / ex.files[0]
    if not target_file.exists():
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status="MISSING_FILE",
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            trace=f"Missing required file: {target_file}",
            duration_ms=int((time.monotonic() - start) * 1000),
        )

    ast_status, ast_msg = _check_ast(target_file)
    if ast_status is not None:
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status=ast_status,
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            trace=ast_msg,
            duration_ms=int((time.monotonic() - start) * 1000),
        )

    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", _RUNNER_SCRIPT, ex.ex_id, str(target_file)],
            capture_output=True,
            text=True,
            timeout=TIMEOUT_SECONDS,
        )
    except subprocess.TimeoutExpired:
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status="TIMEOUT",
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            trace=f"Execution timed out after {TIMEOUT_SECONDS}s.",
            duration_ms=int((time.monotonic() - start) * 1000),
        )

    duration_ms = int((time.monotonic() - start) * 1000)
    stdout = proc.stdout.strip()
    if proc.returncode != 0 or not stdout:
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status="CRASH",
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            trace=(proc.stderr or stdout or f"Process exited with code {proc.returncode}").strip(),
            duration_ms=duration_ms,
        )

    try:
        payload = json.loads(stdout.splitlines()[-1])
    except json.JSONDecodeError:
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status="CRASH",
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            trace=f"Malformed runner output:\n{stdout}\n{proc.stderr}",
            duration_ms=duration_ms,
        )

    if "fatal" in payload:
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status=payload["fatal"],
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            trace=payload.get("trace", ""),
            duration_ms=duration_ms,
        )

    tests = [
        TestCaseResult(
            name=item["name"],
            passed=item["passed"],
            status=item["status"],
            message=item.get("message", ""),
            expected=item.get("expected", ""),
            got=item.get("got", ""),
        )
        for item in payload.get("results", [])
    ]

    if tests and all(t.passed for t in tests):
        overall = "OK"
        score = ex.points
    elif tests and all(t.status == "NOT_IMPLEMENTED" for t in tests):
        overall = "NOT_IMPLEMENTED"
        score = 0
    elif any(t.status == "CRASH" for t in tests):
        overall = "CRASH"
        score = 0
    elif any(t.status == "NOT_IMPLEMENTED" for t in tests) and not any(t.status == "KO" for t in tests):
        overall = "NOT_IMPLEMENTED"
        score = 0
    else:
        overall = "KO"
        score = 0

    trace_lines = [f"[{t.status}] {t.name}: {t.message}" for t in tests if not t.passed]
    return ExerciseGradeResult(
        ex_id=ex.ex_id,
        title=ex.title,
        status=overall,
        score=score,
        max_score=ex.points,
        is_bonus=ex.is_bonus,
        tests=tests,
        trace="\n".join(trace_lines),
        duration_ms=duration_ms,
    )


def get_module_spec() -> ModuleSpec:
    """Return the ModuleSpec for Ring 04 (Reseaux Couches Basses)."""
    return ModuleSpec(
        module_id=MODULE_ID,
        ring=4,
        name="Réseaux (Couches Basses)",
        course_ref="fac_cmtm/Reseaux",
        language="Python 3",
        directory=MODULE_DIR,
        xp=1200,
        prerequisites=["ring03_ccc"],
        description=(
            "Couche physique (Nyquist/Shannon/latences), codage en ligne (NRZ/NRZI/Manchester/4B5B), "
            "couche liaison (HDLC/parite 2D/Checksum/CRC), MAC (ALOHA/CSMA-CD/BEB), "
            "Ethernet & IPv4/CIDR/VLSM, et simulateur de switch CAM."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
