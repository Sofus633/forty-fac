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
        title="Dénombrement & Formule de Bayes",
        files=["ex00/denombrement_bayes.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Utilisez math.perm(n, k), math.comb(n, k) et math.factorial(n) (Python stdlib) après avoir validé n >= 0 et k >= 0.",
            "Pour total_probability et bayes_theorem, vérifiez que sum(priors) vaut 1 (à 1e-6 près) et que toutes les probabilités sont dans [0, 1].",
            "Pour bayes_theorem, le dénominateur est P(A) = total_probability(priors, conditionals) ; levez ValueError si P(A) == 0.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Variables Aléatoires Discrètes",
        files=["ex01/va_discretes.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Une PMF est valide ssi elle est non vide, toutes ses valeurs sont dans [0, 1] et abs(sum(pmf.values()) - 1.0) <= tol.",
            "La fonction de répartition F_X(x) somme P(X = k) pour tous les k <= x (pas seulement les entiers exacts).",
            "Par Koenig-Huygens, Var(X) = E[X^2] - E[X]^2 ; utilisez max(0.0, ...) pour éviter un -1e-17 dû aux flottants.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Lois Usuelles Discrètes",
        files=["ex02/lois_usuelles.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Attention à la convention du cours UPEC : Geom(p) est sur N* = {1, 2, ...} avec P(X=k) = p*(1-p)^(k-1), E[X] = 1/p, Var(X) = (1-p)/p^2.",
            "Pour Hypergéométrique H(N, K, n), P(X=k) = comb(K, k) * comb(N-K, n-k) / comb(N, n) si max(0, n-(N-K)) <= k <= min(n, K), sinon 0.0.",
            "Pour Poisson(lam), utilisez math.exp(-lam + k*math.log(lam) - math.lgamma(k + 1)) pour éviter les débordements sur k! quand k est grand.",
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
            "Pour sum_distribution, regroupez les probabilités P(X=x, Y=y) selon la clé s = x + y.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex04",
        title="Covariance, Corrélation & Transformations",
        files=["ex04/covariance.py"],
        points=20,
        is_bonus=False,
        hints=[
            "Cov(X, Y) = E[XY] - E[X]*E[Y] ; attention à ne jamais supposer Cov(X, Y) == 0 => indépendance.",
            "Var(aX + bY + c) = a^2 Var(X) + b^2 Var(Y) + 2*a*b*Cov(X, Y) — la constante c disparaît et attention au signe de 2*a*b !",
            "La borne de Bienaymé-Tchebychev est min(1.0, Var(X) / epsilon^2) (une probabilité ne dépasse jamais 1).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex05",
        title="BONUS : Simulateur Monte Carlo & Convergence",
        files=["ex05/monte_carlo.py"],
        points=25,
        is_bonus=True,
        hints=[
            "Créez un générateur local rng = random.Random(seed) dans chaque fonction pour garantir la reproductibilité sans toucher à l'état global.",
            "Pour sample_discrete par inversion de CDF, triez les clés de pmf, construisez les probabilités cumulées et tirez u = rng.random().",
            "Pour verify_lln, appelez sample_discrete(pmf, n_samples, seed=seed), calculez la moyenne empirique et comparez à sum(x*p).",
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
        raise AssertionError(f"{msg or 'Écart flottant trop grand'}|||{expected!r} (±{tol})|||{got!r}")

def assert_dict_close(got, expected, tol=1e-6, msg=""):
    if not isinstance(got, dict):
        raise AssertionError(f"{msg or 'dict attendu'}|||dict|||{type(got).__name__}")
    # Filter near-zero keys only if absent in expected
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
def t_combinatorics():
    assert_eq(mod.arrangements(5, 3), 60, "A(5, 3) = 60")
    assert_eq(mod.arrangements(5, 0), 1, "A(5, 0) = 1")
    assert_eq(mod.arrangements(3, 5), 0, "A(3, 5) = 0")
    assert_eq(mod.combinations(10, 3), 120, "C(10, 3) = 120")
    assert_eq(mod.combinations(5, 7), 0, "C(5, 7) = 0")
    # ANANAS : 6 lettres -> A:3, N:2, S:1 => 6!/(3!2!1!) = 60
    assert_eq(mod.permutations_with_repetition(6, [3, 2, 1]), 60, "ANANAS = 60")
    assert_raises(ValueError, mod.arrangements, -1, 2)
    assert_raises(ValueError, mod.combinations, 4, -1)
    assert_raises(ValueError, mod.permutations_with_repetition, 6, [3, 2])

def t_bayes_fiche3_ex4():
    # Auto-test ap.html Q5 (Fiche 3 ex.4): Canal+
    # P(1 poste)=0.8, P(2 postes)=0.2; P(C|1)=0.4, P(C|2)=0.9
    priors = [0.8, 0.2]
    conds = [0.4, 0.9]
    assert_close(mod.total_probability(priors, conds), 0.50, msg="P(Canal+)")
    assert_close(mod.bayes_theorem(priors, conds, 0), 0.64, msg="P(1 poste | Canal+)")
    assert_close(mod.bayes_theorem(priors, conds, 1), 0.36, msg="P(2 postes | Canal+)")

def t_bayes_validation():
    assert_raises(ValueError, mod.total_probability, [0.5, 0.3], [0.2, 0.4])
    assert_raises(ValueError, mod.bayes_theorem, [0.5, 0.5], [0.0, 0.0], 0)
    assert_raises(ValueError, mod.bayes_theorem, [0.5, 0.5], [0.2, 0.4], 2)

def t_independence():
    assert_eq(mod.are_independent(0.5, 0.4, 0.2), True, "0.5*0.4 == 0.2")
    assert_eq(mod.are_independent(0.5, 0.4, 0.25), False, "0.5*0.4 != 0.25")
    assert_raises(ValueError, mod.are_independent, 1.2, 0.5, 0.6)

run_test("combinatorics", t_combinatorics)
run_test("bayes_fiche3_ex4", t_bayes_fiche3_ex4)
run_test("bayes_validation", t_bayes_validation)
run_test("event_independence", t_independence)
""",
    "ex01": r"""
def t_valid_pmf():
    die = {i: 1/6 for i in range(1, 7)}
    assert_eq(mod.is_valid_pmf(die), True, "Dé équilibré valide")
    assert_eq(mod.is_valid_pmf({}), False, "PMF vide invalide")
    assert_eq(mod.is_valid_pmf({0: -0.1, 1: 1.1}), False, "Proba négative invalide")
    assert_eq(mod.is_valid_pmf({0: 0.4, 1: 0.4}), False, "Somme != 1 invalide")

def t_die_stats():
    die = {i: 1/6 for i in range(1, 7)}
    assert_close(mod.cdf(die, 0.5), 0.0, msg="F(0.5)")
    assert_close(mod.cdf(die, 3.5), 0.5, msg="F(3.5)")
    assert_close(mod.cdf(die, 6.0), 1.0, msg="F(6.0)")
    assert_close(mod.expectation(die), 3.5, msg="E[dé] = 3.5")
    assert_close(mod.moment(die, 0), 1.0, msg="E[X^0] = 1")
    assert_close(mod.moment(die, 2), 91/6, msg="E[X^2] = 91/6")
    assert_close(mod.variance(die), 35/12, msg="Var(dé) = 35/12")
    assert_close(mod.std_dev(die), math.sqrt(35/12), msg="sigma(dé)")

def t_transfer_and_constant():
    pmf = {-1: 0.25, 0: 0.5, 2: 0.25}
    # E[X^2 + 1] = 2*0.25 + 1*0.5 + 5*0.25 = 2.25
    assert_close(mod.transfer_expectation(pmf, lambda x: x * x + 1), 2.25, msg="Théorème de transfert")
    const = {7: 1.0}
    assert_close(mod.variance(const), 0.0, msg="Var constante = 0")
    assert_raises(ValueError, mod.expectation, {0: 0.5})
    assert_raises(ValueError, mod.moment, pmf, -1)

run_test("valid_pmf", t_valid_pmf)
run_test("die_stats", t_die_stats)
run_test("transfer_and_constant", t_transfer_and_constant)
""",
    "ex02": r"""
def t_bernoulli_and_binomial():
    assert_close(mod.bernoulli_pmf(1, 0.3), 0.3)
    assert_close(mod.bernoulli_pmf(0, 0.3), 0.7)
    assert_close(mod.bernoulli_pmf(2, 0.3), 0.0)
    e, v = mod.bernoulli_stats(0.3)
    assert_close(e, 0.3)
    assert_close(v, 0.21)

    # Ch2 Exemple 2.13: Bin(100, 0.01)
    e_b, v_b = mod.binomial_stats(100, 0.01)
    assert_close(e_b, 1.0)
    assert_close(v_b, 0.99)
    assert_close(mod.binomial_pmf(2, 5, 0.4), math.comb(5, 2) * (0.4**2) * (0.6**3))
    assert_close(mod.binomial_cdf(5, 5, 0.4), 1.0)
    assert_close(mod.binomial_cdf(-1, 5, 0.4), 0.0)

def t_geometric_upec():
    # Ch2 Définition 2.9: support N* = {1, 2, ...}
    assert_close(mod.geometric_pmf(0, 0.25), 0.0, msg="Geom(p) sur N*: P(X=0)=0")
    assert_close(mod.geometric_pmf(1, 0.25), 0.25, msg="P(X=1)=p")
    assert_close(mod.geometric_pmf(3, 0.25), 0.25 * (0.75**2), msg="P(X=3)")
    assert_close(mod.geometric_cdf(3, 0.25), 1 - (0.75**3), msg="F(3)")
    e, v = mod.geometric_stats(0.25)
    assert_close(e, 4.0, msg="E[Geom(0.25)] = 4")
    assert_close(v, 12.0, msg="Var[Geom(0.25)] = 12")

def t_hypergeometric():
    # Fiche 3 ex.6: 7 jetons (3 de type 0, 4 de type 1), 2 tirages sans remise
    # P(X=0)=1/7, P(X=1)=4/7, P(X=2)=2/7
    assert_close(mod.hypergeometric_pmf(0, 7, 4, 2), 1/7)
    assert_close(mod.hypergeometric_pmf(1, 7, 4, 2), 4/7)
    assert_close(mod.hypergeometric_pmf(2, 7, 4, 2), 2/7)
    assert_close(mod.hypergeometric_pmf(3, 7, 4, 2), 0.0)
    e, v = mod.hypergeometric_stats(7, 4, 2)
    assert_close(e, 8/7)
    assert_close(v, 2 * (4/7) * (3/7) * (5/6))

def t_poisson():
    # Ch2 Exemple 2.15: Poi(20), k=5
    expected = math.exp(-20) * (20**5) / math.factorial(5)
    assert_close(mod.poisson_pmf(5, 20.0), expected, msg="Poi(20) k=5")
    assert_close(mod.poisson_pmf(-1, 2.0), 0.0)
    assert_close(mod.poisson_cdf(2, 1.0), math.exp(-1) * (1 + 1 + 0.5))
    e, v = mod.poisson_stats(3.5)
    assert_close(e, 3.5)
    assert_close(v, 3.5)

def t_invalid_params():
    assert_raises(ValueError, mod.bernoulli_pmf, 1, 1.5)
    assert_raises(ValueError, mod.binomial_pmf, 1, -2, 0.5)
    assert_raises(ValueError, mod.geometric_pmf, 1, 0.0)
    assert_raises(ValueError, mod.poisson_pmf, 1, 0.0)
    assert_raises(ValueError, mod.hypergeometric_pmf, 1, 5, 6, 2)

run_test("bernoulli_and_binomial", t_bernoulli_and_binomial)
run_test("geometric_upec_convention", t_geometric_upec)
run_test("hypergeometric", t_hypergeometric)
run_test("poisson", t_poisson)
run_test("invalid_parameters", t_invalid_params)
""",
    "ex03": r"""
def t_ex10_td3_supp():
    # Exemple résolu ap.html: exercice 10 (avertissements X in {0,1,2}, tests Y in {0,1})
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

def t_independent_pair():
    # Produit de Bernoulli(0.4) et Bernoulli(0.25)
    joint = {
        (0, 0): 0.6 * 0.75, (0, 1): 0.6 * 0.25,
        (1, 0): 0.4 * 0.75, (1, 1): 0.4 * 0.25,
    }
    assert_eq(mod.are_va_independent(joint), True, "Couple indépendant")

def t_missing_zero_cell_trap():
    # Fiche 3 ex.1: cases (1, 0) et (-1, 0) absentes (proba 0) => NON indépendantes !
    joint = {
        (-1, -1): 1/5, (-1, 1): 1/5,
        (1, -1): 1/5, (1, 1): 1/5,
        (0, -1): 1/15, (0, 0): 1/15, (0, 1): 1/15,
    }
    assert_eq(mod.are_va_independent(joint), False, "Fiche 3 ex.1: cases nulles => dépendantes")
    assert_raises(ValueError, mod.conditional_x_given_y, joint, 99)

run_test("ex10_td3_supp", t_ex10_td3_supp)
run_test("independent_pair", t_independent_pair)
run_test("missing_zero_cell_trap", t_missing_zero_cell_trap)
""",
    "ex04": r"""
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
    # Piège Var(X - Y + 5) = Var(X) + Var(Y) - 2*Cov(X, Y) = 0.69 + 0.25 - 0.40 = 0.54
    assert_close(mod.linear_combination_variance(joint, 1, -1, 5), 0.54, msg="Var(X - Y + 5)")

def t_fiche3_ex9_die_parity():
    # Auto-test ap.html Q4: X = dé, Y = 1 si pair else 0 => Var(X+Y) = 11/3
    joint = {(x, 1 if x % 2 == 0 else 0): 1/6 for x in range(1, 7)}
    assert_close(mod.covariance(joint), 0.25, msg="Cov dé/parité = 1/4")
    assert_close(mod.linear_combination_variance(joint, 1, 1, 0), 11/3, msg="Var(X+Y) = 11/3")

def t_fiche3_ex1_zero_cov():
    # Cov = 0 sans indépendance
    joint = {
        (-1, -1): 1/5, (-1, 1): 1/5,
        (1, -1): 1/5, (1, 1): 1/5,
        (0, -1): 1/15, (0, 0): 1/15, (0, 1): 1/15,
    }
    assert_close(mod.covariance(joint), 0.0, msg="Cov = 0 (Fiche 3 ex.1)")
    assert_close(mod.correlation(joint), 0.0, msg="rho = 0")

def t_chebyshev_and_errors():
    assert_close(mod.chebyshev_bound(4.0, 4.0), 0.25, msg="4 / 16 = 0.25")
    assert_close(mod.chebyshev_bound(10.0, 2.0), 1.0, msg="Borne plafonnée à 1.0")
    assert_raises(ValueError, mod.chebyshev_bound, -1.0, 1.0)
    assert_raises(ValueError, mod.chebyshev_bound, 1.0, 0.0)
    # Constante => sigma = 0 => correlation lève ValueError
    const_joint = {(1, 0): 0.5, (1, 1): 0.5}
    assert_raises(ValueError, mod.correlation, const_joint)

run_test("ex10_covariance_and_linear", t_ex10_covariance_and_linear)
run_test("fiche3_ex9_die_parity", t_fiche3_ex9_die_parity)
run_test("fiche3_ex1_zero_cov", t_fiche3_ex1_zero_cov)
run_test("chebyshev_and_errors", t_chebyshev_and_errors)
""",
    "ex05": r"""
def t_reproducibility_and_domain():
    b1 = mod.sample_bernoulli(0.3, 200, seed=123)
    b2 = mod.sample_bernoulli(0.3, 200, seed=123)
    assert_eq(b1, b2, "Bernoulli reproductible")
    assert_eq(len(b1), 200)
    assert_true(set(b1).issubset({0, 1}), "Valeurs Bernoulli dans {0, 1}")

    bn = mod.sample_binomial(10, 0.4, 2000, seed=42)
    assert_eq(len(bn), 2000)
    assert_true(all(0 <= x <= 10 for x in bn), "Valeurs Bin(10, 0.4) dans [0, 10]")
    mean_bn, _ = mod.empirical_stats(bn)
    assert_close(mean_bn, 4.0, tol=0.2, msg="Moyenne empirique Bin(10, 0.4) ~ 4")

    g = mod.sample_geometric(0.25, 4000, seed=7)
    assert_true(all(x >= 1 for x in g), "Geom sur N* >= 1")
    mean_g, _ = mod.empirical_stats(g)
    assert_close(mean_g, 4.0, tol=0.25, msg="Moyenne empirique Geom(0.25) ~ 4")

def t_discrete_and_lln():
    pmf = {0: 0.1, 1: 0.2, 2: 0.3, 3: 0.4}
    # E[X] = 0 + 0.2 + 0.6 + 1.2 = 2.0
    s1 = mod.sample_discrete(pmf, 500, seed=99)
    s2 = mod.sample_discrete(pmf, 500, seed=99)
    assert_eq(s1, s2, "sample_discrete reproductible")
    assert_true(set(s1).issubset(set(pmf.keys())), "Support respecté")

    ok, emp, theo = mod.verify_lln(pmf, 10000, tol=0.05, seed=42)
    assert_close(theo, 2.0, msg="Espérance théorique = 2.0")
    assert_eq(ok, True, f"LGN vérifiée (emp={emp}, theo={theo})")

def t_empirical_stats_and_errors():
    m, v = mod.empirical_stats([1.0, 2.0, 3.0, 4.0])
    assert_close(m, 2.5)
    assert_close(v, 1.25)
    assert_raises(ValueError, mod.empirical_stats, [])
    assert_raises(ValueError, mod.sample_bernoulli, 1.5, 10)
    assert_raises(ValueError, mod.sample_geometric, 0.0, 10)

run_test("reproducibility_and_domain", t_reproducibility_and_domain)
run_test("discrete_and_lln", t_discrete_and_lln)
run_test("empirical_stats_and_errors", t_empirical_stats_and_errors)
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
            "Dénombrement et formule de Bayes, variables aléatoires discrètes, "
            "lois usuelles (Bernoulli, Binomiale, Géométrique, Hypergéométrique, "
            "Poisson), couples de VA, covariance/corrélation/Tchebychev et bonus Monte Carlo."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
