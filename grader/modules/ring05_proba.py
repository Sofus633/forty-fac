"""Moulinette grader plugin for Ring 05 - Analyse et Probabilités (ring05_proba)."""

from __future__ import annotations

import ast
import json
import os
import subprocess
import sys
import time
from typing import Any

from grader.types import ExerciseGradeResult, ExerciseSpec, ModuleSpec, TestCaseResult

FORBIDDEN_IMPORTS = {"numpy", "scipy", "sympy", "pandas"}
SUBPROCESS_TIMEOUT = 10

EXERCISES: list[ExerciseSpec] = [
    ExerciseSpec(
        ex_id="ex00",
        title="Dénombrement, Algèbre d'Événements & Bayes",
        files=["ex00/denombrement_bayes.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Utilisez math.factorial(n), math.perm(n, k) et math.comb(n, k) (stdlib) après avoir validé n >= 0 et k >= 0.",
            "Pour l'algèbre d'événements : P(A U B) = P(A)+P(B)-P(A∩B), P(A Δ B) = P(A)+P(B)-2P(A∩B), P(A|B) = P(A∩B)/P(B).",
            "Pour bayes_theorem, vérifiez sum(priors) == 1 (à 1e-6 près) et levez ValueError si P(A) == 0 ou index hors bornes.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Variables Aléatoires Discrètes & Transfert",
        files=["ex01/va_discretes.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Une PMF est valide ssi elle est non vide, toutes ses valeurs sont dans [0, 1] et abs(sum(pmf.values()) - 1.0) <= tol.",
            "Pour interval_prob, utilisez P(a < X <= b) = cdf(pmf, b) - cdf(pmf, a) (et 0.0 si a >= b).",
            "Pour transform_pmf(pmf, g), cumulez P(X = x) dans res[g(x)] pour gérer les fonctions g non injectives (ex. X^2).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Les 5 Lois Usuelles Discrètes UPEC",
        files=["ex02/lois_usuelles.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Pour Unif({1, ..., n}) (n >= 1) : P(X=k)=1/n si 1 <= k <= n, E[X]=(n+1)/2 et Var(X)=(n^2 - 1)/12.",
            "Convention UPEC : Geom(p) est sur N* = {1, 2, ...} avec P(X=k) = p*(1-p)^(k-1), E[X] = 1/p, Var(X) = (1-p)/p^2.",
            "Pour Poisson(lam), utilisez math.exp(-lam + k*math.log(lam) - math.lgamma(k + 1)) pour éviter les débordements sur k!.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex03",
        title="Couples de VA Discrètes",
        files=["ex03/couples_va.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Ne confondez pas lignes et colonnes : marginal_x somme sur y pour chaque x, marginal_y somme sur x pour chaque y.",
            "Pour are_va_independent, vérifiez TOUTES les paires (x, y) du produit cartésien support(X) x support(Y) : une case absente vaut 0.0 !",
            "Pour independent_convolution, vérifiez que pmf_x et pmf_y sont valides puis cumulez px * py dans res[x + y].",
        ],
    ),
    ExerciseSpec(
        ex_id="ex04",
        title="Covariance, Corrélation & Inégalités (Markov / Bienaymé-Tchebychev)",
        files=["ex04/covariance.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Cov(X, Y) = E[XY] - E[X]*E[Y] ; attention à ne jamais supposer Cov(X, Y) == 0 => indépendance.",
            "Var(aX + bY + c) = a^2 Var(X) + b^2 Var(Y) + 2*a*b*Cov(X, Y) — la constante c disparaît.",
            "Markov : min(1.0, E[X] / a) pour E[X] >= 0, a > 0 ; Bienaymé-Tchebychev : min(1.0, Var(X) / epsilon^2).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex05",
        title="BONUS : Séries Numériques & Études de Cas UPEC",
        files=["ex05/series_et_modeles.py"],
        points=25,
        is_bonus=True,
        hints=[
            "Série géométrique : converge ssi |x| < 1 et vaut 1 / (1 - x) ; Riemann : converge ssi alpha > 1.",
            "Pour complete_joint_table, vérifiez qu'aucune proba n'est négative, que missing_key est absente et que 1 - sum >= 0.",
            "Pour affine_gain_analysis, calculez la loi de G = aX + b, E[G] = aE[X] + b, Var(G) = a^2 Var(X) et risk_negative = P(G < 0).",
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
import math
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

def assert_close(got, expected, tol=1e-6, msg=""):
    if not isinstance(got, (int, float)) or math.isnan(got) or abs(got - expected) > tol:
        raise AssertionError(
            f"{msg or 'Écart flottant trop grand'}|||{expected!r} (±{tol})|||{got!r}"
        )

def assert_dict_close(got, expected, tol=1e-6, msg=""):
    if not isinstance(got, dict):
        raise AssertionError(f"{msg or 'dict attendu'}|||dict|||{type(got).__name__}")
    for k, v in expected.items():
        if k not in got:
            raise AssertionError(f"{msg}: clé manquante {k!r}|||{expected!r}|||{got!r}")
        if abs(got[k] - v) > tol:
            raise AssertionError(f"{msg}: valeur pour {k!r}|||{v!r}|||{got[k]!r}")
    for k, v in got.items():
        if k not in expected and abs(v) > tol:
            raise AssertionError(f"{msg}: clé inattendue {k!r}={v!r}|||{expected!r}|||{got!r}")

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
def t_combinatorics():
    assert_eq(mod.permutations(0), 1, "0! = 1")
    assert_eq(mod.permutations(5), 120, "5! = 120")
    assert_eq(mod.arrangements(5, 3), 60, "A(5, 3) = 60")
    assert_eq(mod.arrangements(5, 0), 1, "A(5, 0) = 1")
    assert_eq(mod.arrangements(3, 5), 0, "A(3, 5) = 0")
    assert_eq(mod.combinations(10, 3), 120, "C(10, 3) = 120")
    assert_eq(mod.combinations(5, 7), 0, "C(5, 7) = 0")
    assert_raises(ValueError, mod.permutations, -1)
    assert_raises(ValueError, mod.arrangements, -1, 2)
    assert_raises(ValueError, mod.combinations, 4, -1)

def t_antispam_td1_supp():
    # api_td1_supp_slides.pdf: P(A)=0.3, P(B)=0.5, P(A ∩ B)=0.2
    assert_close(mod.prob_union(0.3, 0.5, 0.2), 0.6, msg="P(A U B) = 0.6")
    assert_close(mod.prob_sym_diff(0.3, 0.5, 0.2), 0.4, msg="P(A Δ B) = 0.4")
    assert_close(mod.prob_conditional(0.2, 0.5), 0.4, msg="P(A | B) = 0.4")
    assert_close(mod.prob_conditional(0.2, 0.3), 2 / 3, msg="P(B | A) = 2/3")
    assert_eq(mod.are_independent(0.3, 0.5, 0.2), False, "A et B non indépendants")
    # Partie 2: P(S)=0.2, P(A|S)=0.7, P(A|non S)=0.2 => P(A)=0.3, P(S|A)=7/15
    assert_close(mod.total_probability([0.2, 0.8], [0.7, 0.2]), 0.3, msg="P(A) anti-spam")
    assert_close(mod.bayes_theorem([0.2, 0.8], [0.7, 0.2], 0), 7 / 15, msg="P(S | A)")

def t_bayes_fiche3_ex4():
    priors = [0.8, 0.2]
    conds = [0.4, 0.9]
    assert_close(mod.total_probability(priors, conds), 0.50, msg="P(Canal+)")
    assert_close(mod.bayes_theorem(priors, conds, 0), 0.64, msg="P(1 poste | Canal+)")
    assert_close(mod.bayes_theorem(priors, conds, 1), 0.36, msg="P(2 postes | Canal+)")

def t_validation_and_independence():
    assert_eq(mod.are_independent(0.5, 0.4, 0.2), True, "0.5*0.4 == 0.2")
    assert_raises(ValueError, mod.are_independent, 1.2, 0.5, 0.6)
    assert_raises(ValueError, mod.prob_union, 0.3, 0.5, 0.4)
    assert_raises(ValueError, mod.prob_sym_diff, -0.1, 0.5, 0.0)
    assert_raises(ValueError, mod.prob_conditional, 0.1, 0.0)
    assert_raises(ValueError, mod.prob_conditional, 0.5, 0.3)
    assert_raises(ValueError, mod.total_probability, [0.5, 0.3], [0.2, 0.4])
    assert_raises(ValueError, mod.bayes_theorem, [0.5, 0.5], [0.0, 0.0], 0)
    assert_raises(ValueError, mod.bayes_theorem, [0.5, 0.5], [0.2, 0.4], 2)

run_test("combinatorics", t_combinatorics)
run_test("antispam_td1_supp", t_antispam_td1_supp)
run_test("bayes_fiche3_ex4", t_bayes_fiche3_ex4)
run_test("validation_and_independence", t_validation_and_independence)
""",
    "ex01": r"""
def t_valid_pmf():
    die = {i: 1 / 6 for i in range(1, 7)}
    assert_eq(mod.is_valid_pmf(die), True, "Dé équilibré valide")
    assert_eq(mod.is_valid_pmf({}), False, "PMF vide invalide")
    assert_eq(mod.is_valid_pmf({0: -0.1, 1: 1.1}), False, "Proba négative invalide")
    assert_eq(mod.is_valid_pmf({0: 0.4, 1: 0.4}), False, "Somme != 1 invalide")

def t_die_stats_and_interval():
    die = {i: 1 / 6 for i in range(1, 7)}
    assert_close(mod.cdf(die, 0.5), 0.0, msg="F(0.5)")
    assert_close(mod.cdf(die, 3.5), 0.5, msg="F(3.5)")
    assert_close(mod.cdf(die, 6.0), 1.0, msg="F(6.0)")
    assert_close(mod.interval_prob(die, 1, 3), 2 / 6, msg="P(1 < X <= 3) = 2/6")
    assert_close(mod.interval_prob(die, 4, 2), 0.0, msg="a >= b => 0.0")
    assert_close(mod.expectation(die), 3.5, msg="E[dé] = 3.5")
    assert_close(mod.moment(die, 0), 1.0, msg="E[X^0] = 1")
    assert_close(mod.moment(die, 2), 91 / 6, msg="E[X^2] = 91/6")
    assert_close(mod.variance(die), 35 / 12, msg="Var(dé) = 35/12")
    assert_close(mod.std_dev(die), math.sqrt(35 / 12), msg="sigma(dé)")

def t_transfer_and_transform_boosters():
    # api_td3_supp_2.pdf Q7 & Q8: X in {0,1,2,3}, G = 6X - 4
    pmf_x = {0: 0.25, 1: 0.25, 2: 0.35, 3: 0.15}
    assert_close(mod.interval_prob(pmf_x, 1, 3), 0.50, msg="P(1 < X <= 3) = 0.50")
    assert_close(mod.expectation(pmf_x), 1.40, msg="E[X] = 1.40")
    assert_close(mod.variance(pmf_x), 1.04, msg="Var(X) = 1.04")
    pmf_g = mod.transform_pmf(pmf_x, lambda x: 6 * x - 4)
    assert_dict_close(pmf_g, {-4: 0.25, 2: 0.25, 8: 0.35, 14: 0.15}, msg="Loi de G = 6X - 4")
    # Transformation non injective: Y = X^2 sur {-1, 0, 1}
    sym = {-1: 0.3, 0: 0.4, 1: 0.3}
    assert_dict_close(mod.transform_pmf(sym, lambda x: x * x), {0: 0.4, 1: 0.6}, msg="Loi X^2")
    assert_close(mod.transfer_expectation(sym, lambda x: x * x + 1), 1.6, msg="Transfert")
    assert_raises(ValueError, mod.expectation, {0: 0.5})
    assert_raises(ValueError, mod.moment, pmf_x, -1)

run_test("valid_pmf", t_valid_pmf)
run_test("die_stats_and_interval", t_die_stats_and_interval)
run_test("transfer_and_transform_boosters", t_transfer_and_transform_boosters)
""",
    "ex02": r"""
def t_uniform():
    assert_close(mod.uniform_pmf(3, 6), 1 / 6, msg="Unif(6) k=3")
    assert_close(mod.uniform_pmf(0, 6), 0.0, msg="Unif(6) k=0")
    assert_close(mod.uniform_pmf(7, 6), 0.0, msg="Unif(6) k=7")
    assert_close(mod.uniform_cdf(0, 6), 0.0, msg="F(0)=0")
    assert_close(mod.uniform_cdf(3, 6), 0.5, msg="F(3)=0.5")
    assert_close(mod.uniform_cdf(9, 6), 1.0, msg="F(9)=1")
    e, v = mod.uniform_stats(6)
    assert_close(e, 3.5, msg="E[Unif(6)] = 3.5")
    assert_close(v, 35 / 12, msg="Var[Unif(6)] = 35/12")

def t_bernoulli_and_binomial():
    assert_close(mod.bernoulli_pmf(1, 0.3), 0.3)
    assert_close(mod.bernoulli_pmf(0, 0.3), 0.7)
    assert_close(mod.bernoulli_pmf(2, 0.3), 0.0)
    e, v = mod.bernoulli_stats(0.3)
    assert_close(e, 0.3)
    assert_close(v, 0.21)

    e_b, v_b = mod.binomial_stats(100, 0.01)
    assert_close(e_b, 1.0)
    assert_close(v_b, 0.99)
    assert_close(mod.binomial_pmf(2, 5, 0.4), math.comb(5, 2) * (0.4**2) * (0.6**3))
    assert_close(mod.binomial_cdf(5, 5, 0.4), 1.0)
    assert_close(mod.binomial_cdf(-1, 5, 0.4), 0.0)

def t_geometric_upec():
    assert_close(mod.geometric_pmf(0, 0.25), 0.0, msg="Geom(p) sur N*: P(X=0)=0")
    assert_close(mod.geometric_pmf(1, 0.25), 0.25, msg="P(X=1)=p")
    assert_close(mod.geometric_pmf(3, 0.25), 0.25 * (0.75**2), msg="P(X=3)")
    assert_close(mod.geometric_cdf(3, 0.25), 1 - (0.75**3), msg="F(3)")
    e, v = mod.geometric_stats(0.25)
    assert_close(e, 4.0, msg="E[Geom(0.25)] = 4")
    assert_close(v, 12.0, msg="Var[Geom(0.25)] = 12")

def t_poisson_and_approx():
    expected = math.exp(-20) * (20**5) / math.factorial(5)
    assert_close(mod.poisson_pmf(5, 20.0), expected, msg="Poi(20) k=5")
    assert_close(mod.poisson_pmf(-1, 2.0), 0.0)
    assert_close(mod.poisson_cdf(2, 1.0), math.exp(-1) * (1 + 1 + 0.5))
    e, v = mod.poisson_stats(3.5)
    assert_close(e, 3.5)
    assert_close(v, 3.5)

    # Ch2 §2.6.5.a: Bin(100, 0.01) ~ Poi(1)
    err = mod.binomial_poisson_approx_error(100, 0.01, 1)
    expected_err = abs(100 * 0.01 * (0.99**99) - math.exp(-1))
    assert_close(err, expected_err, msg="Erreur approx Bin(100,0.01) vs Poi(1)")
    assert_true(err < 0.005, "Approximation précise pour n grand, p petit")

def t_invalid_params():
    assert_raises(ValueError, mod.uniform_pmf, 1, 0)
    assert_raises(ValueError, mod.uniform_stats, -3)
    assert_raises(ValueError, mod.bernoulli_pmf, 1, 1.5)
    assert_raises(ValueError, mod.binomial_pmf, 1, -2, 0.5)
    assert_raises(ValueError, mod.geometric_pmf, 1, 0.0)
    assert_raises(ValueError, mod.poisson_pmf, 1, 0.0)
    assert_raises(ValueError, mod.binomial_poisson_approx_error, 10, 0.0, 1)

run_test("uniform", t_uniform)
run_test("bernoulli_and_binomial", t_bernoulli_and_binomial)
run_test("geometric_upec_convention", t_geometric_upec)
run_test("poisson_and_approx", t_poisson_and_approx)
run_test("invalid_parameters", t_invalid_params)
""",
    "ex03": r"""
def t_ex10_td3_supp():
    joint = {
        (0, 0): 0.30, (0, 1): 0.10,
        (1, 0): 0.15, (1, 1): 0.15,
        (2, 0): 0.05, (2, 1): 0.25,
    }
    assert_dict_close(mod.marginal_x(joint), {0: 0.40, 1: 0.30, 2: 0.30}, msg="Marginale X ex10")
    assert_dict_close(mod.marginal_y(joint), {0: 0.50, 1: 0.50}, msg="Marginale Y ex10")
    assert_dict_close(
        mod.conditional_x_given_y(joint, 1),
        {0: 0.20, 1: 0.30, 2: 0.50},
        msg="P(X | Y=1) ex10",
    )
    assert_eq(mod.are_va_independent(joint), False, "Ex10 non indépendant")
    assert_dict_close(
        mod.sum_distribution(joint),
        {0: 0.30, 1: 0.25, 2: 0.20, 3: 0.25},
        msg="Loi de S=X+Y ex10",
    )

def t_independent_pair_and_convolution():
    joint = {
        (0, 0): 0.6 * 0.75, (0, 1): 0.6 * 0.25,
        (1, 0): 0.4 * 0.75, (1, 1): 0.4 * 0.25,
    }
    assert_eq(mod.are_va_independent(joint), True, "Couple indépendant")

    # Convolution de deux Bernoulli indépendantes Ber(0.4) et Ber(0.25)
    conv = mod.independent_convolution({0: 0.6, 1: 0.4}, {0: 0.75, 1: 0.25})
    assert_dict_close(conv, {0: 0.45, 1: 0.45, 2: 0.10}, msg="Convolution Ber(0.4) + Ber(0.25)")
    assert_raises(ValueError, mod.independent_convolution, {0: 0.5}, {0: 1.0})

def t_missing_zero_cell_trap():
    joint = {
        (-1, -1): 1 / 5, (-1, 1): 1 / 5,
        (1, -1): 1 / 5, (1, 1): 1 / 5,
        (0, -1): 1 / 15, (0, 0): 1 / 15, (0, 1): 1 / 15,
    }
    assert_eq(mod.are_va_independent(joint), False, "Cases nulles => dépendantes")
    assert_raises(ValueError, mod.conditional_x_given_y, joint, 99)

run_test("ex10_td3_supp", t_ex10_td3_supp)
run_test("independent_pair_and_convolution", t_independent_pair_and_convolution)
run_test("missing_zero_cell_trap", t_missing_zero_cell_trap)
""",
    "ex04": r"""
def t_boosters_td3_supp_2():
    # api_td3_supp_2.pdf (p=0.10, q=0.05): Cov(X, Y) = 0.07
    joint = {
        (0, 0): 0.10, (0, 1): 0.15,
        (1, 0): 0.10, (1, 1): 0.15,
        (2, 0): 0.05, (2, 1): 0.30,
        (3, 0): 0.05, (3, 1): 0.10,
    }
    assert_close(mod.expectation_product(joint), 1.05, msg="E[XY] boosters = 1.05")
    assert_close(mod.covariance(joint), 0.07, msg="Cov(X, Y) boosters = 0.07")

def t_ex10_covariance_and_linear():
    joint = {
        (0, 0): 0.30, (0, 1): 0.10,
        (1, 0): 0.15, (1, 1): 0.15,
        (2, 0): 0.05, (2, 1): 0.25,
    }
    assert_close(mod.expectation_product(joint), 0.65, msg="E[XY] ex10")
    assert_close(mod.covariance(joint), 0.20, msg="Cov(X,Y) ex10")
    expected_rho = 0.20 / math.sqrt(0.69 * 0.25)
    assert_close(mod.correlation(joint), expected_rho, msg="rho(X,Y) ex10")
    assert_close(mod.linear_combination_expectation(joint, 1, 1, 0), 1.4, msg="E[X+Y] ex10")
    assert_close(mod.linear_combination_variance(joint, 1, 1, 0), 1.34, msg="Var(X+Y) ex10")
    assert_close(mod.linear_combination_variance(joint, 1, -1, 5), 0.54, msg="Var(X - Y + 5)")

def t_fiche3_ex1_zero_cov():
    joint = {
        (-1, -1): 1 / 5, (-1, 1): 1 / 5,
        (1, -1): 1 / 5, (1, 1): 1 / 5,
        (0, -1): 1 / 15, (0, 0): 1 / 15, (0, 1): 1 / 15,
    }
    assert_close(mod.covariance(joint), 0.0, msg="Cov = 0 (Fiche 3 ex.1)")
    assert_close(mod.correlation(joint), 0.0, msg="rho = 0")

def t_markov_chebyshev_and_errors():
    assert_close(mod.markov_bound(2.0, 5.0), 0.4, msg="Markov 2/5 = 0.4")
    assert_close(mod.markov_bound(5.0, 2.0), 1.0, msg="Markov plafonné à 1.0")
    assert_raises(ValueError, mod.markov_bound, -1.0, 2.0)
    assert_raises(ValueError, mod.markov_bound, 1.0, 0.0)

    assert_close(mod.chebyshev_bound(4.0, 4.0), 0.25, msg="Tchebychev 4/16 = 0.25")
    assert_close(mod.chebyshev_bound(10.0, 2.0), 1.0, msg="Tchebychev plafonné à 1.0")
    assert_raises(ValueError, mod.chebyshev_bound, -1.0, 1.0)
    assert_raises(ValueError, mod.chebyshev_bound, 1.0, 0.0)

    const_joint = {(1, 0): 0.5, (1, 1): 0.5}
    assert_raises(ValueError, mod.correlation, const_joint)

run_test("boosters_td3_supp_2", t_boosters_td3_supp_2)
run_test("ex10_covariance_and_linear", t_ex10_covariance_and_linear)
run_test("fiche3_ex1_zero_cov", t_fiche3_ex1_zero_cov)
run_test("markov_chebyshev_and_errors", t_markov_chebyshev_and_errors)
""",
    "ex05": r"""
def t_numerical_series():
    assert_close(mod.geometric_series_sum(0.5), 2.0, msg="sum (0.5)^k = 2")
    assert_close(mod.geometric_series_sum(-0.5), 2 / 3, msg="sum (-0.5)^k = 2/3")
    assert_raises(ValueError, mod.geometric_series_sum, 1.0)
    assert_raises(ValueError, mod.geometric_series_sum, -1.5)

    assert_eq(mod.riemann_converges(2.0), True, "alpha=2 converge")
    assert_eq(mod.riemann_converges(1.0), False, "alpha=1 diverge (harmonique)")
    assert_eq(mod.riemann_converges(0.5), False, "alpha=0.5 diverge")

    assert_close(mod.partial_sum_riemann(2.0, 3), 1 + 1 / 4 + 1 / 9, msg="H_3^(2)")
    assert_raises(ValueError, mod.partial_sum_riemann, 2.0, 0)

    assert_close(mod.exp_series_approx(1.0, 10), math.e, tol=1e-6, msg="exp(1) ordre 10")
    assert_close(mod.exp_series_approx(2.0, 0), 1.0, msg="exp(x) ordre 0 = 1")
    assert_raises(ValueError, mod.exp_series_approx, 1.0, -1)

def t_complete_joint_table():
    partial = {(0, 0): 0.30, (0, 1): 0.10, (1, 0): 0.15, (1, 1): 0.20}
    completed = mod.complete_joint_table(partial, (2, 1))
    assert_dict_close(
        completed,
        {(0, 0): 0.30, (0, 1): 0.10, (1, 0): 0.15, (1, 1): 0.20, (2, 1): 0.25},
        msg="Tableau complété",
    )
    assert_raises(ValueError, mod.complete_joint_table, partial, (0, 0))
    assert_raises(ValueError, mod.complete_joint_table, {(0, 0): 0.6, (0, 1): 0.6}, (1, 0))
    assert_raises(ValueError, mod.complete_joint_table, {(0, 0): -0.1, (0, 1): 0.5}, (1, 0))

def t_affine_gain_boosters():
    # api_td3_supp_2.pdf Q8: G = 6X - 4
    pmf_x = {0: 0.25, 1: 0.25, 2: 0.35, 3: 0.15}
    res = mod.affine_gain_analysis(pmf_x, 6.0, -4.0)
    assert_dict_close(res["pmf"], {-4.0: 0.25, 2.0: 0.25, 8.0: 0.35, 14.0: 0.15}, msg="PMF G")
    assert_close(res["expectation"], 4.40, msg="E[G] = 4.40")
    assert_close(res["variance"], 37.44, msg="Var(G) = 37.44")
    assert_close(res["risk_negative"], 0.25, msg="P(G < 0) = 0.25")
    assert_raises(ValueError, mod.affine_gain_analysis, {0: 0.5}, 2.0, 1.0)

run_test("numerical_series", t_numerical_series)
run_test("complete_joint_table", t_complete_joint_table)
run_test("affine_gain_boosters", t_affine_gain_boosters)
""",
}


def grade_exercise(project_root: str, ex_id: str) -> ExerciseGradeResult:
    t0 = time.monotonic()
    ex = _EX_MAP[ex_id]
    rel_file = ex.files[0]
    student_file = os.path.join(project_root, "ring05_proba", rel_file)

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
        module_id="ring05_proba",
        ring=5,
        name="Analyse et Probabilités",
        course_ref="fac_cmtm/Analyse_et_Probabilite",
        language="Python 3",
        directory="ring05_proba",
        xp=1200,
        prerequisites=[],
        description=(
            "Dénombrement, algèbre d'événements et Bayes, variables aléatoires "
            "discrètes et transfert, les 5 lois usuelles UPEC (Uniforme, Bernoulli, "
            "Binomiale, Géométrique, Poisson), couples de VA, covariance/corrélation/"
            "Markov/Bienaymé-Tchebychev et bonus séries numériques & études de cas."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
