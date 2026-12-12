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
        title="Relations Binaires & Propriétés",
        files=["ex00/relations.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Une relation sur A est réflexive si (a, a) ∈ R pour tout a ∈ A ; attention à la relation vide sur un ensemble non vide.",
            "Pour les classes d'équivalence, vérifiez d'abord is_equivalence puis regroupez {x ∈ A | (a, x) ∈ R} en frozenset uniques.",
            "Pour la fermeture transitive (Roy-Warshall), itérez sur chaque pivot k ∈ A : si (i, k) ∈ R et (k, j) ∈ R alors ajoutez (i, j).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Représentations, Degrés & Graphes Spéciaux",
        files=["ex01/representations.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Un graphe simple non orienté a une matrice carrée symétrique à valeurs dans {0, 1} avec une diagonale entièrement nulle.",
            "Pour verify_handshaking : en non orienté m = sum(d(x)) // 2 (chaque arête apparaît deux fois) ; en orienté m = sum(d^+) = sum(d^-).",
            "Pour transpose_graph, initialisez tous les sommets de adj comme clés (même ceux sans prédécesseurs) puis inversez chaque arc u -> v en v -> u.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Parcours BFS, DFS, Connexité & Cycles",
        files=["ex02/parcours.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Triez toujours les voisins avec sorted(adj[u]) avant de les empiler/enfiler pour garantir un parcours déterministe.",
            "Pour has_cycle_directed, utilisez un DFS à 3 couleurs (0=blanc, 1=gris/en cours, 2=noir/terminé) : un arc vers un sommet gris révèle un circuit.",
            "Un graphe non orienté est biparti ssi il est 2-coloriable par BFS sur chaque composante connexe sans conflit de couleur.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex03",
        title="Tri Topologique & Composantes Fortement Connexes",
        files=["ex03/dag_cfc.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Pour Kahn déterministe, stockez les sommets de degré entrant 0 dans un tas min (heapq) et décrémentez le degré entrant des voisins.",
            "Pour Kosaraju : 1) DFS pour obtenir l'ordre de fin décroissant, 2) DFS sur le graphe transposé dans cet ordre pour extraire chaque CFC.",
            "Pour condensation_graph, mappez chaque sommet vers l'indice de sa CFC et ajoutez l'arc comp(u) -> comp(v) uniquement si comp(u) != comp(v).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex04",
        title="Plus Courts Chemins & Arbres Couvrants",
        files=["ex04/chemins_arbres.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Dans Dijkstra, vérifiez l'absence de poids négatifs (ValueError) et utilisez heapq avec (dist, sommet) en ignorant les entrées obsolètes.",
            "Dans Bellman-Ford, relâchez tous les arcs |V| - 1 fois, puis une |V|-ième passe sur les sommets accessibles détecte un cycle absorbant.",
            "Dans Kruskal, triez les arêtes par poids croissant et utilisez Union-Find (find avec compression de chemin + union par rang).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex05",
        title="BONUS : Graphes Eulériens & Coloration",
        files=["ex05/euler_coloration.py"],
        points=25,
        is_bonus=True,
        hints=[
            "Théorème d'Euler : tous les sommets de degré > 0 doivent être dans la même composante connexe ; 0 sommet impair => 'cycle', 2 => 'path', sinon 'none'.",
            "Pour Hierholzer en non orienté, démarrez d'un sommet de degré impair (si 'path') ou d'un sommet de degré > 0 (si 'cycle'), et consommez chaque arête dans les deux sens.",
            "Welsh-Powell : triez les sommets par (-deg(u), u), attribuez la couleur c au premier sommet non colorié puis à tout sommet non colorié non adjacent à un sommet déjà de couleur c.",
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
            f"Exception attendue {exc_type.__name__}, reçue {type(other).__name__}|||{exc_type.__name__}|||{type(other).__name__}"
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
# TD5 ex.1: E = {1,2,3,4}, blocs {1,2} et {3,4}
def t_td5_ex1_equivalence():
    u = {1, 2, 3, 4}
    r = {(1,1),(1,2),(2,1),(2,2),(3,3),(3,4),(4,3),(4,4)}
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
    # Auto-test gr.html Q1: A={0..4}, y = 4 - x
    u = {0, 1, 2, 3, 4}
    r = {(x, 4 - x) for x in u}
    assert_eq(mod.is_reflexive(u, r), False, "y=4-x non réflexive")
    assert_eq(mod.is_symmetric(u, r), True, "y=4-x symétrique")
    assert_eq(mod.is_antisymmetric(u, r), False, "y=4-x non antisymétrique")
    assert_eq(mod.is_transitive(u, r), False, "y=4-x non transitive")
    assert_raises(ValueError, mod.equivalence_classes, u, r)

def t_empty_and_identity():
    u = {1, 2}
    assert_eq(mod.is_reflexive(u, set()), False, "Vide sur non-vide non réflexive")
    assert_eq(mod.is_symmetric(u, set()), True, "Vide symétrique")
    assert_eq(mod.is_antisymmetric(u, set()), True, "Vide antisymétrique")
    assert_eq(mod.is_transitive(u, set()), True, "Vide transitive")
    ident = {(1, 1), (2, 2)}
    assert_eq(mod.is_equivalence(u, ident), True, "Égalité est équivalence")
    assert_eq(mod.is_order(u, ident), True, "Égalité est aussi ordre")

def t_divisibility_order():
    # TD5 ex.8: divisibilité sur {2, 3, 4, 6, 12}
    u = {2, 3, 4, 6, 12}
    r = {(a, b) for a in u for b in u if b % a == 0}
    assert_eq(mod.is_order(u, r), True, "Divisibilité est un ordre")
    mins, maxs = mod.minimal_maximal_elements(u, r)
    assert_eq(mins, {2, 3}, "Minimaux de {2,3,4,6,12}")
    assert_eq(maxs, {12}, "Maximaux de {2,3,4,6,12}")

def t_order_error():
    u = {1, 2}
    r = {(1, 1), (2, 2), (1, 2), (2, 1)}
    assert_eq(mod.is_order(u, r), False, "Non antisymétrique => pas ordre")
    assert_raises(ValueError, mod.minimal_maximal_elements, u, r)

def t_roy_warshall():
    u = {1, 2, 3, 4}
    r = {(1, 2), (2, 3), (3, 4)}
    expected = {(1, 2), (2, 3), (3, 4), (1, 3), (2, 4), (1, 4)}
    assert_eq(mod.transitive_closure(u, r), expected, "Fermeture transitive chaîne 1->2->3->4")
    # Avec cycle
    r_cyc = {(1, 2), (2, 1)}
    assert_eq(mod.transitive_closure({1, 2}, r_cyc), {(1, 1), (1, 2), (2, 1), (2, 2)}, "Fermeture cycle 2")

run_test("td5_ex1_equivalence", t_td5_ex1_equivalence)
run_test("congruence_mod3", t_congruence_mod3)
run_test("antidiagonal_trap", t_antidiagonal_trap)
run_test("empty_and_identity", t_empty_and_identity)
run_test("divisibility_order", t_divisibility_order)
run_test("order_error_on_non_order", t_order_error)
run_test("roy_warshall_transitive_closure", t_roy_warshall)
""",
    "ex01": r"""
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

def t_degrees_and_handshaking_undirected():
    adj = {0: [1, 2], 1: [0, 2, 3], 2: [0, 1], 3: [1]}
    assert_eq(mod.degrees_undirected(adj), {0: 2, 1: 3, 2: 2, 3: 1}, "degrees_undirected")
    valid, s_deg, m = mod.verify_handshaking(adj, directed=False)
    assert_eq((valid, s_deg, m), (True, 8, 4), "handshaking non orienté")

def t_in_out_degrees_and_handshaking_directed():
    adj = {"a": ["b", "c"], "b": ["c"], "c": [], "d": ["a"]}
    assert_eq(
        mod.in_out_degrees(adj),
        {"a": (1, 2), "b": (1, 1), "c": (2, 0), "d": (0, 1)},
        "in_out_degrees",
    )
    valid, s_out, m = mod.verify_handshaking(adj, directed=True)
    assert_eq((valid, s_out, m), (True, 4, 4), "handshaking orienté")

def t_is_simple_graph():
    simple = [[0, 1, 0], [1, 0, 1], [0, 1, 0]]
    loop = [[1, 1], [1, 0]]
    asymmetric = [[0, 1], [0, 0]]
    multi = [[0, 2], [2, 0]]
    assert_eq(mod.is_simple_graph(simple), True, "Graphe simple valide")
    assert_eq(mod.is_simple_graph(loop), False, "Boucle sur diagonale")
    assert_eq(mod.is_simple_graph(asymmetric), False, "Matrice non symétrique")
    assert_eq(mod.is_simple_graph(multi), False, "Arête multiple")

def t_regular_and_complete():
    c4 = {0: [1, 3], 1: [0, 2], 2: [1, 3], 3: [2, 0]}
    k4 = {i: [j for j in range(4) if j != i] for i in range(4)}
    star = {0: [1, 2, 3], 1: [0], 2: [0], 3: [0]}
    assert_eq(mod.is_regular(c4), (True, 2), "C4 est 2-régulier")
    assert_eq(mod.is_complete(c4), False, "C4 n'est pas complet")
    assert_eq(mod.is_regular(k4), (True, 3), "K4 est 3-régulier")
    assert_eq(mod.is_complete(k4), True, "K4 est complet")
    assert_eq(mod.is_regular(star), (False, None), "Étoile non régulière")

def t_transpose_graph():
    adj = {0: [1, 2], 1: [2], 2: [], 3: [0]}
    t = mod.transpose_graph(adj)
    assert_eq(t, {0: [3], 1: [0], 2: [0, 1], 3: []}, "transpose_graph")

run_test("matrix_adj_roundtrip", t_matrix_adj_roundtrip)
run_test("degrees_and_handshaking_undirected", t_degrees_and_handshaking_undirected)
run_test("in_out_degrees_and_handshaking_directed", t_in_out_degrees_and_handshaking_directed)
run_test("is_simple_graph", t_is_simple_graph)
run_test("regular_and_complete", t_regular_and_complete)
run_test("transpose_graph", t_transpose_graph)
""",
    "ex02": r"""
def t_bfs_deterministic():
    adj = {
        "A": ["C", "B"],
        "B": ["A", "D", "E"],
        "C": ["A", "F"],
        "D": ["B"],
        "E": ["B", "F"],
        "F": ["C", "E"],
        "Z": [],
    }
    order, dist = mod.bfs(adj, "A")
    assert_eq(order, ["A", "B", "C", "D", "E", "F"], "Ordre BFS lexicographique")
    assert_eq(dist, {"A": 0, "B": 1, "C": 1, "D": 2, "E": 2, "F": 2}, "Distances BFS")

def t_dfs_deterministic():
    adj = {
        "A": ["C", "B"],
        "B": ["A", "E", "D"],
        "C": ["A", "F"],
        "D": ["B"],
        "E": ["B", "F"],
        "F": ["C", "E"],
    }
    order = mod.dfs(adj, "A")
    assert_eq(order, ["A", "B", "D", "E", "F", "C"], "Ordre DFS lexicographique")

def t_connected_components():
    adj = {0: [1], 1: [0, 2], 2: [1], 3: [4], 4: [3], 5: []}
    comps = mod.connected_components(adj)
    assert_eq({frozenset(c) for c in comps}, {frozenset({0,1,2}), frozenset({3,4}), frozenset({5})}, "Composantes connexes")

def t_cycle_undirected():
    tree = {0: [1, 2], 1: [0, 3], 2: [0], 3: [1]}
    cyclic = {0: [1, 2], 1: [0, 2], 2: [0, 1], 3: []}
    assert_eq(mod.has_cycle_undirected(tree), False, "Arbre sans cycle")
    assert_eq(mod.has_cycle_undirected(cyclic), True, "Triangle avec cycle")

def t_cycle_directed():
    dag = {0: [1, 2], 1: [3], 2: [3], 3: []}
    cyc = {0: [1], 1: [2], 2: [0], 3: [1]}
    assert_eq(mod.has_cycle_directed(dag), False, "DAG sans circuit")
    assert_eq(mod.has_cycle_directed(cyc), True, "Graphe orienté avec circuit")

def t_bipartite():
    # K_{2,3} + sommet isolé
    bip = {0: [2, 3, 4], 1: [2, 3, 4], 2: [0, 1], 3: [0, 1], 4: [0, 1], 5: []}
    ok, col = mod.is_bipartite(bip)
    assert_eq(ok, True, "K_{2,3} est biparti")
    assert_true(col is not None and set(col.keys()) == set(bip.keys()), "Tous sommets coloriés")
    assert_true(set(col.values()).issubset({0, 1}), "Couleurs dans {0, 1}")
    for u, nbrs in bip.items():
        for v in nbrs:
            assert_true(col[u] != col[v], f"Conflit sur arête ({u}, {v})")
    # C5 (cycle impair)
    c5 = {i: [(i - 1) % 5, (i + 1) % 5] for i in range(5)}
    ok2, col2 = mod.is_bipartite(c5)
    assert_eq((ok2, col2), (False, None), "C5 non biparti")

run_test("bfs_deterministic", t_bfs_deterministic)
run_test("dfs_deterministic", t_dfs_deterministic)
run_test("connected_components", t_connected_components)
run_test("cycle_undirected", t_cycle_undirected)
run_test("cycle_directed", t_cycle_directed)
run_test("is_bipartite", t_bipartite)
""",
    "ex03": r"""
def t_kahn_dag():
    adj = {
        "A": ["C", "D"],
        "B": ["D"],
        "C": ["E"],
        "D": ["E"],
        "E": [],
    }
    order = mod.kahn_topological_sort(adj)
    assert_eq(order, ["A", "B", "C", "D", "E"], "Tri topologique Kahn déterministe")

def t_kahn_cycle():
    adj = {0: [1], 1: [2], 2: [1]}
    assert_eq(mod.kahn_topological_sort(adj), None, "Kahn renvoie None sur circuit")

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

def t_condensation_graph():
    adj = {
        0: [1],
        1: [2],
        2: [0, 3],
        3: [4],
        4: [5],
        5: [3],
        6: [5],
    }
    comps, dag = mod.condensation_graph(adj)
    expected_comps = {frozenset({0, 1, 2}), frozenset({3, 4, 5}), frozenset({6})}
    assert_eq(set(comps), expected_comps, "Composantes du graphe condensé")
    idx = {c: i for i, c in enumerate(comps)}
    c012 = idx[frozenset({0, 1, 2})]
    c345 = idx[frozenset({3, 4, 5})]
    c6 = idx[frozenset({6})]
    assert_eq(dag[c012], {c345}, "Arc {0,1,2} -> {3,4,5}")
    assert_eq(dag[c345], set(), "{3,4,5} est un puits")
    assert_eq(dag[c6], {c345}, "Arc {6} -> {3,4,5}")
    # Le graphe condensé doit être un DAG (Kahn != None)
    dag_list = {k: list(v) for k, v in dag.items()}
    assert_true(mod.kahn_topological_sort(dag_list) is not None, "Condensé est acyclique")

run_test("kahn_dag", t_kahn_dag)
run_test("kahn_cycle", t_kahn_cycle)
run_test("scc_classic", t_scc_classic)
run_test("condensation_graph", t_condensation_graph)
""",
    "ex04": r"""
import math

def t_dijkstra_and_path():
    adj = {
        "A": [("B", 4), ("C", 1)],
        "B": [("E", 4)],
        "C": [("B", 2), ("D", 4)],
        "D": [("E", 4)],
        "E": [],
        "Z": [],
    }
    dist, pred = mod.dijkstra(adj, "A")
    assert_eq(dist["A"], 0, "dist A")
    assert_eq(dist["C"], 1, "dist C")
    assert_eq(dist["B"], 3, "dist B")
    assert_eq(dist["D"], 5, "dist D")
    assert_eq(dist["E"], 7, "dist E")
    assert_true(math.isinf(dist["Z"]), "Z inaccessible -> inf")
    assert_eq(mod.reconstruct_path(pred, "A", "E"), ["A", "C", "B", "E"], "Chemin A->E")
    assert_eq(mod.reconstruct_path(pred, "A", "Z"), None, "Chemin A->Z None")

def t_dijkstra_negative_raises():
    adj = {"A": [("B", -1)], "B": []}
    assert_raises(ValueError, mod.dijkstra, adj, "A")

def t_bellman_ford_negative_edges():
    adj = {
        "S": [("A", 4), ("B", 5)],
        "A": [("C", 3)],
        "B": [("A", -2)],
        "C": [],
    }
    res = mod.bellman_ford(adj, "S")
    assert_true(res is not None, "Pas de cycle absorbant")
    dist, pred = res
    assert_eq(dist, {"S": 0, "A": 3, "B": 5, "C": 6}, "Distances Bellman-Ford")
    assert_eq(mod.reconstruct_path(pred, "S", "C"), ["S", "B", "A", "C"], "Chemin S->C")

def t_bellman_ford_negative_cycle():
    adj = {
        "S": [("A", 1)],
        "A": [("B", 2)],
        "B": [("C", -5)],
        "C": [("A", 1)],
    }
    assert_eq(mod.bellman_ford(adj, "S"), None, "Cycle absorbant détecté")

def t_kruskal_mst():
    vertices = ["A", "B", "C", "D", "E"]
    edges = [
        ("A", "B", 2),
        ("A", "C", 3),
        ("B", "C", 1),
        ("B", "D", 4),
        ("C", "D", 5),
        ("C", "E", 6),
        ("D", "E", 2),
    ]
    mst_edges, total = mod.kruskal_mst(vertices, edges)
    assert_eq(len(mst_edges), 4, "ACM sur 5 sommets a 4 arêtes")
    assert_eq(total, 9, "Poids total ACM = 1 + 2 + 4 + 2 = 9")
    # Vérifier acyclicité & connexité de l'ACM
    parent = {v: v for v in vertices}
    def find(x):
        while parent[x] != x:
            x = parent[x]
        return x
    for u, v, w in mst_edges:
        ru, rv = find(u), find(v)
        assert_true(ru != rv, "L'ACM ne doit pas contenir de cycle")
        parent[ru] = rv
    assert_eq(len({find(v) for v in vertices}), 1, "L'ACM doit être connexe")

run_test("dijkstra_and_path", t_dijkstra_and_path)
run_test("dijkstra_negative_raises", t_dijkstra_negative_raises)
run_test("bellman_ford_negative_edges", t_bellman_ford_negative_edges)
run_test("bellman_ford_negative_cycle", t_bellman_ford_negative_cycle)
run_test("kruskal_mst", t_kruskal_mst)
""",
    "ex05": r"""
from collections import Counter

def _verify_euler_walk(adj, walk, expect_cycle):
    edges = Counter()
    for u, nbrs in adj.items():
        for v in nbrs:
            if (u, v) <= (v, u):
                edges[(u, v)] += 1
    m = sum(edges.values())
    assert_true(walk is not None, "Hierholzer ne doit pas renvoyer None")
    assert_eq(len(walk), m + 1, f"Longueur marche attendue {m+1}")
    used = Counter()
    for a, b in zip(walk, walk[1:]):
        key = (a, b) if (a, b) <= (b, a) else (b, a)
        used[key] += 1
    assert_eq(used, edges, "Chaque arête doit être parcourue exactement une fois")
    if expect_cycle and m > 0:
        assert_eq(walk[0], walk[-1], "Cycle eulérien doit revenir au départ")

def t_euler_cycle():
    # Octaèdre / 2 triangles partageant un sommet
    adj = {
        0: [1, 2, 3, 4],
        1: [0, 2],
        2: [0, 1],
        3: [0, 4],
        4: [0, 3],
    }
    assert_eq(mod.eulerian_status(adj), "cycle", "Statut cycle eulérien")
    walk = mod.hierholzer(adj)
    _verify_euler_walk(adj, walk, expect_cycle=True)

def t_euler_path():
    # Maison (K4 sans une arête + toit) -> 2 sommets de degré impair
    adj = {
        0: [1, 2],
        1: [0, 2, 3],
        2: [0, 1, 3],
        3: [1, 2],
    }
    assert_eq(mod.eulerian_status(adj), "path", "Statut chaîne eulérienne")
    walk = mod.hierholzer(adj)
    _verify_euler_walk(adj, walk, expect_cycle=False)

def t_euler_none_k4():
    k4 = {i: [j for j in range(4) if j != i] for i in range(4)}
    assert_eq(mod.eulerian_status(k4), "none", "K4 n'est pas eulérien (4 sommets impairs)")
    assert_eq(mod.hierholzer(k4), None, "Hierholzer renvoie None sur K4")

def t_euler_disconnected():
    adj = {0: [1, 2], 1: [0, 2], 2: [0, 1], 3: [4, 5], 4: [3, 5], 5: [3, 4]}
    assert_eq(mod.eulerian_status(adj), "none", "2 triangles disjoints => non eulérien")
    assert_eq(mod.hierholzer(adj), None, "Hierholzer None si non connexe")

def t_welsh_powell():
    # Graphe de Petersen / C5 + K4
    c5 = {i: [(i - 1) % 5, (i + 1) % 5] for i in range(5)}
    col = mod.welsh_powell_coloring(c5)
    assert_eq(mod.is_valid_coloring(c5, col), True, "Coloration valide sur C5")
    assert_eq(len(set(col.values())), 3, "C5 nécessite 3 couleurs")

    k4 = {i: [j for j in range(4) if j != i] for i in range(4)}
    col_k4 = mod.welsh_powell_coloring(k4)
    assert_eq(mod.is_valid_coloring(k4, col_k4), True, "Coloration valide sur K4")
    assert_eq(len(set(col_k4.values())), 4, "K4 nécessite 4 couleurs")

    bad = {0: 0, 1: 0, 2: 1, 3: 2}
    assert_eq(mod.is_valid_coloring(k4, bad), False, "Coloration invalide détectée")

run_test("euler_cycle", t_euler_cycle)
run_test("euler_path", t_euler_path)
run_test("euler_none_k4", t_euler_none_k4)
run_test("euler_disconnected", t_euler_disconnected)
run_test("welsh_powell_coloring", t_welsh_powell)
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
            "Relations binaires (équivalence, ordre, Roy-Warshall), représentations "
            "et degrés, parcours BFS/DFS, DAG & CFC, plus courts chemins (Dijkstra, "
            "Bellman-Ford), ACM (Kruskal) et bonus eulérien/coloration."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
