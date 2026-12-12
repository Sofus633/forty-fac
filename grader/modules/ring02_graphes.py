"""Moulinette grader plugin for Ring 02 - Graphes et Relations (ring02_graphes)."""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
import time
from typing import Any

from grader.types import ExerciseGradeResult, ExerciseSpec, ModuleSpec, TestCaseResult

FORBIDDEN_IMPORTS = {"networkx", "igraph", "scipy"}
SUBPROCESS_TIMEOUT = 10

EXERCISES: list[ExerciseSpec] = [
    ExerciseSpec(
        ex_id="ex00",
        title="Relations Binaires, Composition & Équivalence",
        files=["ex00/relations.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Une relation sur A est réflexive si (a, a) ∈ R pour tout a ∈ A ; attention à la relation vide sur un ensemble non vide.",
            "Convention RelationSlide : R2 o R1 = {(a, c) | ∃b, (a, b) ∈ R1 et (b, c) ∈ R2} ; R^0 est la diagonale {(a, a) | a ∈ A}.",
            "Pour les classes d'équivalence, vérifiez d'abord is_equivalence puis regroupez {x ∈ A | (a, x) ∈ R} en frozenset uniques.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Relations d'Ordre, Bornes, Hasse & Treillis",
        files=["ex01/ordres_hasse.py"],
        points=20,
        is_bonus=False,
        hints=[
            "sup(B) est le plus petit élément (least_element) des majorants de B ; inf(B) est le plus grand élément des minorants de B.",
            "Pour le diagramme de Hasse, gardez (a, b) ∈ R avec a != b uniquement s'il n'existe aucun c intermédiaire distinct tel que (a, c) ∈ R et (c, b) ∈ R.",
            "Un ensemble ordonné est un treillis ssi toute paire {x, y} possède à la fois un supremum et un infimum.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Représentations, Degrés, Sous-graphes & Puissances de Matrices",
        files=["ex02/representations.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Un graphe simple non orienté a une matrice carrée symétrique à valeurs dans {0, 1} avec une diagonale entièrement nulle.",
            "Pour complement_graph, reliez chaque sommet u à tous les v != u qui ne sont pas voisins de u dans adj (triés).",
            "Pour is_connected_matrix, calculez S = sum_{i=1}^n A^i : pour n >= 2, le graphe est connexe ssi tous les coefficients de S sont > 0.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex03",
        title="Connexité, Cycles, Graphes Bipartis, Arbres & Euler",
        files=["ex03/connexite_arbres.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Un graphe non orienté non vide est un arbre ssi il est connexe et sans cycle (ou connexe avec exactement n - 1 arêtes).",
            "Pour spanning_tree, vérifiez d'abord la connexité (et non-vacuité), puis construisez l'arbre par parcours en ajoutant uniquement les arêtes vers des sommets non visités.",
            "Théorème d'Euler : tous les sommets de degré > 0 doivent être dans la même composante connexe ; 0 sommet impair => 'cycle', 2 => 'path', sinon 'none'.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex04",
        title="Graphes Orientés : Sources/Puits, Circuits, Tri Topologique & CFC",
        files=["ex04/orientes_dag.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Une source a d^-(x) == 0 et un puits a d^+(x) == 0 ; un sommet isolé est à la fois source et puits.",
            "Pour topological_sort, retirez itérativement les sources (d^- == 0) et décrémentez d^- de leurs successeurs ; si moins de n sommets sortent, il y a un circuit.",
            "Pour strongly_connected_components, deux sommets sont dans la même CFC s'ils sont mutuellement accessibles (Kosaraju, Tarjan ou accessibilité mutuelle).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex05",
        title="BONUS : Arborescences & Validation Eulérien/Hamiltonien",
        files=["ex05/arborescences.py"],
        points=25,
        is_bonus=True,
        hints=[
            "Une arborescence (non vide) a une unique racine r (d^-(r) == 0), d^-(x) == 1 pour tout x != r, et tous les sommets sont atteignables depuis r.",
            "Pour is_valid_eulerian_trail, comparez le multi-ensemble (Counter) des arêtes non orientées parcourues par trail avec celui du graphe adj.",
            "Pour is_valid_hamiltonian_cycle, vérifiez n >= 3, len(cycle) == n + 1, cycle[0] == cycle[-1], tous les sommets visités une fois et chaque pas présent dans adj.",
        ],
    ),
]

_EX_MAP = {ex.ex_id: ex for ex in EXERCISES}


def _check_ast_and_imports(file_path: str) -> tuple[str | None, str]:
    try:
        with open(file_path, "r", encoding="utf-8") as fh:
            source = fh.read()
    except OSError as exc:
        return "MISSING_FILE", f"Impossible de lire {file_path}: {exc}"

    try:
        tree = ast.parse(source, filename=file_path)
    except SyntaxError as exc:
        return "COMPILE_ERROR", f"Erreur de syntaxe ligne {exc.lineno}: {exc.msg}"

    found_forbidden: set[str] = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for alias in node.names:
                root = alias.name.split(".")[0]
                if root in FORBIDDEN_IMPORTS:
                    found_forbidden.add(root)
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                root = node.module.split(".")[0]
                if root in FORBIDDEN_IMPORTS:
                    found_forbidden.add(root)
        elif isinstance(node, ast.Call):
            func_name = None
            if isinstance(node.func, ast.Name):
                func_name = node.func.id
            elif isinstance(node.func, ast.Attribute):
                func_name = node.func.attr
            if func_name in {"__import__", "import_module"} and node.args:
                arg0 = node.args[0]
                if isinstance(arg0, ast.Constant) and isinstance(arg0.value, str):
                    root = arg0.value.split(".")[0]
                    if root in FORBIDDEN_IMPORTS:
                        found_forbidden.add(root)

    if found_forbidden:
        mods = ", ".join(sorted(found_forbidden))
        return "FORBIDDEN", f"Import(s) interdit(s) détecté(s) : {mods}"

    return None, ""


_RUNNER_PREAMBLE = r"""
import importlib.util
import io
import json
import sys
import traceback

SENTINEL = "__MOULINETTE_RESULT_JSON__"
student_path = sys.argv[1]

results = []

def _load_module(path):
    spec = importlib.util.spec_from_file_location("student_mod", path)
    mod = importlib.util.module_from_spec(spec)
    buf = io.StringIO()
    old_out = sys.stdout
    sys.stdout = buf
    try:
        spec.loader.exec_module(mod)
    finally:
        sys.stdout = old_out
    return mod

def run_test(name, fn):
    buf = io.StringIO()
    old_out = sys.stdout
    sys.stdout = buf
    try:
        fn()
    except NotImplementedError:
        results.append({
            "name": name,
            "passed": False,
            "status": "NOT_IMPLEMENTED",
            "message": "Fonction non implémentée (NotImplementedError)",
            "expected": "",
            "got": "",
        })
    except AssertionError as exc:
        msg = str(exc)
        expected, got = "", ""
        if "|||" in msg:
            parts = msg.split("|||", 2)
            msg = parts[0]
            if len(parts) > 1:
                expected = parts[1]
            if len(parts) > 2:
                got = parts[2]
        results.append({
            "name": name,
            "passed": False,
            "status": "KO",
            "message": msg or "Assertion échouée",
            "expected": expected,
            "got": got,
        })
    except Exception as exc:
        tb = traceback.format_exc(limit=4)
        results.append({
            "name": name,
            "passed": False,
            "status": "CRASH",
            "message": f"{type(exc).__name__}: {exc}",
            "expected": "",
            "got": tb.strip(),
        })
    else:
        results.append({
            "name": name,
            "passed": True,
            "status": "OK",
            "message": "",
            "expected": "",
            "got": "",
        })
    finally:
        sys.stdout = old_out

def assert_eq(got, expected, msg=""):
    if got != expected:
        raise AssertionError(f"{msg or 'Valeur inattendue'}|||{expected!r}|||{got!r}")

def assert_true(cond, msg="", expected="True", got="False"):
    if not cond:
        raise AssertionError(f"{msg or 'Condition fausse'}|||{expected}|||{got}")

def assert_raises(exc_type, fn, *args, **kwargs):
    try:
        res = fn(*args, **kwargs)
    except exc_type:
        return
    except NotImplementedError:
        raise
    except Exception as other:
        raise AssertionError(
            f"Exception attendue {exc_type.__name__}, reçue {type(other).__name__}"
            f"|||{exc_type.__name__}|||{type(other).__name__}"
        )
    raise AssertionError(
        f"Devait lever {exc_type.__name__}|||{exc_type.__name__}|||retour {res!r}"
    )

try:
    mod = _load_module(student_path)
except Exception as exc:
    sys.__stdout__.write(SENTINEL + json.dumps({
        "import_error": f"{type(exc).__name__}: {exc}\n{traceback.format_exc(limit=4)}",
        "results": [],
    }))
    sys.exit(0)
"""

_RUNNER_EPILOGUE = r"""
sys.__stdout__.write(SENTINEL + json.dumps({"import_error": "", "results": results}))
"""

_TEST_SCRIPTS: dict[str, str] = {
    "ex00": r"""
def t_td5_ex1_equivalence():
    u = {1, 2, 3, 4}
    r = {(1, 1), (1, 2), (2, 1), (2, 2), (3, 3), (3, 4), (4, 3), (4, 4)}
    assert_eq(mod.is_reflexive(u, r), True, "TD5 ex1 réflexive")
    assert_eq(mod.is_symmetric(u, r), True, "TD5 ex1 symétrique")
    assert_eq(mod.is_antisymmetric(u, r), False, "TD5 ex1 antisymétrique")
    assert_eq(mod.is_transitive(u, r), True, "TD5 ex1 transitive")
    assert_eq(mod.is_equivalence(u, r), True, "TD5 ex1 équivalence")
    classes = mod.equivalence_classes(u, r)
    assert_eq(set(classes), {frozenset({1, 2}), frozenset({3, 4})}, "Classes TD5 ex1")

def t_congruence_mod3():
    u = set(range(6))
    r = {(a, b) for a in u for b in u if (a - b) % 3 == 0}
    assert_eq(mod.is_equivalence(u, r), True, "Congruence mod 3")
    classes = mod.equivalence_classes(u, r)
    assert_eq(
        set(classes),
        {frozenset({0, 3}), frozenset({1, 4}), frozenset({2, 5})},
        "Classes mod 3",
    )

def t_antidiagonal_trap():
    u = {0, 1, 2, 3, 4}
    r = {(x, 4 - x) for x in u}
    assert_eq(mod.is_reflexive(u, r), False, "y=4-x non réflexive")
    assert_eq(mod.is_symmetric(u, r), True, "y=4-x symétrique")
    assert_eq(mod.is_antisymmetric(u, r), False, "y=4-x non antisymétrique")
    assert_eq(mod.is_transitive(u, r), False, "y=4-x non transitive")
    assert_raises(ValueError, mod.equivalence_classes, u, r)

def t_relation_matrix_and_composition():
    ordered = [1, 2, 3]
    r1 = {(1, 2), (2, 3)}
    r2 = {(2, 1), (3, 1)}
    assert_eq(
        mod.relation_to_matrix(ordered, r1),
        [[0, 1, 0], [0, 0, 1], [0, 0, 0]],
        "Matrice booléenne M_R1",
    )
    # R2 o R1 = {(a, c) | exists b: (a, b) in R1 and (b, c) in R2}
    # (1, 2) in R1 and (2, 1) in R2 => (1, 1); (2, 3) in R1 and (3, 1) in R2 => (2, 1)
    assert_eq(mod.compose_relations(r2, r1), {(1, 1), (2, 1)}, "Composition R2 o R1")
    # R1 o R2 : (2, 1) in R2 and (1, 2) in R1 => (2, 2); (3, 1) in R2 and (1, 2) in R1 => (3, 2)
    assert_eq(mod.compose_relations(r1, r2), {(2, 2), (3, 2)}, "Composition R1 o R2")

def t_relation_power():
    u = {1, 2, 3, 4}
    r = {(1, 2), (2, 3), (3, 4)}
    assert_eq(mod.relation_power(u, r, 0), {(1, 1), (2, 2), (3, 3), (4, 4)}, "R^0 = Δ_A")
    assert_eq(mod.relation_power(u, r, 1), r, "R^1 = R")
    assert_eq(mod.relation_power(u, r, 2), {(1, 3), (2, 4)}, "R^2")
    assert_eq(mod.relation_power(u, r, 3), {(1, 4)}, "R^3")
    assert_eq(mod.relation_power(u, r, 4), set(), "R^4 vide")
    assert_raises(ValueError, mod.relation_power, u, r, -1)

def t_empty_and_identity():
    u = {1, 2}
    assert_eq(mod.is_reflexive(u, set()), False, "Vide sur non-vide non réflexive")
    assert_eq(mod.is_symmetric(u, set()), True, "Vide symétrique")
    assert_eq(mod.is_antisymmetric(u, set()), True, "Vide antisymétrique")
    assert_eq(mod.is_transitive(u, set()), True, "Vide transitive")
    ident = {(1, 1), (2, 2)}
    assert_eq(mod.is_equivalence(u, ident), True, "Égalité est équivalence")

run_test("td5_ex1_equivalence", t_td5_ex1_equivalence)
run_test("congruence_mod3", t_congruence_mod3)
run_test("antidiagonal_trap", t_antidiagonal_trap)
run_test("relation_matrix_and_composition", t_relation_matrix_and_composition)
run_test("relation_power", t_relation_power)
run_test("empty_and_identity", t_empty_and_identity)
""",
    "ex01": r"""
def t_order_and_total():
    u = {1, 2, 3, 4, 6, 12}
    div = {(a, b) for a in u for b in u if b % a == 0}
    assert_eq(mod.is_order(u, div), True, "Divisibilité est un ordre")
    assert_eq(mod.is_total_order(u, div), False, "Divisibilité n'est pas total")

    u_tot = {1, 2, 3, 4}
    leq = {(a, b) for a in u_tot for b in u_tot if a <= b}
    assert_eq(mod.is_order(u_tot, leq), True, "<= est un ordre")
    assert_eq(mod.is_total_order(u_tot, leq), True, "<= est un ordre total")

    non_order = {(1, 1), (2, 2), (1, 2), (2, 1)}
    assert_eq(mod.is_order({1, 2}, non_order), False, "Non antisymétrique => pas ordre")
    assert_eq(mod.is_total_order({1, 2}, non_order), False, "Pas ordre total")

def t_bounds_extrema_and_maximal():
    u = {1, 2, 3, 4, 6, 12}
    div = {(a, b) for a in u for b in u if b % a == 0}
    assert_eq(mod.upper_bounds(u, div, {2, 3}), {6, 12}, "Majorants de {2, 3}")
    assert_eq(mod.lower_bounds(u, div, {2, 3}), {1}, "Minorants de {2, 3}")
    assert_eq(mod.greatest_element(u, div, {2, 3}), None, "Pas de max pour {2, 3}")
    assert_eq(mod.least_element(u, div, {2, 3}), None, "Pas de min pour {2, 3}")
    assert_eq(mod.supremum(u, div, {2, 3}), 6, "sup({2, 3}) = ppcm = 6")
    assert_eq(mod.infimum(u, div, {2, 3}), 1, "inf({2, 3}) = pgcd = 1")
    assert_eq(mod.maximal_elements(u, div, {2, 3, 4, 6}), {4, 6}, "Maximaux de {2,3,4,6}")
    assert_eq(mod.least_element(u, div, {2, 4, 6}), 2, "min({2, 4, 6}) = 2")
    assert_eq(mod.greatest_element(u, div, {1, 2, 4}), 4, "max({1, 2, 4}) = 4")

def t_hasse_diagram():
    u = {1, 2, 3, 4, 6, 12}
    div = {(a, b) for a in u for b in u if b % a == 0}
    expected = {(1, 2), (1, 3), (2, 4), (2, 6), (3, 6), (4, 12), (6, 12)}
    assert_eq(mod.hasse_diagram(u, div), expected, "Diagramme de Hasse diviseurs de 12")

def t_is_lattice():
    u12 = {1, 2, 3, 4, 6, 12}
    div12 = {(a, b) for a in u12 for b in u12 if b % a == 0}
    assert_eq(mod.is_lattice(u12, div12), True, "Diviseurs de 12 forment un treillis")

    u_no1 = {2, 3, 4, 6, 12}
    div_no1 = {(a, b) for a in u_no1 for b in u_no1 if b % a == 0}
    assert_eq(mod.is_lattice(u_no1, div_no1), False, "Sans 1, {2, 3} n'a pas d'inf")

    # Papillon: a < c, a < d, b < c, b < d (pas de sup pour {a, b})
    u_pap = {"a", "b", "c", "d"}
    r_pap = {(x, x) for x in u_pap} | {("a", "c"), ("a", "d"), ("b", "c"), ("b", "d")}
    assert_eq(mod.is_lattice(u_pap, r_pap), False, "Papillon n'est pas un treillis")

def t_order_errors():
    u = {1, 2}
    bad = {(1, 1), (2, 2), (1, 2), (2, 1)}
    assert_raises(ValueError, mod.upper_bounds, u, bad, {1})
    assert_raises(ValueError, mod.hasse_diagram, u, bad)
    leq = {(1, 1), (2, 2), (1, 2)}
    assert_raises(ValueError, mod.lower_bounds, u, leq, {1, 99})

run_test("order_and_total", t_order_and_total)
run_test("bounds_extrema_and_maximal", t_bounds_extrema_and_maximal)
run_test("hasse_diagram", t_hasse_diagram)
run_test("is_lattice", t_is_lattice)
run_test("order_errors", t_order_errors)
""",
    "ex02": r"""
def t_matrix_adj_roundtrip():
    mat = [
        [0, 1, 1, 0],
        [1, 0, 1, 1],
        [1, 1, 0, 0],
        [0, 1, 0, 0],
    ]
    adj = mod.matrix_to_adj_list(mat)
    assert_eq(adj, {0: [1, 2], 1: [0, 2, 3], 2: [0, 1], 3: [1]}, "matrix_to_adj_list")
    mat2 = mod.adj_list_to_matrix(adj, 4)
    assert_eq(mat2, mat, "adj_list_to_matrix")

def t_degrees_and_handshaking():
    adj = {0: [1, 2], 1: [0, 2, 3], 2: [0, 1], 3: [1]}
    assert_eq(mod.degrees_undirected(adj), {0: 2, 1: 3, 2: 2, 3: 1}, "degrees_undirected")
    valid, s_deg, m = mod.verify_handshaking(adj, directed=False)
    assert_eq((valid, s_deg, m), (True, 8, 4), "handshaking non orienté")

    d_adj = {"a": ["b", "c"], "b": ["c"], "c": [], "d": ["a"]}
    assert_eq(
        mod.in_out_degrees(d_adj),
        {"a": (1, 2), "b": (1, 1), "c": (2, 0), "d": (0, 1)},
        "in_out_degrees",
    )
    valid2, s_out, m2 = mod.verify_handshaking(d_adj, directed=True)
    assert_eq((valid2, s_out, m2), (True, 4, 4), "handshaking orienté")

def t_simple_regular_complete():
    simple = [[0, 1, 0], [1, 0, 1], [0, 1, 0]]
    loop = [[1, 1], [1, 0]]
    asymmetric = [[0, 1], [0, 0]]
    multi = [[0, 2], [2, 0]]
    assert_eq(mod.is_simple_graph(simple), True, "Graphe simple valide")
    assert_eq(mod.is_simple_graph(loop), False, "Boucle sur diagonale")
    assert_eq(mod.is_simple_graph(asymmetric), False, "Matrice non symétrique")
    assert_eq(mod.is_simple_graph(multi), False, "Arête multiple")

    c4 = {0: [1, 3], 1: [0, 2], 2: [1, 3], 3: [2, 0]}
    k4 = {i: [j for j in range(4) if j != i] for i in range(4)}
    star = {0: [1, 2, 3], 1: [0], 2: [0], 3: [0]}
    assert_eq(mod.is_regular(c4), (True, 2), "C4 est 2-régulier")
    assert_eq(mod.is_complete(c4), False, "C4 n'est pas complet")
    assert_eq(mod.is_regular(k4), (True, 3), "K4 est 3-régulier")
    assert_eq(mod.is_complete(k4), True, "K4 est complet")
    assert_eq(mod.is_regular(star), (False, None), "Étoile non régulière")

def t_complement_and_induced():
    c4 = {0: [1, 3], 1: [0, 2], 2: [1, 3], 3: [2, 0]}
    comp = mod.complement_graph(c4)
    assert_eq(comp, {0: [2], 1: [3], 2: [0], 3: [1]}, "Complémentaire de C4")

    sub = mod.induced_subgraph(c4, {0, 1, 2})
    assert_eq(
        {k: sorted(v) for k, v in sub.items()},
        {0: [1], 1: [0, 2], 2: [1]},
        "Sous-graphe induit sur {0, 1, 2}",
    )
    assert_raises(ValueError, mod.induced_subgraph, c4, {0, 99})

def t_matrix_power_and_connected():
    # Triangle K3 : A^2 a 2 sur la diagonale et 1 hors diagonale
    k3 = [[0, 1, 1], [1, 0, 1], [1, 1, 0]]
    assert_eq(mod.matrix_power_walks(k3, 0), [[1, 0, 0], [0, 1, 0], [0, 0, 1]], "A^0 = I_3")
    assert_eq(mod.matrix_power_walks(k3, 2), [[2, 1, 1], [1, 2, 1], [1, 1, 2]], "A^2 pour K3")
    assert_eq(mod.matrix_power_walks(k3, 3), [[2, 3, 3], [3, 2, 3], [3, 3, 2]], "A^3 pour K3")
    assert_raises(ValueError, mod.matrix_power_walks, k3, -1)

    p3 = [[0, 1, 0], [1, 0, 1], [0, 1, 0]]
    disconn = [
        [0, 1, 0, 0],
        [1, 0, 0, 0],
        [0, 0, 0, 1],
        [0, 0, 1, 0],
    ]
    assert_eq(mod.is_connected_matrix(p3), True, "P3 connexe")
    assert_eq(mod.is_connected_matrix(disconn), False, "2 arêtes disjointes non connexes")
    assert_eq(mod.is_connected_matrix([[0]]), True, "1 sommet connexe")

run_test("matrix_adj_roundtrip", t_matrix_adj_roundtrip)
run_test("degrees_and_handshaking", t_degrees_and_handshaking)
run_test("simple_regular_complete", t_simple_regular_complete)
run_test("complement_and_induced", t_complement_and_induced)
run_test("matrix_power_and_connected", t_matrix_power_and_connected)
""",
    "ex03": r"""
def t_connected_components():
    adj = {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3], 5: []}
    comps = mod.connected_components(adj)
    assert_eq(
        {frozenset(c) for c in comps},
        {frozenset({0, 1, 2}), frozenset({3, 4}), frozenset({5})},
        "Composantes connexes",
    )

def t_cycle_and_bipartite():
    tree = {0: [1, 2], 1: [0, 3], 2: [0], 3: [1]}
    cyclic = {0: [1, 2], 1: [0, 2], 2: [0, 1], 3: []}
    assert_eq(mod.has_cycle_undirected(tree), False, "Arbre sans cycle")
    assert_eq(mod.has_cycle_undirected(cyclic), True, "Triangle avec cycle")

    bip = {0: [2, 3, 4], 1: [2, 3, 4], 2: [0, 1], 3: [0, 1], 4: [0, 1], 5: []}
    ok, col = mod.is_bipartite(bip)
    assert_eq(ok, True, "K_{2,3} est biparti")
    assert_true(col is not None and set(col.keys()) == set(bip.keys()), "Tous sommets coloriés")
    assert_true(set(col.values()).issubset({0, 1}), "Couleurs dans {0, 1}")
    for u, nbrs in bip.items():
        for v in nbrs:
            assert_true(col[u] != col[v], f"Conflit sur arête ({u}, {v})")

    c5 = {i: [(i - 1) % 5, (i + 1) % 5] for i in range(5)}
    assert_eq(mod.is_bipartite(c5), (False, None), "C5 non biparti")

def t_tree_and_forest():
    tree = {0: [1, 2], 1: [0, 3], 2: [0], 3: [1]}
    forest = {0: [1], 1: [0], 2: [3], 3: [2]}
    cyc = {0: [1, 2], 1: [0, 2], 2: [0, 1]}
    assert_eq(mod.is_tree(tree), True, "Arbre valide")
    assert_eq(mod.is_forest(tree), True, "Un arbre est une forêt")
    assert_eq(mod.is_tree(forest), False, "Forêt non connexe n'est pas un arbre")
    assert_eq(mod.is_forest(forest), True, "Forêt sans cycle")
    assert_eq(mod.is_tree(cyc), False, "Triangle n'est pas un arbre")
    assert_eq(mod.is_forest(cyc), False, "Triangle n'est pas une forêt")
    assert_eq(mod.is_tree({}), False, "Graphe vide n'est pas un arbre")

def t_spanning_tree():
    k4 = {i: [j for j in range(4) if j != i] for i in range(4)}
    st = mod.spanning_tree(k4)
    assert_eq(set(st.keys()), set(k4.keys()), "Mêmes sommets dans l'arbre couvrant")
    edges = set()
    for u, nbrs in st.items():
        for v in nbrs:
            assert_true(v in k4[u], f"Arête ({u}, {v}) absente du graphe d'origine")
            assert_true(u in st[v], f"Arbre couvrant non symétrique sur ({u}, {v})")
            edges.add((min(u, v), max(u, v)))
    assert_eq(len(edges), 3, "Un arbre couvrant sur 4 sommets a 3 arêtes")
    assert_eq(mod.is_tree(st), True, "Le résultat doit être un arbre")

    disconn = {0: [1], 1: [0], 2: [3], 3: [2]}
    assert_raises(ValueError, mod.spanning_tree, disconn)
    assert_raises(ValueError, mod.spanning_tree, {})

def t_eulerian_status():
    two_tri = {0: [1, 2, 3, 4], 1: [0, 2], 2: [0, 1], 3: [0, 4], 4: [0, 3]}
    house = {0: [1, 2], 1: [0, 2, 3], 2: [0, 1, 3], 3: [1, 2]}
    k4 = {i: [j for j in range(4) if j != i] for i in range(4)}
    disconn = {0: [1, 2], 1: [0, 2], 2: [0, 1], 3: [4, 5], 4: [3, 5], 5: [3, 4]}
    assert_eq(mod.eulerian_status(two_tri), "cycle", "Cycle eulérien")
    assert_eq(mod.eulerian_status(house), "path", "Chaîne eulérienne")
    assert_eq(mod.eulerian_status(k4), "none", "K4 non eulérien")
    assert_eq(mod.eulerian_status(disconn), "none", "Non connexe => none")

run_test("connected_components", t_connected_components)
run_test("cycle_and_bipartite", t_cycle_and_bipartite)
run_test("tree_and_forest", t_tree_and_forest)
run_test("spanning_tree", t_spanning_tree)
run_test("eulerian_status", t_eulerian_status)
""",
    "ex04": r"""
def t_sources_and_sinks():
    adj = {"A": ["B", "C"], "B": ["D"], "C": ["D"], "D": [], "Z": []}
    sources, sinks = mod.sources_and_sinks(adj)
    assert_eq(sources, {"A", "Z"}, "Sources attendues")
    assert_eq(sinks, {"D", "Z"}, "Puits attendus")

def t_underlying_undirected():
    adj = {0: [1, 2], 1: [0], 2: [2], 3: []}
    und = mod.underlying_undirected(adj)
    assert_eq(
        und,
        {0: [1, 2], 1: [0], 2: [0], 3: []},
        "Graphe non orienté sous-jacent simple",
    )

def t_has_cycle_directed():
    dag = {0: [1, 2], 1: [3], 2: [3], 3: []}
    cyc = {0: [1], 1: [2], 2: [0], 3: [1]}
    loop = {0: [0], 1: []}
    assert_eq(mod.has_cycle_directed(dag), False, "DAG sans circuit")
    assert_eq(mod.has_cycle_directed(cyc), True, "Circuit détecté")
    assert_eq(mod.has_cycle_directed(loop), True, "Boucle = circuit de longueur 1")

def t_topological_sort():
    adj = {"A": ["C", "D"], "B": ["D"], "C": ["E"], "D": ["E"], "E": []}
    order = mod.topological_sort(adj)
    assert_true(order is not None, "DAG possède un tri topologique")
    assert_eq(len(order), len(adj), "Tous les sommets présents")
    assert_eq(set(order), set(adj.keys()), "Permutation exacte des sommets")
    pos = {v: i for i, v in enumerate(order)}
    for u, nbrs in adj.items():
        for v in nbrs:
            assert_true(pos[u] < pos[v], f"Arc ({u}, {v}) violé dans {order}")

    cyc = {0: [1], 1: [2], 2: [1]}
    assert_eq(mod.topological_sort(cyc), None, "Circuit => None")

def t_scc_classic():
    adj = {
        0: [1],
        1: [2],
        2: [0, 3],
        3: [4],
        4: [5],
        5: [3],
        6: [5],
    }
    sccs = mod.strongly_connected_components(adj)
    expected = {frozenset({0, 1, 2}), frozenset({3, 4, 5}), frozenset({6})}
    assert_eq({frozenset(c) for c in sccs}, expected, "CFC classiques")

run_test("sources_and_sinks", t_sources_and_sinks)
run_test("underlying_undirected", t_underlying_undirected)
run_test("has_cycle_directed", t_has_cycle_directed)
run_test("topological_sort", t_topological_sort)
run_test("scc_classic", t_scc_classic)
""",
    "ex05": r"""
def t_arborescence_valid():
    adj = {
        "r": ["a", "b"],
        "a": ["c", "d"],
        "b": ["e"],
        "c": [],
        "d": [],
        "e": [],
    }
    assert_eq(mod.is_arborescence(adj), True, "Arborescence valide")
    assert_eq(mod.arborescence_root(adj), "r", "Racine = r")
    assert_eq(mod.arborescence_leaves(adj), {"c", "d", "e"}, "Feuilles")
    assert_eq(
        mod.arborescence_depths(adj),
        {"r": 0, "a": 1, "b": 1, "c": 2, "d": 2, "e": 2},
        "Profondeurs",
    )
    sub = mod.sub_arborescence(adj, "a")
    assert_eq(
        {k: sorted(v) for k, v in sub.items()},
        {"a": ["c", "d"], "c": [], "d": []},
        "Sous-arborescence enracinée en a",
    )
    assert_raises(ValueError, mod.sub_arborescence, adj, "z")

def t_arborescence_invalid():
    # Diamant : sommet 3 a d^- = 2
    diamond = {0: [1, 2], 1: [3], 2: [3], 3: []}
    # 2 racines
    forest = {0: [1], 1: [], 2: [3], 3: []}
    # Cycle + racine isolée
    cycle_comp = {0: [], 1: [2], 2: [1]}
    assert_eq(mod.is_arborescence(diamond), False, "Diamant n'est pas une arborescence")
    assert_eq(mod.is_arborescence(forest), False, "Forêt orientée n'est pas une arborescence")
    assert_eq(mod.is_arborescence(cycle_comp), False, "Composante cyclique inaccessible")
    assert_eq(mod.is_arborescence({}), False, "Graphe vide")
    assert_eq(mod.arborescence_root(diamond), None, "Pas de racine pour diamant")
    assert_raises(ValueError, mod.arborescence_leaves, diamond)
    assert_raises(ValueError, mod.arborescence_depths, forest)
    assert_raises(ValueError, mod.sub_arborescence, diamond, 0)

def t_valid_eulerian_trail():
    house = {0: [1, 2], 1: [0, 2, 3], 2: [0, 1, 3], 3: [1, 2]}
    # 5 arêtes: (0,1), (0,2), (1,2), (1,3), (2,3) -> degrés 2,3,3,2
    assert_eq(mod.is_valid_eulerian_trail(house, [1, 0, 2, 1, 3, 2]), True, "Chaîne valide")
    assert_eq(mod.is_valid_eulerian_trail(house, [1, 0, 2, 3]), False, "Arêtes manquantes")
    assert_eq(mod.is_valid_eulerian_trail(house, [1, 0, 2, 1, 0, 2]), False, "Arête répétée")
    assert_eq(mod.is_valid_eulerian_trail(house, [0, 3, 1, 2, 0, 1]), False, "Arête inexistante")

    tri = {0: [1, 2], 1: [0, 2], 2: [0, 1]}
    assert_eq(mod.is_valid_eulerian_trail(tri, [0, 1, 2, 0]), True, "Cycle eulérien valide")

def t_valid_hamiltonian_cycle():
    c4 = {0: [1, 3], 1: [0, 2], 2: [1, 3], 3: [2, 0]}
    assert_eq(mod.is_valid_hamiltonian_cycle(c4, [0, 1, 2, 3, 0]), True, "Cycle hamiltonien C4")
    assert_eq(mod.is_valid_hamiltonian_cycle(c4, [0, 1, 2, 3]), False, "Non fermé")
    assert_eq(mod.is_valid_hamiltonian_cycle(c4, [0, 1, 2, 0]), False, "Sommet 3 manquant")
    assert_eq(mod.is_valid_hamiltonian_cycle(c4, [0, 2, 1, 3, 0]), False, "Arête (0,2) absente")
    k2 = {0: [1], 1: [0]}
    assert_eq(mod.is_valid_hamiltonian_cycle(k2, [0, 1, 0]), False, "K2 (n < 3) sans cycle ham.")

run_test("arborescence_valid", t_arborescence_valid)
run_test("arborescence_invalid", t_arborescence_invalid)
run_test("valid_eulerian_trail", t_valid_eulerian_trail)
run_test("valid_hamiltonian_cycle", t_valid_hamiltonian_cycle)
""",
}


def grade_exercise(project_root: str, ex_id: str) -> ExerciseGradeResult:
    t0 = time.monotonic()
    ex = _EX_MAP[ex_id]
    rel_file = ex.files[0]
    student_file = os.path.join(project_root, "ring02_graphes", rel_file)

    if not os.path.isfile(student_file):
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status="MISSING_FILE",
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            tests=[],
            trace=f"Fichier introuvable : {rel_file}",
            duration_ms=int((time.monotonic() - t0) * 1000),
        )

    err_status, err_msg = _check_ast_and_imports(student_file)
    if err_status is not None:
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status=err_status,
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            tests=[],
            trace=err_msg,
            duration_ms=int((time.monotonic() - t0) * 1000),
        )

    script = _RUNNER_PREAMBLE + _TEST_SCRIPTS[ex_id] + _RUNNER_EPILOGUE
    try:
        proc = subprocess.run(
            [sys.executable, "-I", "-c", script, student_file],
            capture_output=True,
            text=True,
            timeout=SUBPROCESS_TIMEOUT,
        )
    except subprocess.TimeoutExpired:
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status="TIMEOUT",
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            tests=[],
            trace=f"Temps d'exécution dépassé ({SUBPROCESS_TIMEOUT}s) — boucle infinie ?",
            duration_ms=int((time.monotonic() - t0) * 1000),
        )

    sentinel = "__MOULINETTE_RESULT_JSON__"
    if sentinel not in proc.stdout:
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status="CRASH",
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            tests=[],
            trace=f"Exécution interrompue (code {proc.returncode}).\n{proc.stderr.strip()}",
            duration_ms=int((time.monotonic() - t0) * 1000),
        )

    payload_str = proc.stdout.split(sentinel)[-1]
    payload: dict[str, Any] = json.loads(payload_str)

    if payload.get("import_error"):
        return ExerciseGradeResult(
            ex_id=ex.ex_id,
            title=ex.title,
            status="CRASH",
            score=0,
            max_score=ex.points,
            is_bonus=ex.is_bonus,
            tests=[],
            trace=f"Erreur lors de l'import du fichier :\n{payload['import_error']}",
            duration_ms=int((time.monotonic() - t0) * 1000),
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
        for item in payload["results"]
    ]

    passed_count = sum(1 for t in tests if t.passed)
    not_impl_count = sum(1 for t in tests if t.status == "NOT_IMPLEMENTED")
    crash_count = sum(1 for t in tests if t.status == "CRASH")

    if tests and passed_count == len(tests):
        status = "OK"
        score = ex.points
    elif tests and not_impl_count == len(tests):
        status = "NOT_IMPLEMENTED"
        score = 0
    elif crash_count > 0 and passed_count == 0 and not_impl_count == 0:
        status = "CRASH"
        score = 0
    else:
        status = "KO"
        score = 0

    trace_lines = [
        f"[{t.status}] {t.name}" + (f" — {t.message}" if t.message else "")
        for t in tests
    ]
    return ExerciseGradeResult(
        ex_id=ex.ex_id,
        title=ex.title,
        status=status,
        score=score,
        max_score=ex.points,
        is_bonus=ex.is_bonus,
        tests=tests,
        trace="\n".join(trace_lines),
        duration_ms=int((time.monotonic() - t0) * 1000),
    )


def get_module_spec() -> ModuleSpec:
    return ModuleSpec(
        module_id="ring02_graphes",
        ring=2,
        name="Graphes et Relations",
        course_ref="fac_cmtm/Graphes_et_relations",
        language="Python 3",
        directory="ring02_graphes",
        xp=1200,
        prerequisites=[],
        description=(
            "Relations binaires (composition, puissances, équivalence), relations "
            "d'ordre (bornes, Hasse, treillis), représentations et puissances de "
            "matrices, connexité/biparti/arbres/Euler, graphes orientés (tri "
            "topologique, CFC) et bonus arborescences & validation eulérien/hamiltonien."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
