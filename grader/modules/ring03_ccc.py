"""Moulinette grader plugin for Ring 03: Compression, Correction & Cryptographie."""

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

MODULE_ID = "ring03_ccc"
MODULE_DIR = "ring03_ccc"
TIMEOUT_SECONDS = 10

FORBIDDEN_IMPORTS = {
    "cryptography",
    "Crypto",
    "Cryptodome",
    "pycryptodome",
    "sympy",
    "zlib",
    "crc32",
    "binascii",
}

EXERCISES: List[ExerciseSpec] = [
    ExerciseSpec(
        ex_id="ex00",
        title="Compression : Huffman, Huffman Canonique & LZ77",
        files=["ex00/huffman.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Pour Huffman, utilisez heapq avec un compteur de bris d'egalite (poids, id_noeud, noeud) ; taux de compression = compressed_bits / original_bits.",
            "Huffman canonique : triez par (longueur, symbole), code = 0 pour le premier puis code = (code + 1) << (l - l_prev) formate sur l bits.",
            "LZ77 (TD9) : cherchez le plus long match entierement dans la fenetre d'historique (sans chevauchement), en preferant la plus petite distance en cas d'egalite.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Codes Correcteurs Lineaires, Hamming(7,4) & SECDED",
        files=["ex01/hamming.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Hamming(7,4) place [p1, p2, d1, p4, d2, d3, d4] avec p1=d1^d2^d4, p2=d1^d3^d4, p4=d2^d3^d4.",
            "Le syndrome s = s1 + 2*s2 + 4*s4 donne directement la position (1..7) du bit errone ; inversez copie[s - 1] sans muter la liste d'entree.",
            "Pour SECDED : (0,0)->OK, (!=0,1)->SINGLE_DATA_ERROR, (0,1)->PARITY_BIT_ERROR, (!=0,0)->DOUBLE_ERROR.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Corps Finis GF(2^n) & CRC",
        files=["ex02/gf2_crc.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Dans F_2[X], l'addition est XOR (^), la multiplication parcourt les bits de b en decalant a (a << i) et en faisant XOR.",
            "Pour poly_divmod(a, b), alignez le bit de poids fort de b sur celui du reste tant que r.bit_length() >= b.bit_length().",
            "Dans GF(2^8), l'inverse de a != 0 vaut a^254 dans le corps (ou se trouve par Euclide etendu polynomial / recherche exhaustive sur 1..255).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex03",
        title="Arithmetique Modulaire CCC",
        files=["ex03/arith_mod.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Euclide etendu iteratif : maintenez (old_r, r), (old_s, s), (old_t, t) ; assurez g >= 0. lcm(a, b) = abs(a * b) // g et carmichael_lambda(p, q) = lcm(p - 1, q - 1).",
            "Pour mod_pow(base, exp, mod) sans pow(a, b, m) : res = 1 % mod, b = base % mod ; tant que exp > 0, si exp & 1 alors res = (res * b) % mod, puis b = (b * b) % mod et exp >>= 1.",
            "solve_linear_congruence(a, b, n) = (mod_inv(a, n) * b) % n ; mod_inv_fermat(a, p) = mod_pow(a, p - 2, p).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex04",
        title="Cryptosysteme RSA",
        files=["ex04/rsa_lab.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Attention a la convention du TD8 : lambda(n) = lcm(p - 1, q - 1) = (p - 1) * (q - 1) // math.gcd(p - 1, q - 1), et d = inv(e, lambda(n)).",
            "Pour is_prime(n), testez les petits cas <= 3 et les diviseurs 6k +/- 1 jusqu'a math.isqrt(n) (ou Miller-Rabin deterministe).",
            "rsa_encrypt_bytes exige n > 255 et chiffre chaque octet independamment ; rsa_verify verifie pow(signature, e, n) == msg_hash % n.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex05",
        title="GHASH & Authentification dans GF(2^128) (BONUS)",
        files=["ex05/ghash.py"],
        points=25,
        is_bonus=True,
        hints=[
            "Dans GF(2^128) (convention TD5), P = (1 << 128) | 0x87. A chaque bit de b, si le bit 127 de a est a 1 avant decalage a gauche, reduisez par XOR avec P.",
            "ghash_blocks applique Y = gf128_mul(Y ^ block, h) en partant de Y = 0.",
            "Pour ghash(h, aad, ciphertext), paddez chaque tampon avec b'\\x00' a un multiple de 16 octets, convertissez en int big-endian, puis ajoutez ((len(aad)*8) << 64) | (len(ciphertext)*8).",
        ],
    ),
]

EXERCISE_MAP: Dict[str, ExerciseSpec] = {ex.ex_id: ex for ex in EXERCISES}


def _check_ast(source_path: Path, ex_id: str) -> Tuple[str | None, str]:
    """Check syntax and forbidden imports/constructs via AST."""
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

            if ex_id == "ex03" and func_name == "pow":
                has_mod_kw = any(kw.arg == "mod" for kw in node.keywords)
                if len(node.args) >= 3 or has_mod_kw:
                    return (
                        "FORBIDDEN",
                        f"3-argument pow(a, b, m) is forbidden in ex03 (line {node.lineno}); implement square-and-multiply manually.",
                    )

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
            msg = str(exc)
            results.append({"name": name, "passed": False, "status": "KO", "message": msg, "expected": "", "got": ""})
        except Exception:
            results.append({"name": name, "passed": False, "status": "CRASH", "message": traceback.format_exc(limit=4), "expected": "", "got": ""})

    def assert_eq(got, expected, label=""):
        if got != expected:
            prefix = f"{label}: " if label else ""
            raise AssertionError(f"{prefix}expected {expected!r}, got {got!r}")

    def assert_close(got, expected, tol=1e-6, label=""):
        if not isinstance(got, (int, float)) or abs(got - expected) > tol:
            prefix = f"{label}: " if label else ""
            raise AssertionError(f"{prefix}expected ~{expected!r} (tol={tol}), got {got!r}")

    def assert_raises(exc_type, fn, *args, **kwargs):
        try:
            res = fn(*args, **kwargs)
        except exc_type:
            return
        raise AssertionError(f"expected {exc_type.__name__} to be raised, got {res!r}")

    # ---------------- ex00: Huffman, Canonique & LZ77 ----------------
    if ex_id == "ex00":
        def t_ratio_prefix_avg():
            assert_close(mod.compression_ratio(33, 23), 23 / 33, label="ABRACADABRA ratio")
            assert_close(mod.compression_ratio(100, 50), 0.5, label="50% ratio")
            assert_close(mod.compression_ratio(100, 0), 0.0, label="0 compressed")
            assert_raises(ValueError, mod.compression_ratio, 0, 10)
            assert_raises(ValueError, mod.compression_ratio, -8, 4)
            assert_raises(ValueError, mod.compression_ratio, 10, -1)

            assert_eq(mod.is_prefix_code({"A": "0", "B": "10", "C": "11"}), True, "valid prefix")
            assert_eq(mod.is_prefix_code({"A": "0", "B": "01", "C": "11"}), False, "0 is prefix of 01")
            assert_eq(mod.is_prefix_code({"A": "0", "B": "0"}), False, "duplicate codeword")
            assert_eq(mod.is_prefix_code({"A": ""}), False, "empty codeword")
            assert_eq(mod.is_prefix_code({"A": "02"}), False, "non-binary codeword")
            assert_eq(mod.is_prefix_code({}), True, "empty dict")
            assert_close(
                mod.average_code_length(
                    {"A": 5, "B": 2, "R": 2, "C": 1, "D": 1},
                    {"A": "0", "C": "100", "D": "101", "B": "110", "R": "111"},
                ),
                23 / 11,
                tol=1e-6,
                label="avg len",
            )
            assert_close(mod.average_code_length({}, {}), 0.0, label="avg len empty")

        def _optimal_huffman_bits(text):
            import heapq
            from collections import Counter
            counts = Counter(text)
            if not counts:
                return 0
            if len(counts) == 1:
                return len(text)
            heap = list(counts.values())
            heapq.heapify(heap)
            total = 0
            while len(heap) > 1:
                a = heapq.heappop(heap)
                b = heapq.heappop(heap)
                total += a + b
                heapq.heappush(heap, a + b)
            return total

        def t_huffman_abracadabra():
            text = "ABRACADABRA"
            codes = mod.build_huffman_codes(text)
            assert_eq(set(codes.keys()), set(text), "alphabet keys")
            assert_eq(mod.is_prefix_code(codes), True, "must be prefix code")
            enc = mod.huffman_encode(text, codes)
            assert_eq(len(enc), 23, "ABRACADABRA optimal bit length is 23")
            assert_eq(mod.huffman_decode(enc, codes), text, "lossless round-trip")

        def t_huffman_optimality_and_edges():
            samples = [
                "aaaaabbbbcccdde",
                "the quick brown fox jumps over the lazy dog 0123456789",
                "zzzzzzzzzz",
                "ab",
            ]
            for s in samples:
                codes = mod.build_huffman_codes(s)
                assert_eq(set(codes.keys()), set(s), f"keys for {s[:10]!r}")
                assert_eq(mod.is_prefix_code(codes), True, f"prefix for {s[:10]!r}")
                enc = mod.huffman_encode(s, codes)
                opt = _optimal_huffman_bits(s)
                assert_eq(len(enc), opt, f"optimal bits for {s[:10]!r}")
                assert_eq(mod.huffman_decode(enc, codes), s, f"decode for {s[:10]!r}")
            assert_eq(mod.build_huffman_codes(""), {}, "empty text")
            assert_eq(mod.huffman_encode("", {}), "", "encode empty")
            assert_eq(mod.huffman_decode("", {}), "", "decode empty")
            assert_raises(ValueError, mod.huffman_decode, "101", {"A": "0", "B": "10"})
            assert_raises(ValueError, mod.huffman_decode, "012", {"A": "0", "B": "1"})

        def t_canonical_huffman():
            # poly2.pdf section 2.6 example
            canon = mod.canonical_huffman_codes({"D": 3, "B": 2, "C": 3, "A": 1})
            assert_eq(canon, {"A": "0", "B": "10", "C": "110", "D": "111"}, "poly2 canonical")
            assert_eq(mod.is_prefix_code(canon), True, "canonical is prefix code")
            # Tie-breaking by symbol name
            assert_eq(mod.canonical_huffman_codes({}), {}, "empty canonical")
            canon_ok = mod.canonical_huffman_codes({"A": 1, "B": 3, "C": 3, "D": 3, "R": 3})
            assert_eq(
                canon_ok,
                {"A": "0", "B": "100", "C": "101", "D": "110", "R": "111"},
                "ABRACADABRA canonical",
            )
            assert_raises(ValueError, mod.canonical_huffman_codes, {"A": 0, "B": 1})
            assert_raises(
                ValueError,
                mod.canonical_huffman_codes,
                {"E": 3, "A": 1, "C": 3, "B": 2, "D": 3},
            )

        def t_lz77_td9():
            # TD9 exact example with window_size=4
            td9_tokens = mod.lz77_encode("BCCBCCACCBC", window_size=4)
            assert_eq(
                td9_tokens,
                [(0, 0, "B"), (0, 0, "C"), (1, 1, "B"), (3, 2, "A"), (3, 2, "B"), (2, 1, None)],
                "TD9 BCCBCCACCBC window=4",
            )
            assert_eq(mod.lz77_decode(td9_tokens), "BCCBCCACCBC", "TD9 decode")

            # Unlimited window (window_size=None)
            unlim = mod.lz77_encode("BCCBCCACCBC")
            assert_eq(
                unlim,
                [(0, 0, "B"), (0, 0, "C"), (1, 1, "B"), (3, 2, "A"), (6, 4, None)],
                "BCCBCCACCBC unlimited",
            )
            assert_eq(mod.lz77_decode(unlim), "BCCBCCACCBC", "unlimited decode")

            # TD9 second example: ABCDABCDABCD with window_size=4
            tok2 = mod.lz77_encode("ABCDABCDABCD", window_size=4)
            assert_eq(
                tok2,
                [(0, 0, "A"), (0, 0, "B"), (0, 0, "C"), (0, 0, "D"), (4, 4, "A"), (4, 3, None)],
                "TD9 ABCDABCDABCD",
            )
            assert_eq(mod.lz77_decode(tok2), "ABCDABCDABCD", "ABCDABCDABCD decode")

            # Edge cases & validation
            assert_eq(mod.lz77_encode(""), [], "empty encode")
            assert_eq(mod.lz77_decode([]), "", "empty decode")
            assert_raises(ValueError, mod.lz77_encode, "ABC", 0)
            assert_raises(ValueError, mod.lz77_encode, "ABC", -3)
            assert_raises(ValueError, mod.lz77_decode, [(5, 1, "A")])
            assert_raises(ValueError, mod.lz77_decode, [(0, 0, None)])

        run_test("ratio_prefix_avg", t_ratio_prefix_avg)
        run_test("huffman_abracadabra_td", t_huffman_abracadabra)
        run_test("huffman_optimality_edges", t_huffman_optimality_and_edges)
        run_test("canonical_huffman_poly2", t_canonical_huffman)
        run_test("lz77_td9", t_lz77_td9)

    # ---------------- ex01: Hamming(7,4) & SECDED ----------------
    elif ex_id == "ex01":
        def t_distances():
            assert_eq(mod.hamming_distance("10110", "10011"), 2, "dist")
            assert_eq(mod.hamming_distance("0000", "0000"), 0, "dist 0")
            assert_raises(ValueError, mod.hamming_distance, "101", "10")
            assert_eq(mod.min_distance(["0000", "0111", "1010", "1101"]), 2, "TD7 example d_min=2")
            assert_raises(ValueError, mod.min_distance, ["0000"])
            assert_eq(mod.code_capabilities(2), (1, 0), "d_min=2")
            assert_eq(mod.code_capabilities(3), (2, 1), "d_min=3")
            assert_eq(mod.code_capabilities(4), (3, 1), "d_min=4")
            assert_eq(mod.code_capabilities(5), (4, 2), "d_min=5")
            assert_raises(ValueError, mod.code_capabilities, 0)

        def t_hamming_td7_example():
            cw = mod.hamming74_encode([1, 0, 1, 1])
            assert_eq(cw, [0, 1, 1, 0, 0, 1, 1], "TD7 encode 1011")
            assert_eq(mod.hamming74_syndrome(cw), 0, "clean syndrome")
            corrupted = [0, 1, 1, 0, 0, 0, 1]
            assert_eq(mod.hamming74_syndrome(corrupted), 6, "TD7 bit 6 flipped")
            orig_copy = list(corrupted)
            data, err = mod.hamming74_decode(corrupted)
            assert_eq(corrupted, orig_copy, "input list must not be mutated")
            assert_eq(data, [1, 0, 1, 1], "decoded data")
            assert_eq(err, 6, "corrected position")

        def t_hamming_exhaustive_all_16_and_1bit_errors():
            codewords = []
            for v in range(16):
                d = [(v >> 3) & 1, (v >> 2) & 1, (v >> 1) & 1, v & 1]
                cw = mod.hamming74_encode(d)
                assert_eq(len(cw), 7, "codeword len")
                codewords.append("".join(str(b) for b in cw))
                assert_eq(mod.hamming74_syndrome(cw), 0, f"syndrome 0 for {d}")
                dec, pos = mod.hamming74_decode(cw)
                assert_eq((dec, pos), (d, 0), f"clean decode {d}")
                for bit_idx in range(7):
                    noisy = list(cw)
                    noisy[bit_idx] ^= 1
                    assert_eq(mod.hamming74_syndrome(noisy), bit_idx + 1, f"syndrome pos {bit_idx + 1}")
                    dec2, pos2 = mod.hamming74_decode(noisy)
                    assert_eq((dec2, pos2), (d, bit_idx + 1), f"correct pos {bit_idx + 1}")
            assert_eq(mod.min_distance(codewords), 3, "Hamming(7,4) d_min == 3")

        def t_hamming_validation():
            assert_raises(ValueError, mod.hamming74_encode, [1, 0, 1])
            assert_raises(ValueError, mod.hamming74_encode, [1, 0, 2, 1])
            assert_raises(ValueError, mod.hamming74_syndrome, [0, 1, 0])
            assert_raises(ValueError, mod.hamming74_syndrome, [0, 1, 0, 1, 0, 1, 9])

        def t_secded():
            assert_eq(mod.secded_diagnose(0, 0), "OK")
            assert_eq(mod.secded_diagnose(0x25, 1), "SINGLE_DATA_ERROR")
            assert_eq(mod.secded_diagnose(0, 1), "PARITY_BIT_ERROR")
            assert_eq(mod.secded_diagnose(0x12, 0), "DOUBLE_ERROR")

        run_test("hamming_distance_capabilities", t_distances)
        run_test("hamming74_td7_example", t_hamming_td7_example)
        run_test("hamming74_exhaustive_1bit", t_hamming_exhaustive_all_16_and_1bit_errors)
        run_test("hamming74_validation", t_hamming_validation)
        run_test("secded_diagnose", t_secded)

    # ---------------- ex02: GF(2^n) & CRC ----------------
    elif ex_id == "ex02":
        def t_poly_ops():
            assert_eq(mod.poly_add(0b1011, 0b0110), 0b1101)
            assert_eq(mod.poly_add(0x57, 0x57), 0)
            assert_eq(mod.poly_mul(0xB, 0x6), 0x3A, "TD5 0xB * 0x6 = 0x3A")
            assert_eq(mod.poly_mul(0, 0x123), 0)
            q, r = mod.poly_divmod(0b11010110110000, 0b10011)
            assert_eq(r, 0b1110, "TD5 division remainder")
            assert_eq(mod.poly_add(mod.poly_mul(q, 0b10011), r), 0b11010110110000, "Euclidean identity")
            assert_raises(ZeroDivisionError, mod.poly_divmod, 0b101, 0)

        def t_gf256_mul():
            # Known AES GF(2^8) products modulo 0x11B
            assert_eq(mod.gf256_mul(0x57, 0x83, 0x11B), 0xC1, "AES 0x57 * 0x83")
            assert_eq(mod.gf256_mul(0x57, 0x13, 0x11B), 0xFE, "AES 0x57 * 0x13")
            assert_eq(mod.gf256_mul(0x02, 0x80, 0x11B), 0x1B, "AES x * x^7")
            assert_eq(mod.gf256_mul(0x02, 0x80, 0x11D), 0x1D, "QR x * x^7 mod 0x11D")
            assert_eq(mod.gf256_mul(0x00, 0xAB, 0x11B), 0x00)

        def t_gf256_inv():
            assert_raises(ZeroDivisionError, mod.gf256_inv, 0, 0x11B)
            assert_eq(mod.gf256_inv(1, 0x11B), 1)
            assert_eq(mod.gf256_inv(0x53, 0x11B), 0xCA, "AES inv(0x53)=0xCA")
            for a in (0x02, 0x03, 0x1F, 0x57, 0x80, 0xFF):
                inv_a = mod.gf256_inv(a, 0x11B)
                assert_eq(mod.gf256_mul(a, inv_a, 0x11B), 1, f"AES inv check {hex(a)}")
                inv_qr = mod.gf256_inv(a, 0x11D)
                assert_eq(mod.gf256_mul(a, inv_qr, 0x11D), 1, f"QR inv check {hex(a)}")

        def t_crc():
            assert_eq(mod.crc_compute(0b1101011011, 0b10011), 0b1110, "TD5 CRC")
            assert_eq(mod.crc_verify(0b11010110111110, 0b10011), True, "TD5 verify OK")
            assert_eq(mod.crc_verify(0b11010110111110 ^ (1 << 5), 0b10011), False, "TD5 verify 1-bit flip")
            assert_eq(mod.crc_compute(0b1101, 0b1011), 0b001, "Auto-test CRC")
            assert_eq(mod.crc_verify(0b1101001, 0b1011), True, "Auto-test verify")
            # CRC-8 polynomial x^8 + x^2 + x + 1 = 0x107
            msg = 0xDEADBEEF
            rem = mod.crc_compute(msg, 0x107)
            frame = (msg << 8) | rem
            assert_eq(mod.crc_verify(frame, 0x107), True, "CRC-8 verify")
            assert_eq(mod.crc_verify(frame ^ 1, 0x107), False, "CRC-8 flip")
            assert_raises(ValueError, mod.crc_compute, 0b101, 1)
            assert_raises(ValueError, mod.crc_verify, 0b101, 0)

        run_test("poly_add_mul_divmod", t_poly_ops)
        run_test("gf256_mul_aes_qr", t_gf256_mul)
        run_test("gf256_inv_aes_qr", t_gf256_inv)
        run_test("crc_compute_verify", t_crc)

    # ---------------- ex03: Arithmetique Modulaire ----------------
    elif ex_id == "ex03":
        def t_egcd():
            for a, b in [(80, 7), (240, 46), (17, 0), (0, 13), (-30, 18), (1071, 462)]:
                g, u, v = mod.egcd(a, b)
                assert_eq(g, math.gcd(a, b), f"gcd({a},{b})")
                assert_eq(a * u + b * v, g, f"Bezout({a},{b})")

        def t_mod_inv():
            assert_eq(mod.mod_inv(7, 80), 23, "TD8 inv(7, 80)")
            assert_eq(mod.mod_inv(4, 11), 3, "TD4 inv(4, 11)")
            assert_eq(mod.mod_inv(55, 89), 34, "TD4 inv(55, 89)")
            assert_eq(mod.mod_inv(-3, 11), 7, "negative base")
            assert_raises(ValueError, mod.mod_inv, 6, 9)
            assert_raises(ValueError, mod.mod_inv, 2, 1)

        def t_mod_pow():
            assert_eq(mod.mod_pow(42, 7, 187), 15, "TD8 42^7 mod 187")
            assert_eq(mod.mod_pow(15, 23, 187), 42, "TD8 15^23 mod 187")
            assert_eq(mod.mod_pow(5, 0, 13), 1, "exp 0")
            assert_eq(mod.mod_pow(5, 0, 1), 0, "mod 1")
            assert_eq(mod.mod_pow(-2, 5, 13), (-32) % 13, "negative base")
            # Large 256-bit exponent to ensure square-and-multiply O(log exp)
            big_exp = (1 << 256) - 189
            big_mod = (1 << 127) - 1
            assert_eq(mod.mod_pow(123456789, big_exp, big_mod), pow(123456789, big_exp, big_mod), "256-bit exp")
            assert_raises(ValueError, mod.mod_pow, 2, -1, 5)
            assert_raises(ValueError, mod.mod_pow, 2, 3, 0)

        def t_lcm_carmichael():
            assert_eq(mod.lcm(12, 18), 36, "lcm(12, 18)")
            assert_eq(mod.lcm(-12, 18), 36, "lcm negative")
            assert_eq(mod.lcm(0, 7), 0, "lcm with 0")
            # TD3 Ex. 4: a = 2^2 * 3^3 * 5^5, b = 2^5 * 3^3 * 5^2 -> lcm = 2^5 * 3^3 * 5^5
            assert_eq(mod.lcm(4 * 27 * 3125, 32 * 27 * 25), 32 * 27 * 3125, "TD3 Ex4 lcm")
            assert_eq(mod.carmichael_lambda(11, 17), 80, "TD8 lambda(11, 17) = 80")
            assert_eq(mod.carmichael_lambda(5, 11), 20, "lambda(5, 11) = 20")
            assert_raises(ValueError, mod.carmichael_lambda, 1, 17)
            assert_raises(ValueError, mod.carmichael_lambda, 11, 0)

        def t_prime_factors():
            assert_eq(mod.prime_factors(1), {}, "1 -> {}")
            assert_eq(mod.prime_factors(891), {3: 4, 11: 1}, "TD3 Ex2 891")
            assert_eq(mod.prime_factors(1111), {11: 1, 101: 1}, "TD3 Ex2 1111")
            assert_eq(mod.prime_factors(729), {3: 6}, "TD3 Ex2 729")
            assert_eq(mod.prime_factors(97), {97: 1}, "prime 97")
            assert_raises(ValueError, mod.prime_factors, 0)
            assert_raises(ValueError, mod.prime_factors, -12)

        def t_linear_congruence_and_fermat():
            # TD4 Ex. 1: 4x = 5 (mod 11) -> 4; 55x = 34 (mod 89) -> 88
            assert_eq(mod.solve_linear_congruence(4, 5, 11), 4, "TD4 4x=5 mod 11")
            assert_eq(mod.solve_linear_congruence(55, 34, 89), 88, "TD4 55x=34 mod 89")
            assert_eq(mod.solve_linear_congruence(7, 1, 80), 23, "7x=1 mod 80")
            assert_raises(ValueError, mod.solve_linear_congruence, 6, 3, 9)
            assert_raises(ValueError, mod.solve_linear_congruence, 2, 1, 1)

            # corps_fini.pdf section 2.2: Fermat inverse a^(p-2) mod p
            assert_eq(mod.mod_inv_fermat(4, 11), 3, "inv_fermat(4, 11)")
            assert_eq(mod.mod_inv_fermat(17, 41), 29, "TD3 inv_fermat(17, 41)")
            assert_eq(mod.mod_inv_fermat(55, 89), 34, "inv_fermat(55, 89)")
            assert_raises(ValueError, mod.mod_inv_fermat, 0, 11)
            assert_raises(ValueError, mod.mod_inv_fermat, 22, 11)
            assert_raises(ValueError, mod.mod_inv_fermat, 3, 1)

        run_test("egcd", t_egcd)
        run_test("mod_inv", t_mod_inv)
        run_test("mod_pow_fast", t_mod_pow)
        run_test("lcm_and_carmichael", t_lcm_carmichael)
        run_test("prime_factors_td3", t_prime_factors)
        run_test("linear_congruence_fermat", t_linear_congruence_and_fermat)

    # ---------------- ex04: RSA ----------------
    elif ex_id == "ex04":
        def t_is_prime():
            for p in (2, 3, 5, 11, 17, 97, 7919, 104729, 1000000007):
                assert_eq(mod.is_prime(p), True, f"prime {p}")
            for c in (-7, 0, 1, 4, 9, 15, 187, 561, 1105, 1729, 1000000009 * 3):
                assert_eq(mod.is_prime(c), False, f"composite {c}")

        def t_rsa_td8_examples():
            # TD8 Example 1
            n, e, d = mod.rsa_keygen(11, 17, 7)
            assert_eq((n, e, d), (187, 7, 23), "TD8 ex1 keygen")
            c = mod.rsa_encrypt_int(42, e, n)
            assert_eq(c, 15, "TD8 ex1 encrypt 42")
            assert_eq(mod.rsa_decrypt_int(c, d, n), 42, "TD8 ex1 decrypt 15")
            # TD8 Example 2 (Carmichael lambda=80 -> d=27)
            n2, e2, d2 = mod.rsa_keygen(11, 17, 3)
            assert_eq((n2, e2, d2), (187, 3, 27), "TD8 ex2 keygen")
            sig = mod.rsa_sign(63, d2, n2)
            assert_eq(sig, 57, "TD8 ex2 sign 63")
            assert_eq(mod.rsa_verify(63, sig, e2, n2), True, "TD8 ex2 verify OK")
            assert_eq(mod.rsa_verify(63, 42, e2, n2), False, "TD8 ex2 verify forged")
            # Auto-test p=5, q=11, e=3 -> n=55, lambda=20, d=7
            assert_eq(mod.rsa_keygen(5, 11, 3), (55, 3, 7), "Auto-test keygen")

        def t_rsa_bytes_roundtrip():
            n, e, d = mod.rsa_keygen(61, 53, 17)
            msg = b"42 L2-INFO CCC RSA!"
            ct = mod.rsa_encrypt_bytes(msg, e, n)
            assert_eq(len(ct), len(msg), "ciphertext block count")
            assert all(isinstance(x, int) and 0 <= x < n for x in ct), "ciphertext range"
            assert_eq(mod.rsa_decrypt_bytes(ct, d, n), msg, "bytes round-trip")

        def t_rsa_validation():
            assert_raises(ValueError, mod.rsa_keygen, 15, 17, 7)
            assert_raises(ValueError, mod.rsa_keygen, 11, 11, 7)
            assert_raises(ValueError, mod.rsa_keygen, 11, 17, 4)
            assert_raises(ValueError, mod.rsa_encrypt_int, -1, 7, 187)
            assert_raises(ValueError, mod.rsa_encrypt_int, 187, 7, 187)
            assert_raises(ValueError, mod.rsa_decrypt_int, 200, 23, 187)
            assert_raises(ValueError, mod.rsa_encrypt_bytes, b"A", 7, 187)

        run_test("is_prime", t_is_prime)
        run_test("rsa_td8_examples", t_rsa_td8_examples)
        run_test("rsa_bytes_roundtrip", t_rsa_bytes_roundtrip)
        run_test("rsa_validation", t_rsa_validation)

    # ---------------- ex05 (BONUS): GHASH ----------------
    elif ex_id == "ex05":
        def ref_gf128_mul(a, b):
            p = (1 << 128) | 0x87
            res = 0
            for _ in range(128):
                if b & 1:
                    res ^= a
                carry = a >> 127
                a = (a << 1)
                if carry:
                    a ^= p
                b >>= 1
            return res & ((1 << 128) - 1)

        def t_gf128_td5():
            assert_eq(mod.gf128_mul(0xB, 0x6), 0x3A, "TD5 0xB * 0x6")
            assert_eq(mod.gf128_mul((1 << 127) | (1 << 6), 0x2), 0x7, "TD5 (X^127+X^6)*X = 0x7")
            assert_eq(mod.gf128_mul(0, (1 << 127) - 1), 0, "mul by 0")
            a = 0x0123456789ABCDEFFEDCBA9876543210
            b = 0xFFEEDDCCBBAA99887766554433221100
            expected = ref_gf128_mul(a, b)
            assert_eq(mod.gf128_mul(a, b), expected, "full 128-bit mul")
            assert_eq(mod.gf128_mul(b, a), expected, "commutativity")

        def t_ghash_blocks_linearity():
            h = 0x66E94BD4EF8A2C3B884CFA59CA342B2E
            x1 = 0x0388DACE60B6A392F328C2B971B2FE78
            x2 = 0x112233445566778899AABBCCDDEEFF00
            x3 = 0x00000000000000000000000000000080
            y = mod.ghash_blocks(h, [x1, x2, x3])
            h2 = ref_gf128_mul(h, h)
            h3 = ref_gf128_mul(h2, h)
            ref_y = ref_gf128_mul(x1, h3) ^ ref_gf128_mul(x2, h2) ^ ref_gf128_mul(x3, h)
            assert_eq(y, ref_y, "Y3 = X1*H^3 ^ X2*H^2 ^ X3*H")
            # TD5 delta property: modifying X1 by delta shifts Y3 by delta * H^3
            delta = 0x00000000000000010000000000000001
            y_mod = mod.ghash_blocks(h, [x1 ^ delta, x2, x3])
            assert_eq(y ^ y_mod, ref_gf128_mul(delta, h3), "TD5 linearity delta*H^3")

        def t_ghash_bytes_and_tag():
            h = 0xB83B533708BF535D0AA6E52980D53B78
            aad = b"header-v1"
            ct = b"ciphertext-payload-1234567890"
            s_mask = 0x42424242424242424242424242424242

            def pad16(data):
                if not data:
                    return []
                rem = len(data) % 16
                if rem:
                    data = data + b"\x00" * (16 - rem)
                return [int.from_bytes(data[i:i+16], "big") for i in range(0, len(data), 16)]

            blocks = pad16(aad) + pad16(ct) + [((len(aad) * 8) << 64) | (len(ct) * 8)]
            ref = 0
            for blk in blocks:
                ref = ref_gf128_mul(ref ^ blk, h)

            got = mod.ghash(h, aad, ct)
            assert_eq(got, ref, "ghash(h, aad, ct)")
            tag = ref ^ s_mask
            assert_eq(mod.verify_ghash_tag(h, aad, ct, s_mask, tag), True, "valid tag")
            assert_eq(mod.verify_ghash_tag(h, aad, ct + b"!", s_mask, tag), False, "tampered ct")
            assert_eq(mod.verify_ghash_tag(h, b"header-v2", ct, s_mask, tag), False, "tampered aad")
            assert_eq(mod.verify_ghash_tag(h, aad, ct, s_mask, tag ^ 1), False, "tampered tag")

        run_test("gf128_mul_td5", t_gf128_td5)
        run_test("ghash_blocks_linearity", t_ghash_blocks_linearity)
        run_test("ghash_bytes_and_tag", t_ghash_bytes_and_tag)

    print(json.dumps({"results": results}))
    """
)


def grade_exercise(project_root: str, ex_id: str) -> ExerciseGradeResult:
    """Grade one exercise of ring03_ccc inside an isolated subprocess."""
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

    ast_status, ast_msg = _check_ast(target_file, ex.ex_id)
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
    """Return the ModuleSpec for Ring 03 (CCC)."""
    return ModuleSpec(
        module_id=MODULE_ID,
        ring=3,
        name="Compression, Correction & Cryptographie",
        course_ref="fac_cmtm/eprel-cours/Code correcteur Compression Cryptographie",
        language="Python 3",
        directory=MODULE_DIR,
        xp=1400,
        prerequisites=["ring02_graphes"],
        description=(
            "Compression (Huffman, Huffman canonique, LZ77), codes lineaires Hamming(7,4) et SECDED, "
            "corps finis GF(2^8) & CRC, arithmetique modulaire CCC, RSA Carmichael et GHASH (GF(2^128))."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
