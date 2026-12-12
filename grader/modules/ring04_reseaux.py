"""Moulinette grader plugin for Ring 04: Reseaux (Couches Basses, IP, Routage & Transport)."""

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
        title="Couche Physique : Nyquist, Shannon, Bauds & Latences",
        files=["ex00/physique.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Conversion dB : S/B = 10**(snr_db / 10) et snr_db = 10 * math.log10(snr_linear).",
            "Nyquist : 2 * W * log2(V) ; Shannon : W * log2(1 + S/B) ; Bauds : R = D / log2(V) et D = R * log2(V).",
            "T_trans = L / D, T_prop = d / v, total = T_trans + T_prop. Validez les bornes (ValueError).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Codage en Ligne (NRZ, RZ, NRZI, Manchester, Miller)",
        files=["ex01/codage_ligne.py"],
        points=20,
        is_bonus=False,
        hints=[
            "RZ (Cours2 p. 30) : '1' -> [+1, 0], '0' -> [-1, 0]. Manchester IEEE 802.3 : '0' -> [+1, -1], '1' -> [-1, +1].",
            "Manchester differentiel : '0' inverse au debut [-prev, prev], '1' maintient au debut [prev, -prev] ; mettez a jour prev.",
            "Miller (Cours2 p. 32) : '1' fait une transition au milieu [prev, -prev] ; '0' reste constant, avec transition au debut uniquement apres un autre '0'.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Controle d'Erreurs (Parite 2D, CRC) & CSMA/CD Backoff",
        files=["ex02/liaison.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Parite 2D : une erreur unique produit exactement 1 ligne impaire et 1 colonne impaire ; l'intersection (r, c) est le bit errone.",
            "CRC : effectuez la division XOR bit a bit de bits + '0'*(len(gen)-1) par generator et concatenez le reste.",
            "BEB (L2_MAC2021) : pour 1 <= n <= 15, k = min(n, 10) et retournez (1 << k) - 1 ; pour n >= 16, retournez None.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex03",
        title="IPv4/CIDR, Tables de Routage & Vecteur de Distance",
        files=["ex03/routage.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Sans ipaddress : le masque /k sur 32 bits vaut (0xFFFFFFFF << (32 - k)) & 0xFFFFFFFF (ou 0 si k == 0).",
            "route_lookup : parcourez toutes les routes correspondantes ('*' et '0.0.0.0/0' ont un prefixe de longueur 0) et gardez le plus long prefixe.",
            "distance_vector (TD5) : initialisez d[x][x] = (0, None) et les liens directs, puis iterez d_x(y) = min_w (c(x, w) + d_w(y)) jusqu'au point fixe.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex04",
        title="Ethernet, Fragmentation IPv4, UDP & TCP",
        files=["ex04/transport_frag.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Ethernet II : dst(6o) + src(6o) + ethertype(2o big-endian) + payload padde a au moins 46 octets (max 1500).",
            "Fragmentation IPv4 (TD UDP) : max_data = ((mtu - ip_header_len) // 8) * 8 ; offset_units = offset_bytes // 8 ; mf = 1 sauf pour le dernier fragment.",
            "TCP (TD7) : SYN seq=client_isn, SYN-ACK seq=server_isn ack=client_isn+1, ACK seq=client_isn+1 ack=server_isn+1 ; segments de taille <= mss.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex05",
        title="Protocole HTTP/1.1 & Morpion sans etat (BONUS)",
        files=["ex05/http_morpion.py"],
        points=25,
        is_bonus=True,
        hints=[
            "HTTP/1.1 separe les lignes par '\\r\\n' ; Content-Length doit compter les octets UTF-8 (len(body.encode('utf-8'))).",
            "parse_morpion_url : decoupez /morpion/<turn>/<c0>/.../<c8>, verifiez 9 cases dans {'X','O','_'} et testez les 8 lignes gagnantes.",
            "render_morpion_html : quand status == 'ongoing', chaque case '_' i produit un lien href='/morpion/<next_turn>/...' avec la case i remplacee par turn.",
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
            assert_close(mod.nyquist_bitrate(6e6, 4), 24e6, label="TD2 Ex4 TV 6MHz V=4")
            assert_close(mod.shannon_capacity(3100, 30), 3100 * math.log2(1001), tol=1e-3, label="Cours2 phone line")
            assert_close(mod.shannon_capacity(1e6, 0), 1e6, tol=1e-3, label="SNR 0dB -> S/B=1")
            assert_raises(ValueError, mod.nyquist_bitrate, -100, 2)
            assert_raises(ValueError, mod.nyquist_bitrate, 1000, 1)
            assert_raises(ValueError, mod.shannon_capacity, -10, 20)

        def t_bauds_and_delays():
            # TD2_L2_2020 Ex. 2-5
            assert_close(mod.modulation_rate(2400, 2), 2400.0, label="TD2 Ex3 binary 2400 bps")
            assert_close(mod.modulation_rate(4800, 16), 1200.0, label="TD2 Ex5 4800 bps V=16")
            assert_close(mod.bitrate_from_bauds(1200, 16), 4800.0, label="TD2 Ex5 1200 bauds V=16")
            assert_close(mod.bitrate_from_bauds(100, 16), 400.0, label="TD2 Ex2 100 bauds V=16")
            assert_raises(ValueError, mod.modulation_rate, -10, 4)
            assert_raises(ValueError, mod.modulation_rate, 1000, 1)
            assert_raises(ValueError, mod.bitrate_from_bauds, -10, 4)
            assert_raises(ValueError, mod.bitrate_from_bauds, 100, 1)

            assert_close(mod.transmission_time(12000, 10e6), 0.0012, tol=1e-9)
            assert_close(mod.propagation_time(2000, 2e8), 1e-5, tol=1e-12)
            assert_close(mod.total_delivery_time(12000, 10e6, 2000, 2e8), 0.00121, tol=1e-9)
            assert_raises(ValueError, mod.transmission_time, -1, 1000)
            assert_raises(ValueError, mod.transmission_time, 100, 0)
            assert_raises(ValueError, mod.propagation_time, -1, 2e8)
            assert_raises(ValueError, mod.propagation_time, 100, 0)

        run_test("db_linear_conversions", t_db_conversions)
        run_test("nyquist_shannon", t_nyquist_shannon)
        run_test("bauds_and_delays", t_bauds_and_delays)

    # ---------------- ex01: Codage en ligne ----------------
    elif ex_id == "ex01":
        def t_nrz_rz_nrzi():
            assert_eq(mod.nrz_encode("10110"), [1, -1, 1, 1, -1])
            assert_eq(mod.nrz_decode([1, -1, 1, 1, -1]), "10110")
            assert_eq(mod.nrz_encode(""), [])
            assert_eq(mod.nrz_decode([]), "")
            assert_raises(ValueError, mod.nrz_encode, "102")
            assert_raises(ValueError, mod.nrz_decode, [1, 0, -1])

            # RZ (Cours2 p. 30): '1' -> [+1, 0], '0' -> [-1, 0]
            assert_eq(mod.rz_encode("10110"), [1, 0, -1, 0, 1, 0, 1, 0, -1, 0], "RZ Cours2")
            assert_eq(mod.rz_decode([1, 0, -1, 0, 1, 0, 1, 0, -1, 0]), "10110", "RZ decode")
            assert_eq(mod.rz_encode(""), [])
            assert_eq(mod.rz_decode([]), "")
            assert_raises(ValueError, mod.rz_encode, "10a")
            assert_raises(ValueError, mod.rz_decode, [1, 0, -1])
            assert_raises(ValueError, mod.rz_decode, [1, 1])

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
            sig = mod.diff_manchester_encode("0110", init_level=-1)
            assert_eq(sig, [1, -1, -1, 1, 1, -1, 1, -1])
            assert_eq(mod.diff_manchester_decode(sig, init_level=-1), "0110")
            sig2 = mod.diff_manchester_encode("101001", init_level=1)
            assert_eq(mod.diff_manchester_decode(sig2, init_level=1), "101001")
            assert_raises(ValueError, mod.diff_manchester_decode, [1, 1], init_level=-1)
            assert_raises(ValueError, mod.diff_manchester_decode, [1, -1, 1], init_level=-1)

        def t_miller():
            # Cours2 p. 32: init_level=1, "1001" -> [1,-1, -1,-1, 1,1, 1,-1]
            sig = mod.miller_encode("1001", init_level=1)
            assert_eq(sig, [1, -1, -1, -1, 1, 1, 1, -1], "Miller 1001")
            assert_eq(mod.miller_decode(sig, init_level=1), "1001", "Miller decode 1001")
            # Consecutive zeros flip at each boundary
            sig0 = mod.miller_encode("000", init_level=1)
            assert_eq(sig0, [1, 1, -1, -1, 1, 1], "Miller 000")
            assert_eq(mod.miller_decode(sig0, init_level=1), "000", "Miller decode 000")
            # Longer round-trip from Cours2 p. 32 sequence
            seq = "1101000110111001"
            enc = mod.miller_encode(seq, init_level=-1)
            assert_eq(len(enc), 2 * len(seq))
            assert_eq(mod.miller_decode(enc, init_level=-1), seq, "Miller Cours2 sequence")
            assert_eq(mod.miller_encode(""), [])
            assert_eq(mod.miller_decode([]), "")
            assert_raises(ValueError, mod.miller_encode, "10", init_level=0)
            assert_raises(ValueError, mod.miller_decode, [1, 1, 1, 1], init_level=1)
            assert_raises(ValueError, mod.miller_decode, [1, -1, 1], init_level=1)

        run_test("nrz_rz_nrzi", t_nrz_rz_nrzi)
        run_test("manchester_ieee802_3", t_manchester)
        run_test("diff_manchester", t_diff_manchester)
        run_test("miller_cours2", t_miller)

    # ---------------- ex02: Controle d'erreurs & CSMA/CD BEB ----------------
    elif ex_id == "ex02":
        def t_parity2d():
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

            noisy = [row[:] for row in enc]
            noisy[1][4] ^= 1
            dec2, err2 = mod.parity2d_correct(noisy)
            assert_eq((dec2, err2), (data, (1, 4)), "1-bit payload error corrected")

            noisy_p = [row[:] for row in enc]
            noisy_p[3][7] ^= 1
            dec3, err3 = mod.parity2d_correct(noisy_p)
            assert_eq((dec3, err3), (data, (3, 7)), "1-bit parity error corrected")

            dbl = [row[:] for row in enc]
            dbl[0][0] ^= 1
            dbl[0][1] ^= 1
            assert_raises(ValueError, mod.parity2d_correct, dbl)

        def t_crc():
            frame = mod.crc_encode("1101011011", "10011")
            assert_eq(frame, "11010110111110", "CRC encode")
            assert_eq(mod.crc_check(frame, "10011"), True, "CRC check valid")
            flipped = frame[:5] + ("1" if frame[5] == "0" else "0") + frame[6:]
            assert_eq(mod.crc_check(flipped, "10011"), False, "CRC check corrupted")
            assert_eq(mod.crc_encode("1101", "1011"), "1101001")
            assert_raises(ValueError, mod.crc_encode, "101", "011")
            assert_raises(ValueError, mod.crc_encode, "101", "1")

        def t_beb():
            assert_eq(mod.beb_window(1), 1)
            assert_eq(mod.beb_window(2), 3)
            assert_eq(mod.beb_window(5), 31)
            assert_eq(mod.beb_window(10), 1023)
            assert_eq(mod.beb_window(12), 1023, "capped at k=10")
            assert_eq(mod.beb_window(15), 1023, "last attempt before abort")
            assert_eq(mod.beb_window(16), None, "abort at 16 collisions")
            assert_eq(mod.beb_window(20), None, "abort > 16")
            assert_raises(ValueError, mod.beb_window, 0)
            assert_raises(ValueError, mod.beb_window, -2)

        run_test("parity2d_vrc_lrc", t_parity2d)
        run_test("crc_encode_check", t_crc)
        run_test("beb_window_csma_cd", t_beb)

    # ---------------- ex03: IPv4/CIDR, Routage & Distance Vector ----------------
    elif ex_id == "ex03":
        def t_ip_cidr_td4():
            assert_eq(mod.ip_to_int("192.168.10.77"), (192 << 24) | (168 << 16) | (10 << 8) | 77)
            assert_eq(mod.int_to_ip(0xC0A80A4D), "192.168.10.77")
            assert_raises(ValueError, mod.ip_to_int, "256.0.0.1")
            assert_raises(ValueError, mod.ip_to_int, "1.2.3")
            assert_raises(ValueError, mod.int_to_ip, -1)
            assert_raises(ValueError, mod.int_to_ip, 1 << 32)

            info = mod.cidr_info("192.168.10.77/26")
            assert_eq(info, {
                "network": "192.168.10.64",
                "broadcast": "192.168.10.127",
                "netmask": "255.255.255.192",
                "first_host": "192.168.10.65",
                "last_host": "192.168.10.126",
                "num_hosts": 62,
                "prefix": 26,
            }, "CIDR /26")

            assert_eq(mod.cidr_info("85.170.85.171/20")["network"], "85.170.80.0")
            assert_eq(mod.cidr_info("85.170.85.171/28")["network"], "85.170.85.160")
            assert_eq(mod.same_subnet("170.85.170.85", "170.85.171.85", 23), True, "TD4 Q2 /23")
            assert_eq(mod.same_subnet("170.85.170.85", "170.85.171.85", 24), False, "TD4 Q2 /24")
            assert_eq(mod.same_subnet("143.2.128.1", "143.2.131.1", 22), True, "TD3 Q3 /22")
            assert_eq(mod.same_subnet("143.2.128.1", "143.2.132.3", 22), False, "TD3 Q3 /22 diff")

            info32 = mod.cidr_info("10.0.0.1/32")
            assert_eq(info32["first_host"], None)
            assert_eq(info32["last_host"], None)
            assert_eq(info32["num_hosts"], 0)

        def t_route_lookup():
            # corrige_td5.pdf routing table for router B
            table_b = [
                ("165.108.0.0/15", "C", "3"),
                ("218.190.126.0/24", "C", "3"),
                ("*", "D", "2"),
            ]
            assert_eq(mod.route_lookup("165.109.42.1", table_b), ("C", "3"), "TD5 /15 match")
            assert_eq(mod.route_lookup("218.190.126.95", table_b), ("C", "3"), "TD5 /24 match")
            assert_eq(mod.route_lookup("63.240.192.10", table_b), ("D", "2"), "TD5 default *")

            # Longest Prefix Match specificity
            lpm_table = [
                ("0.0.0.0/0", "gw0", "eth0"),
                ("10.0.0.0/8", "gw8", "eth1"),
                ("10.20.0.0/16", "gw16", "eth2"),
                ("10.20.30.0/24", "gw24", "eth3"),
            ]
            assert_eq(mod.route_lookup("10.20.30.5", lpm_table), ("gw24", "eth3"), "LPM /24")
            assert_eq(mod.route_lookup("10.20.99.5", lpm_table), ("gw16", "eth2"), "LPM /16")
            assert_eq(mod.route_lookup("10.99.0.1", lpm_table), ("gw8", "eth1"), "LPM /8")
            assert_eq(mod.route_lookup("8.8.8.8", lpm_table), ("gw0", "eth0"), "LPM 0.0.0.0/0")
            assert_eq(mod.route_lookup("8.8.8.8", [("10.0.0.0/8", "gw", "eth0")]), None, "no route")
            assert_raises(ValueError, mod.route_lookup, "999.0.0.1", table_b)

        def t_distance_vector_td5():
            # Exact graph from td5.pdf & corrige_td5.pdf (routers A..E)
            graph = {
                "A": {"B": 7, "C": 1, "E": 8},
                "B": {"A": 7, "C": 2, "D": 2},
                "C": {"A": 1, "B": 2, "E": 6},
                "D": {"B": 2, "E": 1},
                "E": {"A": 8, "C": 6, "D": 1},
            }
            expected = {
                "A": {"A": (0, None), "B": (3, "C"), "C": (1, "C"), "D": (5, "C"), "E": (6, "C")},
                "B": {"A": (3, "C"), "B": (0, None), "C": (2, "C"), "D": (2, "D"), "E": (3, "D")},
                "C": {"A": (1, "A"), "B": (2, "B"), "C": (0, None), "D": (4, "B"), "E": (5, "B")},
                "D": {"A": (5, "B"), "B": (2, "B"), "C": (4, "B"), "D": (0, None), "E": (1, "E")},
                "E": {"A": (6, "D"), "B": (3, "D"), "C": (5, "D"), "D": (1, "D"), "E": (0, None)},
            }
            got = mod.distance_vector(graph)
            assert_eq(got, expected, "TD5 Bellman-Ford fixed point")

        run_test("ipv4_cidr_td4", t_ip_cidr_td4)
        run_test("route_lookup_lpm", t_route_lookup)
        run_test("distance_vector_td5", t_distance_vector_td5)

    # ---------------- ex04: Ethernet, Fragmentation IPv4, UDP & TCP ----------------
    elif ex_id == "ex04":
        def t_mac_and_ethernet():
            assert_eq(mod.parse_mac("aa:bb:cc:dd:ee:ff"), bytes.fromhex("aabbccddeeff"))
            assert_eq(mod.parse_mac("00-1A-2B-3C-4D-5E"), bytes.fromhex("001a2b3c4d5e"))
            assert_raises(ValueError, mod.parse_mac, "aa:bb:cc:dd:ee")
            assert_raises(ValueError, mod.parse_mac, "zz:bb:cc:dd:ee:ff")
            assert_eq(mod.is_broadcast_mac("ff:ff:ff:ff:ff:ff"), True)
            assert_eq(mod.is_broadcast_mac("FF-FF-FF-FF-FF-FF"), True)
            assert_eq(mod.is_broadcast_mac("00:1a:2b:3c:4d:5e"), False)
            assert_raises(ValueError, mod.is_broadcast_mac, "not-a-mac")

            frame = mod.build_ethernet_frame("ff:ff:ff:ff:ff:ff", "00:11:22:33:44:55", 0x0806, b"ARP")
            assert_eq(len(frame), 60, "padded to 14 + 46 = 60 bytes")
            assert_eq(frame[0:6], bytes.fromhex("ffffffffffff"), "dst MAC first")
            assert_eq(frame[6:12], bytes.fromhex("001122334455"), "src MAC second")
            assert_eq(frame[12:14], b"\x08\x06", "EtherType big-endian")
            assert_eq(frame[14:17], b"ARP")
            assert_eq(frame[17:], b"\x00" * 43, "zero padding")
            assert_raises(ValueError, mod.build_ethernet_frame, "ff:ff:ff:ff:ff:ff", "00:11:22:33:44:55", 0x0800, b"x" * 1501)
            assert_raises(ValueError, mod.build_ethernet_frame, "ff:ff:ff:ff:ff:ff", "00:11:22:33:44:55", 0x10000, b"ok")

        def t_udp_and_ipv4_frag():
            # td_transport_udp.pdf Q1-Q2: M1 port 8521 -> M2 port 80, 2000 B data -> UDP length 2008
            hdr = mod.build_udp_header(8521, 80, 2000)
            assert_eq(hdr, {"src_port": 8521, "dst_port": 80, "length": 2008, "header_len": 8}, "TD UDP header")
            assert_raises(ValueError, mod.build_udp_header, -1, 80, 10)
            assert_raises(ValueError, mod.build_udp_header, 8521, 65536, 10)
            assert_raises(ValueError, mod.build_udp_header, 8521, 80, 65528)

            # Exact td_transport_udp.pdf fragmentation: payload_len=2008, mtu=1500, ip_header_len=20
            frags = mod.ipv4_fragment(2008, mtu=1500, ip_header_len=20)
            assert_eq(
                frags,
                [
                    {"offset_units": 0, "mf": 1, "data_len": 1480, "total_len": 1500},
                    {"offset_units": 185, "mf": 0, "data_len": 528, "total_len": 548},
                ],
                "TD UDP 2008B MTU 1500",
            )
            # Smaller MTU not aligned to 8 after header subtraction (mtu=500 -> max_data=480)
            frags2 = mod.ipv4_fragment(1000, mtu=500, ip_header_len=20)
            assert_eq(
                frags2,
                [
                    {"offset_units": 0, "mf": 1, "data_len": 480, "total_len": 500},
                    {"offset_units": 60, "mf": 1, "data_len": 480, "total_len": 500},
                    {"offset_units": 120, "mf": 0, "data_len": 40, "total_len": 60},
                ],
                "3 fragments MTU 500",
            )
            # Single packet (no fragmentation needed)
            assert_eq(
                mod.ipv4_fragment(100, mtu=1500, ip_header_len=20),
                [{"offset_units": 0, "mf": 0, "data_len": 100, "total_len": 120}],
            )
            assert_raises(ValueError, mod.ipv4_fragment, -1)
            assert_raises(ValueError, mod.ipv4_fragment, 100, mtu=24, ip_header_len=20)

        def t_tcp_plan_td7():
            # td7.pdf Q2: 2000 bytes, MSS 1460, ISNs 10000 and 3030
            plan = mod.tcp_segment_plan(2000, mss=1460, client_isn=10000, server_isn=3030)
            assert_eq(
                plan["handshake"],
                {
                    "syn": {"seq": 10000},
                    "syn_ack": {"seq": 3030, "ack": 10001},
                    "ack": {"seq": 10001, "ack": 3031},
                },
                "TD7 3-way handshake",
            )
            assert_eq(plan["segments"], [(10001, 3031, 1460), (11461, 3031, 540)], "TD7 Q2 segments")
            assert_eq(plan["final_ack"], 12001, "TD7 Q2 final ACK")

            # td7.pdf Q5: 38-byte HTTP GET
            plan_q5 = mod.tcp_segment_plan(38, mss=1460, client_isn=10000, server_isn=3030)
            assert_eq(plan_q5["segments"], [(10001, 3031, 38)], "TD7 Q5 single segment")
            assert_eq(plan_q5["final_ack"], 10039, "TD7 Q5 final ACK")

            # 0-byte transfer
            plan0 = mod.tcp_segment_plan(0)
            assert_eq(plan0["segments"], [])
            assert_eq(plan0["final_ack"], 10001)
            assert_raises(ValueError, mod.tcp_segment_plan, -5)
            assert_raises(ValueError, mod.tcp_segment_plan, 100, mss=0)

        run_test("mac_and_ethernet_frame", t_mac_and_ethernet)
        run_test("udp_and_ipv4_fragmentation_td", t_udp_and_ipv4_frag)
        run_test("tcp_segment_plan_td7", t_tcp_plan_td7)

    # ---------------- ex05 (BONUS): HTTP/1.1 & Morpion sans etat ----------------
    elif ex_id == "ex05":
        def t_http_parse_and_build():
            raw = (
                "GET /morpion/X/_/_/_/_/_/_/_/_/_ HTTP/1.1\r\n"
                "Host: localhost:8000\r\n"
                "User-Agent: Mozilla/5.0\r\n"
                "\r\n"
            )
            req = mod.parse_http_request(raw)
            assert_eq(req["method"], "GET")
            assert_eq(req["path"], "/morpion/X/_/_/_/_/_/_/_/_/_")
            assert_eq(req["version"], "HTTP/1.1")
            assert_eq(req["headers"]["host"], "localhost:8000")
            assert_eq(req["headers"]["user-agent"], "Mozilla/5.0")
            assert_raises(ValueError, mod.parse_http_request, "")
            assert_raises(ValueError, mod.parse_http_request, "BROKEN_REQUEST\r\n\r\n")
            assert_raises(ValueError, mod.parse_http_request, "GET / HTTP/1.1\r\nBadHeaderNoColon\r\n\r\n")

            # TD8 Q4 + UTF-8 multi-byte Content-Length check
            body = "<html><body><h1>Café !</h1></body></html>"
            resp = mod.build_http_response(200, "OK", body)
            head, sep, resp_body = resp.partition("\r\n\r\n")
            assert_eq(sep, "\r\n\r\n", "CRLF header/body separator")
            assert_eq(resp_body, body, "body preserved")
            lines = head.split("\r\n")
            assert_eq(lines[0], "HTTP/1.1 200 OK", "status line")
            hdrs = {}
            for line in lines[1:]:
                k, v = line.split(":", 1)
                hdrs[k.strip().lower()] = v.strip()
            assert_eq(hdrs.get("content-length"), str(len(body.encode("utf-8"))), "UTF-8 byte length")
            assert "text/html" in hdrs.get("content-type", ""), "Content-Type present"
            assert_raises(ValueError, mod.build_http_response, 99, "Bad", "")
            assert_raises(ValueError, mod.build_http_response, 200, "", "hi")

        def t_morpion_url_and_html():
            st = mod.parse_morpion_url("/morpion/X/_/_/_/O/_/_/_/_/_")
            assert_eq(st["turn"], "X")
            assert_eq(st["board"], ["_", "_", "_", "O", "_", "_", "_", "_", "_"])
            assert_eq(st["winner"], None)
            assert_eq(st["status"], "ongoing")

            # HTML must contain clickable next-move links for every empty cell
            html = mod.render_morpion_html(st)
            assert "/morpion/O/X/_/_/O/_/_/_/_/_" in html, "move at cell 0 link missing"
            assert "/morpion/O/_/_/_/O/X/_/_/_/_" in html, "move at cell 4 link missing"
            assert "/morpion/O/_/_/_/O/_/_/_/_/X" in html, "move at cell 8 link missing"

            # Winning board for X (top row)
            win = mod.parse_morpion_url("/morpion/O/X/X/X/O/O/_/_/_/_")
            assert_eq(win["winner"], "X")
            assert_eq(win["status"], "win")

            # Draw board
            draw = mod.parse_morpion_url("/morpion/X/X/O/X/X/O/O/O/X/X")
            assert_eq(draw["winner"], None)
            assert_eq(draw["status"], "draw")

            # Invalid URLs
            assert_raises(ValueError, mod.parse_morpion_url, "/other/X/_/_/_/_/_/_/_/_/_")
            assert_raises(ValueError, mod.parse_morpion_url, "/morpion/Z/_/_/_/_/_/_/_/_/_")
            assert_raises(ValueError, mod.parse_morpion_url, "/morpion/X/_/_/_")
            assert_raises(ValueError, mod.parse_morpion_url, "/morpion/X/A/_/_/_/_/_/_/_/_")

        run_test("http_request_and_response_td8", t_http_parse_and_build)
        run_test("morpion_url_and_html_td8", t_morpion_url_and_html)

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
    """Return the ModuleSpec for Ring 04 (Reseaux)."""
    return ModuleSpec(
        module_id=MODULE_ID,
        ring=4,
        name="Réseaux (Couches Basses, IP, Routage & Transport)",
        course_ref="fac_cmtm/eprel-cours/Reseaux L2 & L2 Reseaux Couches Basses",
        language="Python 3",
        directory=MODULE_DIR,
        xp=1200,
        prerequisites=["ring03_ccc"],
        description=(
            "Couche physique (Nyquist/Shannon/bauds/latences), codage en ligne "
            "(NRZ/RZ/NRZI/Manchester/Miller), controle d'erreurs & CSMA/CD BEB, "
            "IPv4/CIDR/routage/vecteur de distance, Ethernet/fragmentation/UDP/TCP, "
            "et protocole HTTP/1.1 & Morpion sans etat."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
