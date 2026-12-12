"""Moulinette grader plugin for Ring 01 — Programmation Fonctionnelle (OCaml)."""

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
        title="Fonctions, Curryfication & Récursion Terminale",
        files=["ex00/recursivite.ml"],
        points=20,
        is_bonus=False,
        hints=[
            "Utilisez un accumulateur dans une fonction auxiliaire (let rec aux acc ... = ...) pour la récursion terminale.",
            "N'oubliez pas le mot-clé rec pour toute fonction récursive.",
            "Validez n < 0 avec invalid_arg pour puissance_rapide, fib_tail et iter.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Listes & Filtrage par Motifs",
        files=["ex01/listes.ml"],
        points=20,
        is_bonus=False,
        hints=[
            "List.rev, List.sort, List.length, List.flatten, List.concat et List.partition sont interdits.",
            "renverse est récursive terminale : let rec aux acc = function [] -> acc | x :: xs -> aux (x :: acc) xs.",
            "Pour tri_fusion, découpez la liste en deux moitiés puis fusionnez-les avec cmp.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Fonctions d'Ordre Supérieur",
        files=["ex02/ordre_superieur.ml"],
        points=20,
        is_bonus=False,
        hints=[
            "List.map, List.filter, List.fold_left, List.fold_right et List.map2 sont interdits.",
            "mon_fold_left f acc (x :: xs) = mon_fold_left f (f acc x) xs (récursive terminale).",
            "pipe fs x peut s'écrire en une ligne avec mon_fold_left !",
        ],
    ),
    ExerciseSpec(
        ex_id="ex03",
        title="Types Algébriques, option & Arbres Binaires",
        files=["ex03/arbres.ml"],
        points=20,
        is_bonus=False,
        hints=[
            "Pour est_abr, propagez les bornes (min_bound : int option) (max_bound : int option) sur tout le sous-arbre.",
            "Un arbre Vide est un ABR valide de taille 0 et hauteur 0.",
            "Ne modifiez pas la définition de type 'a arbre.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex04",
        title="Évaluateur d'Expressions & Environnement",
        files=["ex04/evaluateur.ml"],
        points=20,
        is_bonus=False,
        hints=[
            "Utilisez List.assoc_opt pour rechercher une variable dans env sans lever Not_found.",
            "En cas de division par 0, eval doit renvoyer None.",
            "Dans simplifier, simplifiez d'abord les sous-arbres gauche et droite avant de filtrer le nœud courant.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex05",
        title="BONUS : Modules, Signatures & File Fonctionnelle",
        files=["ex05/file.ml"],
        points=25,
        is_bonus=True,
        hints=[
            "Représentez la file par (sortie, entree) : enfiler ajoute en tête de entree, defiler retire en tête de sortie.",
            "Quand sortie est vide lors d'un defiler/tete, inversez entree dans sortie (coût amorti O(1)).",
            "Toutes les opérations doivent rester purement fonctionnelles (persistantes).",
        ],
    ),
]

_EX_MAP: Dict[str, ExerciseSpec] = {ex.ex_id: ex for ex in EXERCISES}

_EXPECTED_BINDINGS: Dict[str, List[str]] = {
    "ex00": ["pgcd", "puissance_rapide", "fib_tail", "compose", "iter"],
    "ex01": ["longueur", "renverse", "aplatir", "elimine_doublons", "partition", "tri_fusion"],
    "ex02": ["mon_map", "mon_filter", "mon_fold_left", "mon_fold_right", "zip_with", "pipe"],
    "ex03": ["taille", "hauteur", "parcours_infixe", "est_abr", "inserer_abr", "map_arbre"],
    "ex04": ["eval", "simplifier", "vars_libres"],
    "ex05": ["FileDeuxListes", "vide", "est_vide", "taille", "enfiler", "tete", "defiler", "vers_liste"],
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

_FORBIDDEN_BY_EX: Dict[str, List[Tuple[re.Pattern[str], str]]] = {
    "ex01": [
        (re.compile(r"\bList\.length\b"), "List.length interdit dans ex01"),
        (re.compile(r"\bList\.rev\b"), "List.rev interdit dans ex01"),
        (re.compile(r"\bList\.flatten\b"), "List.flatten interdit dans ex01"),
        (re.compile(r"\bList\.concat\b"), "List.concat interdit dans ex01"),
        (re.compile(r"\bList\.partition\b"), "List.partition interdit dans ex01"),
        (re.compile(r"\bList\.sort\b"), "List.sort interdit dans ex01"),
    ],
    "ex02": [
        (re.compile(r"\bList\.map\b"), "List.map interdit dans ex02"),
        (re.compile(r"\bList\.filter\b"), "List.filter interdit dans ex02"),
        (re.compile(r"\bList\.fold_left\b"), "List.fold_left interdit dans ex02"),
        (re.compile(r"\bList\.fold_right\b"), "List.fold_right interdit dans ex02"),
        (re.compile(r"\bList\.map2\b"), "List.map2 interdit dans ex02"),
    ],
}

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

let assert_invalid_arg f msg =
  let raised =
    try ignore (f ()); false
    with
    | Failure s when s = "TODO" -> raise (Failure "TODO")
    | Invalid_argument _ -> true
    | exn -> failwith ("ASSERT: " ^ msg ^ " (got " ^ Printexc.to_string exn ^ ")")
  in
  if not raised then failwith ("ASSERT: " ^ msg ^ " (expected Invalid_argument)")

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
        "Recursivite",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "pgcd_normal_and_edge" (fun () ->
    assert_eq 6 (Recursivite.pgcd 48 18) "pgcd 48 18 = 6";
    assert_eq 1 (Recursivite.pgcd 17 31) "pgcd 17 31 = 1";
    assert_eq 12 (Recursivite.pgcd 12 0) "pgcd 12 0 = 12";
    assert_eq 6 (Recursivite.pgcd (-48) 18) "pgcd (-48) 18 = 6"
  );
  run_test "puissance_rapide_values" (fun () ->
    assert_eq 1 (Recursivite.puissance_rapide 5 0) "5^0 = 1";
    assert_eq 1024 (Recursivite.puissance_rapide 2 10) "2^10 = 1024";
    assert_eq (-27) (Recursivite.puissance_rapide (-3) 3) "(-3)^3 = -27";
    assert_invalid_arg (fun () -> Recursivite.puissance_rapide 2 (-1)) "exposant négatif"
  );
  run_test "fib_tail_values_and_large" (fun () ->
    assert_eq 0 (Recursivite.fib_tail 0) "fib 0";
    assert_eq 1 (Recursivite.fib_tail 1) "fib 1";
    assert_eq 55 (Recursivite.fib_tail 10) "fib 10";
    assert_eq 12586269025 (Recursivite.fib_tail 50) "fib 50 (tail-rec)";
    assert_invalid_arg (fun () -> Recursivite.fib_tail (-2)) "n négatif"
  );
  run_test "compose_polymorphic" (fun () ->
    let f = Recursivite.compose string_of_int (fun x -> x * 2) in
    assert_eq "14" (f 7) "compose string_of_int (*2) 7"
  );
  run_test "iter_tail_recursive" (fun () ->
    assert_eq 5 (Recursivite.iter 0 (fun x -> x + 1) 5) "iter 0";
    assert_eq 100005 (Recursivite.iter 100000 (fun x -> x + 1) 5) "iter 100000 (tail-rec)";
    assert_invalid_arg (fun () -> Recursivite.iter (-1) (fun x -> x) 0) "iter n < 0"
  )
""",
    ),
    "ex01": (
        "Listes",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "longueur_and_renverse" (fun () ->
    assert_eq 0 (Listes.longueur []) "longueur []";
    assert_eq 4 (Listes.longueur [1; 2; 3; 4]) "longueur [1;2;3;4]";
    assert_eq [] (Listes.renverse []) "renverse []";
    assert_eq [4; 3; 2; 1] (Listes.renverse [1; 2; 3; 4]) "renverse [1;2;3;4]"
  );
  run_test "aplatir_nested" (fun () ->
    assert_eq [] (Listes.aplatir []) "aplatir []";
    assert_eq [1; 2; 3; 4; 5] (Listes.aplatir [[1; 2]; []; [3]; [4; 5]]) "aplatir"
  );
  run_test "elimine_doublons_order" (fun () ->
    assert_eq [] (Listes.elimine_doublons []) "elimine_doublons []";
    assert_eq [1; 2; 3; 4] (Listes.elimine_doublons [1; 2; 1; 3; 2; 4; 3]) "première occurrence"
  );
  run_test "partition_order" (fun () ->
    assert_eq ([2; 4; 6], [1; 3; 5])
      (Listes.partition (fun x -> x mod 2 = 0) [1; 2; 3; 4; 5; 6])
      "partition pairs/impairs"
  );
  run_test "tri_fusion_int_and_desc" (fun () ->
    assert_eq [] (Listes.tri_fusion compare []) "tri []";
    assert_eq [1] (Listes.tri_fusion compare [1]) "tri [1]";
    assert_eq [1; 2; 3; 4; 5; 5; 9] (Listes.tri_fusion compare [5; 2; 9; 1; 5; 3; 4]) "tri asc";
    assert_eq [9; 5; 3; 1] (Listes.tri_fusion (fun a b -> compare b a) [3; 9; 1; 5]) "tri desc"
  )
""",
    ),
    "ex02": (
        "Ordre_superieur",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "mon_map_and_filter" (fun () ->
    assert_eq [2; 4; 6] (Ordre_superieur.mon_map (fun x -> x * 2) [1; 2; 3]) "mon_map";
    assert_eq [] (Ordre_superieur.mon_map (fun x -> x + 1) []) "mon_map []";
    assert_eq [2; 4] (Ordre_superieur.mon_filter (fun x -> x mod 2 = 0) [1; 2; 3; 4; 5]) "mon_filter"
  );
  run_test "mon_fold_left_and_right" (fun () ->
    assert_eq 15 (Ordre_superieur.mon_fold_left (+) 0 [1; 2; 3; 4; 5]) "fold_left sum";
    assert_eq (-10) (Ordre_superieur.mon_fold_left (-) 0 [1; 2; 3; 4]) "fold_left order";
    assert_eq (-2) (Ordre_superieur.mon_fold_right (-) [1; 2; 3; 4] 0) "fold_right order"
  );
  run_test "zip_with_shortest" (fun () ->
    assert_eq [11; 22; 33] (Ordre_superieur.zip_with (+) [1; 2; 3; 4] [10; 20; 30]) "zip_with";
    assert_eq [] (Ordre_superieur.zip_with (+) [] [1; 2]) "zip_with empty"
  );
  run_test "pipe_order" (fun () ->
    let res = Ordre_superieur.pipe [(fun x -> x + 1); (fun x -> x * 3); (fun x -> x - 2)] 4 in
    assert_eq 13 res "((4+1)*3)-2 = 13";
    assert_eq 42 (Ordre_superieur.pipe [] 42) "pipe []"
  )
""",
    ),
    "ex03": (
        "Arbres",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "taille_hauteur_vide_et_arbre" (fun () ->
    assert_eq 0 (Arbres.taille Arbres.Vide) "taille Vide";
    assert_eq 0 (Arbres.hauteur Arbres.Vide) "hauteur Vide";
    let t = Arbres.Noeud (5, Arbres.Noeud (3, Arbres.Vide, Arbres.Vide), Arbres.Noeud (8, Arbres.Noeud (6, Arbres.Vide, Arbres.Vide), Arbres.Vide)) in
    assert_eq 4 (Arbres.taille t) "taille = 4";
    assert_eq 3 (Arbres.hauteur t) "hauteur = 3"
  );
  run_test "parcours_infixe" (fun () ->
    let t = Arbres.Noeud (5, Arbres.Noeud (3, Arbres.Noeud (1, Arbres.Vide, Arbres.Vide), Arbres.Noeud (4, Arbres.Vide, Arbres.Vide)), Arbres.Noeud (8, Arbres.Vide, Arbres.Vide)) in
    assert_eq [1; 3; 4; 5; 8] (Arbres.parcours_infixe t) "parcours infixe"
  );
  run_test "est_abr_strict_and_deep_violation" (fun () ->
    assert_true (Arbres.est_abr Arbres.Vide) "Vide est ABR";
    let ok = Arbres.Noeud (10, Arbres.Noeud (5, Arbres.Vide, Arbres.Noeud (7, Arbres.Vide, Arbres.Vide)), Arbres.Noeud (15, Arbres.Vide, Arbres.Vide)) in
    assert_true (Arbres.est_abr ok) "ABR valide";
    let bad = Arbres.Noeud (10, Arbres.Noeud (5, Arbres.Vide, Arbres.Noeud (12, Arbres.Vide, Arbres.Vide)), Arbres.Noeud (15, Arbres.Vide, Arbres.Vide)) in
    assert_true (not (Arbres.est_abr bad)) "12 dans sous-arbre gauche de 10 => pas ABR"
  );
  run_test "inserer_abr_and_map_arbre" (fun () ->
    let t = List.fold_left (fun acc x -> Arbres.inserer_abr x acc) Arbres.Vide [5; 3; 8; 1; 4; 3] in
    assert_true (Arbres.est_abr t) "résultat est ABR";
    assert_eq [1; 3; 4; 5; 8] (Arbres.parcours_infixe t) "insertion sans doublon";
    let t2 = Arbres.map_arbre (fun x -> x * 10) t in
    assert_eq [10; 30; 40; 50; 80] (Arbres.parcours_infixe t2) "map_arbre"
  )
""",
    ),
    "ex04": (
        "Evaluateur",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "eval_env_and_ops" (fun () ->
    let env = [("x", 6); ("y", 2)] in
    let e = Evaluateur.Add (Evaluateur.Mul (Evaluateur.Var "x", Evaluateur.Const 3), Evaluateur.Div (Evaluateur.Var "x", Evaluateur.Var "y")) in
    assert_eq (Some 21) (Evaluateur.eval env e) "6*3 + 6/2 = 21"
  );
  run_test "eval_div_zero_and_unbound" (fun () ->
    let env = [("x", 5)] in
    assert_eq None (Evaluateur.eval env (Evaluateur.Div (Evaluateur.Var "x", Evaluateur.Const 0))) "div par 0 -> None";
    assert_eq None (Evaluateur.eval env (Evaluateur.Add (Evaluateur.Const 1, Evaluateur.Var "z"))) "variable inconnue -> None"
  );
  run_test "simplifier_identities_and_folding" (fun () ->
    let e = Evaluateur.Add (Evaluateur.Mul (Evaluateur.Var "x", Evaluateur.Const 1), Evaluateur.Mul (Evaluateur.Var "y", Evaluateur.Const 0)) in
    assert_eq (Evaluateur.Var "x") (Evaluateur.simplifier e) "x*1 + y*0 -> x";
    let folded = Evaluateur.Add (Evaluateur.Const 2, Evaluateur.Mul (Evaluateur.Const 3, Evaluateur.Const 4)) in
    assert_eq (Evaluateur.Const 14) (Evaluateur.simplifier folded) "constant folding"
  );
  run_test "vars_libres_sorted_unique" (fun () ->
    let e = Evaluateur.Add (Evaluateur.Mul (Evaluateur.Var "z", Evaluateur.Var "a"), Evaluateur.Sub (Evaluateur.Var "m", Evaluateur.Var "a")) in
    assert_eq ["a"; "m"; "z"] (Evaluateur.vars_libres e) "vars_libres triées uniques";
    assert_eq [] (Evaluateur.vars_libres (Evaluateur.Const 42)) "const -> []"
  )
""",
    ),
    "ex05": (
        "File",
        _OCAML_HARNESS_HEADER
        + r"""
let () =
  run_test "file_empty_and_fifo" (fun () ->
    let q0 = File.FileDeuxListes.vide in
    assert_true (File.FileDeuxListes.est_vide q0) "vide";
    assert_eq 0 (File.FileDeuxListes.taille q0) "taille 0";
    assert_eq None (File.FileDeuxListes.tete q0) "tete vide";
    assert_eq None (File.FileDeuxListes.defiler q0) "defiler vide";
    let q1 = File.FileDeuxListes.enfiler 1 q0 in
    let q2 = File.FileDeuxListes.enfiler 2 q1 in
    let q3 = File.FileDeuxListes.enfiler 3 q2 in
    assert_eq 3 (File.FileDeuxListes.taille q3) "taille 3";
    assert_eq (Some 1) (File.FileDeuxListes.tete q3) "tete = 1";
    assert_eq [1; 2; 3] (File.FileDeuxListes.vers_liste q3) "vers_liste FIFO"
  );
  run_test "file_defiler_and_persistence" (fun () ->
    let q = File.FileDeuxListes.(vide |> enfiler "a" |> enfiler "b" |> enfiler "c") in
    match File.FileDeuxListes.defiler q with
    | None -> assert_true false "defiler non vide"
    | Some (x, q') ->
        assert_eq "a" x "premier sorti = a";
        assert_eq ["b"; "c"] (File.FileDeuxListes.vers_liste q') "reste [b; c]";
        assert_eq ["a"; "b"; "c"] (File.FileDeuxListes.vers_liste q) "persistance de q"
  );
  run_test "file_interleaved_ops" (fun () ->
    let q = File.FileDeuxListes.(vide |> enfiler 10 |> enfiler 20) in
    let q = match File.FileDeuxListes.defiler q with Some (10, q') -> q' | _ -> failwith "bad" in
    let q = File.FileDeuxListes.(q |> enfiler 30 |> enfiler 40) in
    assert_eq [20; 30; 40] (File.FileDeuxListes.vers_liste q) "interleaved FIFO"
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
        f"Static purity check: OK",
        f"Bindings found: {len(_EXPECTED_BINDINGS.get(ex_id, [])) - len(missing_bindings)}/{len(_EXPECTED_BINDINGS.get(ex_id, []))}",
    ]
    if missing_bindings:
        summary_parts.append("Missing bindings: " + ", ".join(missing_bindings))
    if todo_count > 0:
        summary_parts.append(f"Remaining TODO stubs: {todo_count} (failwith \"TODO\")")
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
            "Programmation fonctionnelle pure en OCaml : curryfication, récursion terminale, "
            "listes et filtrage par motifs, ordre supérieur, types algébriques & arbres, "
            "évaluateur d'expressions, modules et files persistantes."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
