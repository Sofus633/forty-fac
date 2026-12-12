"""Moulinette grader plugin for Ring 01 — Programmation Fonctionnelle (OCaml, CM1-CM3)."""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Dict, List, Tuple

from grader.types import ExerciseGradeResult, ExerciseSpec, ModuleSpec, TestCaseResult

EXERCISES: List[ExerciseSpec] = [
    ExerciseSpec(
        ex_id="ex00",
        title="Types de base, conversions explicites & opérateurs",
        files=["ex00/bases.ml"],
        points=20,
        is_bonus=False,
        hints=[
            "En OCaml, les opérateurs flottants portent un point : +., -., *., /. (aucune conversion implicite).",
            "Utilisez int_of_float et string_of_int pour convertir explicitement.",
            "La concaténation de chaînes utilise l'opérateur ^.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Filtrage function | ... when ... & let ... in",
        files=["ex01/filtrage.ml"],
        points=20,
        is_bonus=False,
        hints=[
            "Les motifs d'un function | ... sont testés dans l'ordre : placez les cas particuliers avant _.",
            "Utilisez des gardes when (ex. | n when n < 0 -> -n) et let ... in pour les valeurs locales.",
            "calc doit rester totale : renvoyez 0 si op est inconnu ou si le diviseur vaut 0.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Curryfication, application partielle & fonctions multi-arguments",
        files=["ex02/curryfication.ml"],
        points=20,
        is_bonus=False,
        hints=[
            "Une fonction curryfiée f a b peut être appliquée partiellement : let distance_origine = distance 0.0 0.0.",
            "Un opérateur infixe devient préfixe entre parenthèses : let ajoute_deux = (+) 2.",
            "doubler_plus_un peut s'écrire directement : let doubler_plus_un = affine 2.0 1.0.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex03",
        title="Polymorphisme paramétrique & combinatoires",
        files=["ex03/polymorphisme.ml"],
        points=20,
        is_bonus=False,
        hints=[
            "Laissez le typeur inférer le type le plus général ('a, 'b, 'c) sans restreindre aux entiers.",
            "Attention au sens de composition : app2 f g x = g (f x), alors que compose f g x = f (g x).",
            "flip f y x échange les deux arguments passés à f : f x y.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex04",
        title="Récursivité (let rec) & boucle avec accumulateur",
        files=["ex04/recursivite.ml"],
        points=20,
        is_bonus=False,
        hints=[
            "N'oubliez pas let rec pour toute fonction récursive et les parenthèses autour de (n - 1).",
            "Utilisez une fonction auxiliaire récursive terminale avec accumulateur pour fib_tail et pgcd.",
            "Toutes les fonctions sont totales : renvoyez proprement 0, 1 ou false pour les entrées négatives.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex05",
        title="BONUS : Synthèse CM1-CM3 — Itération & recherche par accumulateur",
        files=["ex05/synthese.ml"],
        points=25,
        is_bonus=True,
        hints=[
            "iter doit être récursive terminale (let rec iter n f x = ...) pour supporter n = 100000.",
            "Pour premier_diviseur, testez les diviseurs d = 2, 3, ... jusqu'à d * d > n.",
            "Dans point_fixe f max_iter x, calculez let next = f cur in et arrêtez dès que next = cur.",
        ],
    ),
]

_EX_MAP: Dict[str, ExerciseSpec] = {ex.ex_id: ex for ex in EXERCISES}

_EXPECTED_BINDINGS: Dict[str, List[str]] = {
    "ex00": [
        "surface_disque",
        "celsius_vers_fahrenheit",
        "arrondi_entier",
        "etiquette",
        "est_dans_intervalle",
    ],
    "ex01": ["val_abs", "sgn", "est_pair", "max2", "calc", "mention"],
    "ex02": [
        "distance",
        "distance_origine",
        "ajoute_deux",
        "applique_sur_2",
        "affine",
        "doubler_plus_un",
    ],
    "ex03": ["id", "app", "apply", "app2", "const", "flip", "compose", "deux_fois"],
    "ex04": [
        "fact",
        "somme",
        "sommecarre",
        "est_carre",
        "puissance_rapide",
        "pgcd",
        "fib_tail",
    ],
    "ex05": [
        "iter",
        "somme_f",
        "nb_chiffres",
        "premier_diviseur",
        "est_premier",
        "point_fixe",
    ],
}

_FORBIDDEN_PURITY: List[Tuple[re.Pattern[str], str]] = [
    (re.compile(r"\bref\b"), "Référence mutable (ref) interdite en programmation fonctionnelle pure"),
    (re.compile(r":="), "Affectation impérative (:=) interdite"),
    (re.compile(r"\bwhile\b"), "Boucle impérative (while) interdite"),
    (re.compile(r"\bfor\b"), "Boucle impérative (for) interdite"),
    (re.compile(r"\bmutable\b"), "Champ mutable interdit"),
    (re.compile(r"\bArray\."), "Module Array (impératif) interdit"),
    (re.compile(r"\bHashtbl\."), "Module Hashtbl (impératif) interdit"),
    (re.compile(r"\bBytes\."), "Module Bytes (impératif) interdit"),
    (re.compile(r"\bObj\.magic\b"), "Obj.magic interdit"),
]

_FORBIDDEN_BY_EX: Dict[str, List[Tuple[re.Pattern[str], str]]] = {}

_OCAML_HARNESS_HEADER = r"""
let esc s =
  let b = Buffer.create (String.length s) in
  String.iter (function
    | '|' -> Buffer.add_char b '/'
    | '\n' -> Buffer.add_string b "\\n"
    | '\r' -> ()
    | c -> Buffer.add_char b c
  ) s;
  Buffer.contents b

let assert_true cond msg =
  if not cond then failwith ("ASSERT: " ^ msg)

let assert_eq expected actual msg =
  if expected <> actual then failwith ("ASSERT: " ^ msg)

let assert_float_eq expected actual eps msg =
  if abs_float (expected -. actual) > eps then failwith ("ASSERT: " ^ msg)

let run_test name f =
  try
    f ();
    Printf.printf "__TEST__|%s|OK|||\n%!" (esc name)
  with
  | Failure s when s = "TODO" ->
      Printf.printf "__TEST__|%s|NOT_IMPLEMENTED|||Non implémenté (TODO)\n%!" (esc name)
  | exn ->
      Printf.printf "__TEST__|%s|KO|||%s\n%!" (esc name) (esc (Printexc.to_string exn))
"""

_OCAML_TESTS: Dict[str, Tuple[str, str]] = {
    "ex00": (
        "Bases",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "surface_disque_values" (fun () ->
    assert_float_eq 0.0 (Bases.surface_disque 0.0) 1e-6 "r=0";
    assert_float_eq 3.141592653589793 (Bases.surface_disque 1.0) 1e-4 "r=1";
    assert_float_eq 12.566370614359172 (Bases.surface_disque 2.0) 1e-4 "r=2"
  );
  run_test "celsius_vers_fahrenheit" (fun () ->
    assert_float_eq 32.0 (Bases.celsius_vers_fahrenheit 0.0) 1e-6 "0 C = 32 F";
    assert_float_eq 212.0 (Bases.celsius_vers_fahrenheit 100.0) 1e-6 "100 C = 212 F";
    assert_float_eq (-40.0) (Bases.celsius_vers_fahrenheit (-40.0)) 1e-6 "-40 C = -40 F"
  );
  run_test "arrondi_entier" (fun () ->
    assert_eq 2 (Bases.arrondi_entier 2.4) "2.4 -> 2";
    assert_eq 3 (Bases.arrondi_entier 2.5) "2.5 -> 3";
    assert_eq (-2) (Bases.arrondi_entier (-2.4)) "-2.4 -> -2";
    assert_eq (-3) (Bases.arrondi_entier (-2.5)) "-2.5 -> -3"
  );
  run_test "etiquette_concat" (fun () ->
    assert_eq "tp_3" (Bases.etiquette "tp" 3) "tp_3";
    assert_eq "ex_0" (Bases.etiquette "ex" 0) "ex_0"
  );
  run_test "est_dans_intervalle" (fun () ->
    assert_true (Bases.est_dans_intervalle 0 10 0) "borne inf";
    assert_true (Bases.est_dans_intervalle 0 10 10) "borne sup";
    assert_true (Bases.est_dans_intervalle 0 10 5) "milieu";
    assert_true (not (Bases.est_dans_intervalle 0 10 (-1))) "hors borne inf";
    assert_true (not (Bases.est_dans_intervalle 0 10 11)) "hors borne sup"
  )
""",
    ),
    "ex01": (
        "Filtrage",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "val_abs_and_sgn" (fun () ->
    assert_eq 0 (Filtrage.val_abs 0) "val_abs 0";
    assert_eq 7 (Filtrage.val_abs 7) "val_abs 7";
    assert_eq 7 (Filtrage.val_abs (-7)) "val_abs (-7)";
    assert_eq 1 (Filtrage.sgn 42) "sgn 42";
    assert_eq 0 (Filtrage.sgn 0) "sgn 0";
    assert_eq (-1) (Filtrage.sgn (-5)) "sgn (-5)"
  );
  run_test "est_pair_and_max2" (fun () ->
    assert_true (Filtrage.est_pair 0) "0 pair";
    assert_true (Filtrage.est_pair (-4)) "-4 pair";
    assert_true (not (Filtrage.est_pair 3)) "3 impair";
    assert_eq 9 (Filtrage.max2 4 9) "max2 4 9";
    assert_eq 9 (Filtrage.max2 9 4) "max2 9 4";
    assert_eq (-2) (Filtrage.max2 (-2) (-5)) "max2 negatifs"
  );
  run_test "calc_ops_and_total" (fun () ->
    assert_eq 11 (Filtrage.calc "+" 7 4) "7 + 4";
    assert_eq 3 (Filtrage.calc "-" 7 4) "7 - 4";
    assert_eq 28 (Filtrage.calc "*" 7 4) "7 * 4";
    assert_eq 3 (Filtrage.calc "/" 13 4) "13 / 4";
    assert_eq 0 (Filtrage.calc "/" 10 0) "div par 0 -> 0";
    assert_eq 0 (Filtrage.calc "?" 10 2) "op inconnu -> 0"
  );
  run_test "mention_thresholds" (fun () ->
    assert_eq "TB" (Filtrage.mention 18) "18 -> TB";
    assert_eq "TB" (Filtrage.mention 16) "16 -> TB";
    assert_eq "B" (Filtrage.mention 14) "14 -> B";
    assert_eq "AB" (Filtrage.mention 12) "12 -> AB";
    assert_eq "P" (Filtrage.mention 10) "10 -> P";
    assert_eq "Ajourne" (Filtrage.mention 9) "9 -> Ajourne"
  )
""",
    ),
    "ex02": (
        "Curryfication",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "distance_and_origine" (fun () ->
    assert_float_eq 5.0 (Curryfication.distance 1.0 2.0 4.0 6.0) 1e-6 "distance 3-4-5";
    assert_float_eq 0.0 (Curryfication.distance 2.0 3.0 2.0 3.0) 1e-6 "distance nulle";
    assert_float_eq 5.0 (Curryfication.distance_origine 3.0 4.0) 1e-6 "distance_origine 3 4";
    assert_float_eq 13.0 (Curryfication.distance_origine (-5.0) 12.0) 1e-6 "distance_origine -5 12"
  );
  run_test "ajoute_deux_and_applique_sur_2" (fun () ->
    assert_eq 5 (Curryfication.ajoute_deux 3) "ajoute_deux 3";
    assert_eq 0 (Curryfication.ajoute_deux (-2)) "ajoute_deux (-2)";
    assert_eq 6 (Curryfication.applique_sur_2 (fun x -> x * 3)) "applique_sur_2 (*3)";
    assert_eq "2" (Curryfication.applique_sur_2 string_of_int) "applique_sur_2 string_of_int"
  );
  run_test "affine_and_doubler_plus_un" (fun () ->
    assert_float_eq 11.0 (Curryfication.affine 3.0 2.0 3.0) 1e-6 "3*3 + 2";
    assert_float_eq 1.0 (Curryfication.doubler_plus_un 0.0) 1e-6 "2*0 + 1";
    assert_float_eq 9.0 (Curryfication.doubler_plus_un 4.0) 1e-6 "2*4 + 1"
  )
""",
    ),
    "ex03": (
        "Polymorphisme",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "id_app_apply" (fun () ->
    assert_eq 42 (Polymorphisme.id 42) "id int";
    assert_eq "upec" (Polymorphisme.id "upec") "id string";
    assert_eq 10 (Polymorphisme.app (fun x -> x + 1) 9) "app";
    assert_eq "7" (Polymorphisme.apply 7 string_of_int) "apply"
  );
  run_test "app2_and_compose" (fun () ->
    assert_eq "14" (Polymorphisme.app2 (fun x -> x * 2) string_of_int 7) "app2";
    assert_eq "14" (Polymorphisme.compose string_of_int (fun x -> x * 2) 7) "compose"
  );
  run_test "const_flip_deux_fois" (fun () ->
    assert_eq "ok" (Polymorphisme.const "ok" 999) "const";
    assert_eq 7 (Polymorphisme.flip ( - ) 3 10) "flip (-) 3 10 = 7";
    assert_eq 16 (Polymorphisme.deux_fois (fun x -> x * 2) 4) "deux_fois (*2) 4";
    assert_eq "aa!" (Polymorphisme.deux_fois (fun s -> "a" ^ s) "!") "deux_fois string"
  )
""",
    ),
    "ex04": (
        "Recursivite",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "fact_somme_sommecarre" (fun () ->
    assert_eq 1 (Recursivite.fact 0) "fact 0";
    assert_eq 1 (Recursivite.fact (-3)) "fact (-3)";
    assert_eq 120 (Recursivite.fact 5) "fact 5";
    assert_eq 0 (Recursivite.somme 0) "somme 0";
    assert_eq 0 (Recursivite.somme (-2)) "somme (-2)";
    assert_eq 55 (Recursivite.somme 10) "somme 10";
    assert_eq 0 (Recursivite.sommecarre 0) "sommecarre 0";
    assert_eq 14 (Recursivite.sommecarre 3) "sommecarre 3"
  );
  run_test "est_carre_values" (fun () ->
    assert_true (Recursivite.est_carre 0) "0 est carre";
    assert_true (Recursivite.est_carre 1) "1 est carre";
    assert_true (Recursivite.est_carre 9) "9 est carre";
    assert_true (not (Recursivite.est_carre 8)) "8 pas carre";
    assert_true (not (Recursivite.est_carre (-4))) "-4 pas carre"
  );
  run_test "puissance_rapide_values" (fun () ->
    assert_eq 1 (Recursivite.puissance_rapide 5 0) "5^0 = 1";
    assert_eq 1 (Recursivite.puissance_rapide 5 (-2)) "n < 0 -> 1";
    assert_eq 1024 (Recursivite.puissance_rapide 2 10) "2^10 = 1024";
    assert_eq (-27) (Recursivite.puissance_rapide (-3) 3) "(-3)^3 = -27"
  );
  run_test "pgcd_and_fib_tail" (fun () ->
    assert_eq 6 (Recursivite.pgcd 48 18) "pgcd 48 18";
    assert_eq 1 (Recursivite.pgcd 17 31) "pgcd 17 31";
    assert_eq 12 (Recursivite.pgcd 12 0) "pgcd 12 0";
    assert_eq 6 (Recursivite.pgcd (-48) 18) "pgcd (-48) 18";
    assert_eq 0 (Recursivite.fib_tail 0) "fib 0";
    assert_eq 0 (Recursivite.fib_tail (-2)) "fib (-2)";
    assert_eq 1 (Recursivite.fib_tail 1) "fib 1";
    assert_eq 55 (Recursivite.fib_tail 10) "fib 10";
    assert_eq 12586269025 (Recursivite.fib_tail 50) "fib 50 (tail-rec)"
  )
""",
    ),
    "ex05": (
        "Synthese",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "iter_tail_rec" (fun () ->
    assert_eq 5 (Synthese.iter 0 (fun x -> x + 1) 5) "iter 0";
    assert_eq 5 (Synthese.iter (-3) (fun x -> x + 1) 5) "iter neg";
    assert_eq 100005 (Synthese.iter 100000 (fun x -> x + 1) 5) "iter 100000"
  );
  run_test "somme_f_and_nb_chiffres" (fun () ->
    assert_eq 0 (Synthese.somme_f (fun i -> i) 0) "somme_f 0";
    assert_eq 14 (Synthese.somme_f (fun i -> i * i) 3) "somme_f i^2 (3)";
    assert_eq 1 (Synthese.nb_chiffres 0) "nb_chiffres 0";
    assert_eq 1 (Synthese.nb_chiffres 7) "nb_chiffres 7";
    assert_eq 2 (Synthese.nb_chiffres 42) "nb_chiffres 42";
    assert_eq 3 (Synthese.nb_chiffres (-100)) "nb_chiffres -100"
  );
  run_test "premier_diviseur_and_est_premier" (fun () ->
    assert_eq 0 (Synthese.premier_diviseur 1) "diviseur 1";
    assert_eq 0 (Synthese.premier_diviseur (-5)) "diviseur -5";
    assert_eq 2 (Synthese.premier_diviseur 2) "diviseur 2";
    assert_eq 3 (Synthese.premier_diviseur 15) "diviseur 15";
    assert_eq 17 (Synthese.premier_diviseur 17) "diviseur 17";
    assert_true (not (Synthese.est_premier 1)) "1 pas premier";
    assert_true (Synthese.est_premier 2) "2 premier";
    assert_true (Synthese.est_premier 29) "29 premier";
    assert_true (not (Synthese.est_premier 25)) "25 pas premier"
  );
  run_test "point_fixe" (fun () ->
    assert_eq 0 (Synthese.point_fixe (fun x -> x / 2) 20 100) "x/2 converge vers 0";
    assert_eq 25 (Synthese.point_fixe (fun x -> x / 2) 2 100) "limite max_iter = 2";
    assert_eq 10 (Synthese.point_fixe (fun x -> x + 1) 0 10) "max_iter = 0"
  )
""",
    ),
}


def _strip_ocaml_comments_and_strings(src: str) -> str:
    """Remove nested (* ... *) comments and string literals for accurate static checks."""
    out: List[str] = []
    i = 0
    n = len(src)
    comment_depth = 0
    in_string = False

    while i < n:
        if comment_depth > 0:
            if src[i : i + 2] == "(*":
                comment_depth += 1
                i += 2
            elif src[i : i + 2] == "*)":
                comment_depth -= 1
                i += 2
            else:
                if src[i] == "\n":
                    out.append("\n")
                i += 1
        elif in_string:
            if src[i] == "\\" and i + 1 < n:
                i += 2
            elif src[i] == '"':
                in_string = False
                out.append('""')
                i += 1
            else:
                i += 1
        else:
            if src[i : i + 2] == "(*":
                comment_depth = 1
                i += 2
            elif src[i] == '"':
                in_string = True
                i += 1
            else:
                out.append(src[i])
                i += 1
    return "".join(out)


def _check_static_purity(ex_id: str, rel: str, raw_src: str) -> str | None:
    """Return error string if imperative/forbidden constructs appear outside comments/strings."""
    cleaned = _strip_ocaml_comments_and_strings(raw_src)
    for pat, msg in _FORBIDDEN_PURITY:
        if pat.search(cleaned):
            return f"{rel}: {msg}"
    for pat, msg in _FORBIDDEN_BY_EX.get(ex_id, []):
        if pat.search(cleaned):
            return f"{rel}: {msg}"
    return None


def _static_binding_report(ex_id: str, raw_src: str) -> Tuple[List[TestCaseResult], str]:
    """Inspect expected OCaml bindings when ocamlc is unavailable."""
    cleaned = _strip_ocaml_comments_and_strings(raw_src)
    tests: List[TestCaseResult] = [
        TestCaseResult(
            name="static_purity_check",
            passed=True,
            status="OK",
            message="Aucune construction impérative détectée.",
        )
    ]
    missing_bindings: List[str] = []
    for name in _EXPECTED_BINDINGS.get(ex_id, []):
        if name[0].isupper():
            found = bool(re.search(rf"\bmodule\s+{re.escape(name)}\b", cleaned))
        else:
            found = bool(re.search(rf"\blet\s+(?:rec\s+)?{re.escape(name)}\b", cleaned))
        tests.append(
            TestCaseResult(
                name=f"binding_{name}",
                passed=found,
                status="OK" if found else "KO",
                message="Déclaration trouvée" if found else f"Déclaration '{name}' introuvable",
            )
        )
        if not found:
            missing_bindings.append(name)

    todo_count = len(re.findall(r'failwith\s+"TODO"', raw_src))
    summary_parts = [
        "OCaml compiler (ocamlc) not found — install with: sudo apt install ocaml (or opam init)",
        "Static purity check: OK",
        f"Bindings found: {len(_EXPECTED_BINDINGS.get(ex_id, [])) - len(missing_bindings)}/{len(_EXPECTED_BINDINGS.get(ex_id, []))}",
    ]
    if missing_bindings:
        summary_parts.append("Missing bindings: " + ", ".join(missing_bindings))
    if todo_count > 0:
        summary_parts.append(f'Remaining TODO stubs: {todo_count} (failwith "TODO")')
    return tests, "\n".join(summary_parts)


def grade_exercise(project_root: str, ex_id: str) -> ExerciseGradeResult:
    """Grade a Ring 01 OCaml exercise via static purity checks + ocamlc execution."""
    t0 = time.monotonic()
    spec = _EX_MAP.get(ex_id)
    if spec is None:
        return ExerciseGradeResult(
            ex_id=ex_id,
            title=ex_id,
            status="CRASH",
            score=0,
            max_score=0,
            trace=f"Exercice inconnu : {ex_id}",
        )

    module_dir = Path(project_root) / "ring01_pf_ocaml"
    missing = [rel for rel in spec.files if not (module_dir / rel).is_file()]
    if missing:
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status="MISSING_FILE",
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            trace="Fichier(s) manquant(s) : " + ", ".join(missing),
            duration_ms=int((time.monotonic() - t0) * 1000),
        )

    rel = spec.files[0]
    src_path = module_dir / rel
    raw_src = src_path.read_text(encoding="utf-8", errors="replace")

    forbidden_err = _check_static_purity(ex_id, rel, raw_src)
    if forbidden_err:
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status="FORBIDDEN",
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            trace=forbidden_err,
            duration_ms=int((time.monotonic() - t0) * 1000),
        )

    if shutil.which("ocamlc") is None:
        static_tests, report = _static_binding_report(ex_id, raw_src)
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status="MISSING_TOOLCHAIN",
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            tests=static_tests,
            trace=report,
            duration_ms=int((time.monotonic() - t0) * 1000),
        )

    mod_name, harness_code = _OCAML_TESTS[ex_id]
    with tempfile.TemporaryDirectory(prefix=f"moulinette_ocaml_{ex_id}_") as tmp:
        tmp_path = Path(tmp)
        student_ml = tmp_path / f"{mod_name.lower()}.ml"
        harness_ml = tmp_path / "moulinette_runner.ml"
        runner_exe = tmp_path / "moulinette_runner"

        student_ml.write_text(raw_src, encoding="utf-8")
        harness_ml.write_text(harness_code, encoding="utf-8")

        compile_cmd = [
            "ocamlc",
            "-w",
            "+A-4-42-44-48-70",
            "-o",
            str(runner_exe),
            str(student_ml),
            str(harness_ml),
        ]
        try:
            comp = subprocess.run(
                compile_cmd,
                capture_output=True,
                text=True,
                timeout=15,
                cwd=str(tmp_path),
            )
        except subprocess.TimeoutExpired:
            return ExerciseGradeResult(
                ex_id=spec.ex_id,
                title=spec.title,
                status="TIMEOUT",
                score=0,
                max_score=spec.points,
                is_bonus=spec.is_bonus,
                trace="Timeout lors de la compilation ocamlc.",
                duration_ms=int((time.monotonic() - t0) * 1000),
            )

        if comp.returncode != 0:
            return ExerciseGradeResult(
                ex_id=spec.ex_id,
                title=spec.title,
                status="COMPILE_ERROR",
                score=0,
                max_score=spec.points,
                is_bonus=spec.is_bonus,
                trace=(comp.stderr or comp.stdout).strip(),
                duration_ms=int((time.monotonic() - t0) * 1000),
            )

        try:
            run = subprocess.run(
                [str(runner_exe)],
                capture_output=True,
                text=True,
                timeout=10,
                cwd=str(tmp_path),
            )
        except subprocess.TimeoutExpired:
            return ExerciseGradeResult(
                ex_id=spec.ex_id,
                title=spec.title,
                status="TIMEOUT",
                score=0,
                max_score=spec.points,
                is_bonus=spec.is_bonus,
                trace="Timeout (10s) lors de l'exécution OCaml (récursion infinie ?).",
                duration_ms=int((time.monotonic() - t0) * 1000),
            )

    tests: List[TestCaseResult] = []
    for line in run.stdout.splitlines():
        if not line.startswith("__TEST__|"):
            continue
        parts = line.split("|", 5)
        if len(parts) < 6:
            continue
        _, name, status, expected, got, msg = parts
        tests.append(
            TestCaseResult(
                name=name,
                passed=(status == "OK"),
                status=status,
                message=msg,
                expected=expected,
                got=got,
            )
        )

    duration_ms = int((time.monotonic() - t0) * 1000)

    if not tests:
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status="CRASH",
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            trace=(run.stderr or run.stdout or "Aucun résultat de test produit.").strip(),
            duration_ms=duration_ms,
        )

    if all(t.passed for t in tests):
        overall = "OK"
        score = spec.points
    elif any(t.status == "NOT_IMPLEMENTED" for t in tests) and not any(t.status == "KO" for t in tests):
        overall = "NOT_IMPLEMENTED"
        score = 0
    else:
        overall = "KO"
        score = 0

    trace_lines = [f"[{t.status}] {t.name}: {t.message}" for t in tests if not t.passed]
    if run.stderr.strip():
        trace_lines.append("stderr:\n" + run.stderr.strip())

    return ExerciseGradeResult(
        ex_id=spec.ex_id,
        title=spec.title,
        status=overall,
        score=score,
        max_score=spec.points,
        is_bonus=spec.is_bonus,
        tests=tests,
        trace="\n".join(trace_lines),
        duration_ms=duration_ms,
    )


def get_module_spec() -> ModuleSpec:
    """Return the ModuleSpec for Ring 01 — Programmation Fonctionnelle (OCaml)."""
    return ModuleSpec(
        module_id="ring01_pf_ocaml",
        ring=1,
        name="Programmation Fonctionnelle (OCaml)",
        course_ref="fac_cmtm/Programmation_fonctionnelle",
        language="OCaml",
        directory="ring01_pf_ocaml",
        xp=1000,
        prerequisites=[],
        description=(
            "Programmation fonctionnelle pure en OCaml (CM1-CM3) : types de base et conversions, "
            "filtrage function/when et let ... in, curryfication et application partielle, "
            "polymorphisme paramétrique et combinatoires, récursivité let rec et accumulateurs."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
