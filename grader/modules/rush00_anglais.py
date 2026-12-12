"""Moulinette grader plugin for Rush 00 — Anglais Scientifique & Oral L2.

Grounded directly in:
- fac_cmtm/fiches-revision/rattrapage/src/ang.html
- fac_cmtm/fiches-revision/anglais/fiche.html
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import time
from typing import Any

from grader.types import (
    ExerciseGradeResult,
    ExerciseSpec,
    ModuleSpec,
    TestCaseResult,
)

MODULE_ID = "rush00_anglais"
MODULE_DIR = "rush00_anglais"
SUBPROCESS_TIMEOUT_S = 10
RESULT_MARKER = "__RUSH00_RESULT_JSON__:"

EXERCISES: list[ExerciseSpec] = [
    ExerciseSpec(
        ex_id="ex00",
        title="Scientific Vocabulary, False Friends & Academic Connectors",
        files=["ex00/vocab_drill.py"],
        points=50,
        is_bonus=False,
        hints=[
            "Review fac_cmtm/fiches-revision/rattrapage/src/ang.html (Peptides, Light Pollution, Phrasal Verbs p.22, Grammaire en contexte) and fiche.html (Mots de liaison).",
            "Watch out for classic French-English traps: 'actually' = en fait (NOT actuellement), 'eventually' = finalement (NOT éventuellement), 'bring about' = cause (NOT bring out), and 'since' = starting point vs 'for' = duration.",
            "In grammar_drills(), passive voice follows BE (in the right tense) + past participle (e.g., 'Human trials were carried out.'), present perfect goes with 'since 2012', and past simple goes with a finished past date like 'in 2010'.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Scientific Abstract & Data Description Analyzer",
        files=["ex01/abstract_builder.py"],
        points=50,
        is_bonus=False,
        hints=[
            "For classify_imrad(), lowercase the sentence and match academic cue phrases in priority order (Objective/Conclusion/Methodology/Results/Background) — e.g. 'the aim of' -> Objective, 'were carried out' -> Methodology, '%' or 'rose by' -> Results.",
            "For analyze_trend(), raise ValueError when len(values) < 2; check plateau first (span <= 0.02 * max(abs(values[0]), 1.0)), then fluctuate (both positive and negative steps), then monotonic increase or decrease.",
            "For describe_trend(), call analyze_trend(values) and format a full English sentence starting with a capital letter, ending with '.', naming the metric, start_year, end_year, intensity, direction, and key numbers.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="Oral Presentation Pitch Validator (Bonus)",
        files=["ex02/oral_pitch.py"],
        points=25,
        is_bonus=True,
        hints=[
            "Check fac_cmtm/fiches-revision/anglais/fiche.html (Brochure L2 pp. 28-33): include greeting/hook, aim, structured body, conclusion, Q&A invitation, and at least 3 signposting sentences — and never pick a forbidden 'space' video from p.28!",
            "Avoid informal contractions (don't, it's, can't, I'm, gonna...) and Frenchisms (informations, evidences, make a research, to resume...) in both your own pitch and your validate_pitch() checks.",
            "Keep word_count between 80 and 450 words across hook, problem, method, key_finding, takeaway, and signposting, and include at least 2 signposting cues from fiche.html plus 1 academic connector (however, moreover, therefore, whereas, in order to...).",
        ],
    ),
]

_EXERCISE_BY_ID: dict[str, ExerciseSpec] = {ex.ex_id: ex for ex in EXERCISES}


# ---------------------------------------------------------------------------
# Subprocess harness templates (executed in isolated python3 processes)
# ---------------------------------------------------------------------------

_COMMON_LOADER = r"""
import importlib.util
import json
import os
import re
import sys
import traceback

RESULT_MARKER = "__RUSH00_RESULT_JSON__:"

def emit(payload):
    print(RESULT_MARKER + json.dumps(payload, ensure_ascii=False))

def load_student_module(filepath):
    try:
        with open(filepath, "r", encoding="utf-8") as fh:
            source = fh.read()
        compile(source, filepath, "exec")
    except SyntaxError as exc:
        emit({
            "fatal": "COMPILE_ERROR",
            "message": f"SyntaxError at line {exc.lineno}: {exc.msg}",
            "trace": traceback.format_exc(),
        })
        sys.exit(0)

    spec = importlib.util.spec_from_file_location("student_mod", filepath)
    if spec is None or spec.loader is None:
        emit({"fatal": "CRASH", "message": "Unable to load module spec", "trace": ""})
        sys.exit(0)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
    except NotImplementedError as exc:
        emit({"fatal": "NOT_IMPLEMENTED", "message": str(exc) or "TODO", "trace": ""})
        sys.exit(0)
    except Exception:
        emit({
            "fatal": "CRASH",
            "message": "Exception raised while importing module",
            "trace": traceback.format_exc(),
        })
        sys.exit(0)
    return mod

def is_todo_value(val):
    if isinstance(val, str):
        return val.strip().upper() in ("TODO", "FIXME", "")
    if isinstance(val, list):
        return len(val) == 0 or all(is_todo_value(x) for x in val)
    if isinstance(val, dict):
        return len(val) == 0 or all(is_todo_value(v) for v in val.values())
    return False
"""

_EX00_RUNNER = _COMMON_LOADER + r"""
def norm(s):
    return re.sub(r"\s+", " ", str(s).strip().lower())

def norm_sentence(s):
    s = re.sub(r"\s+", " ", str(s).strip().lower())
    return s.rstrip(".!?")

def run(filepath):
    mod = load_student_module(filepath)
    tests = []

    # 1. False friends (12 pts)
    ff_expected = {
        "actuellement": ({"currently"}, "'actuellement' = 'currently' (NOT 'actually', which means 'en fait')."),
        "en_fait": ({"actually"}, "'en fait' = 'actually' (classic French-English false friend)."),
        "finalement": ({"eventually"}, "'finalement / à terme' = 'eventually' (NOT 'éventuellement')."),
        "eventuellement": ({"possibly"}, "'éventuellement' = 'possibly' (NOT 'eventually')."),
        "librairie": ({"bookshop", "bookstore"}, "'librairie' = 'bookshop' or 'bookstore' ('library' means bibliothèque)."),
        "bibliotheque": ({"library"}, "'bibliothèque' = 'library' (false friend of 'librairie')."),
        "donnee_singulier": ({"datum"}, "Singular of 'data' in scientific English is 'datum'."),
        "raisonnable": ({"sensible"}, "'raisonnable / sensé' = 'sensible' ('sensitive' means sensible/réactif)."),
    }

    # 2. Course vocabulary & phrasal verbs p.22 (14 pts)
    vocab_expected = {
        "impairing": ({"hindering"}, "From ang.html (Light Pollution): 'impairing' = 'hindering' (gêner)."),
        "adversely": ({"detrimentally"}, "From ang.html (Light Pollution): 'adversely' = 'detrimentally' (de façon néfaste)."),
        "to_mitigate_the_impact": ({"to reduce the effects", "reduce the effects"}, "From ang.html: 'to mitigate the impact' = 'to reduce the effects'."),
        "to_interfere_with": ({"to disrupt", "disrupt"}, "From ang.html: 'to interfere with' = 'to disrupt'."),
        "bring_about": ({"cause", "to cause"}, "Watch the trap in ang.html p.22: 'bring about' = 'cause' (NOT 'bring out')."),
        "carry_out": ({"perform", "to perform"}, "From ang.html p.22: 'carry out' = 'perform' (e.g., carry out human trials)."),
        "come_up_with": ({"invent", "to invent"}, "From ang.html p.22 & fiche.html: 'come up with' = 'invent'."),
        "wipe_out": ({"eradicate", "to eradicate"}, "From ang.html p.22: 'wipe out' = 'eradicate'."),
        "run_out": ({"be depleted", "to be depleted"}, "From ang.html p.22: 'run out' = 'be depleted'."),
        "a_cautionary_tale": ({"a warning story", "warning story"}, "From ang.html (Peptides/FDA): 'a cautionary tale' = 'a warning story'."),
    }

    # 3. Academic connectors & time prepositions (14 pts)
    conn_expected = {
        "contrast_concession": ({"however"}, "Use 'however' for contrast/concession (fiche.html: Mots de liaison)."),
        "addition": ({"moreover"}, "Use 'moreover' to add a supporting argument (fiche.html: Mots de liaison)."),
        "consequence": ({"therefore"}, "Use 'therefore' to express a logical consequence (fiche.html: Mots de liaison)."),
        "direct_comparison": ({"whereas"}, "Use 'whereas' for direct comparison between two clauses (fiche.html)."),
        "purpose_infinitive": ({"in order to", "so as to"}, "Before an infinitive verb, use 'in order to' or 'so as to' (fiche.html: But)."),
        "time_starting_point": ({"since"}, "From ang.html: 'since' + starting point (since 2012), NOT 'for'."),
        "time_duration": ({"for"}, "From ang.html: 'for' + duration (for three weeks), NOT 'since'."),
        "time_noun_period": ({"during"}, "From ang.html: 'during' + noun (during the war), NOT 'while'."),
        "time_clause": ({"while"}, "From ang.html: 'while' + subject + verb (while the video was playing)."),
    }

    # 4. Grammar drills: passive voice & present perfect vs past simple (10 pts)
    gram_expected = {
        "passive_trials": (
            {"human trials were carried out", "human trials were carried out by researchers"},
            "Passive voice = BE (past simple: 'were') + past participle ('carried out'): 'Human trials were carried out (by researchers).'",
        ),
        "passive_drug": (
            {"the drug was not approved", "the drug was not approved by the fda"},
            "Passive voice = BE (past simple: 'was not') + past participle ('approved'): 'The drug was not approved (by the FDA).'",
        ),
        "tense_since_2012": (
            {"has increased"},
            "With 'since 2012' (past linked to present), use present perfect: 'has increased'.",
        ),
        "tense_in_2010": (
            {"commissioned"},
            "With a finished past date ('in 2010'), always use past simple: 'commissioned' (never present perfect).",
        ),
    }

    groups = [
        ("fix_false_friends", "False Friends", ff_expected, 12, norm),
        ("match_course_vocab", "Course Vocabulary & Phrasal Verbs", vocab_expected, 14, norm),
        ("pick_connectors", "Academic Connectors & Time Prepositions", conn_expected, 14, norm),
        ("grammar_drills", "Passive Voice & Tense Drills", gram_expected, 10, norm_sentence),
    ]

    total_score = 0
    all_not_impl = True

    for fn_name, label, expected_map, max_pts, normalizer in groups:
        fn = getattr(mod, fn_name, None)
        if fn is None or not callable(fn):
            all_not_impl = False
            tests.append({
                "name": fn_name,
                "passed": False,
                "status": "KO",
                "message": f"Missing required function '{fn_name}()' in ex00/vocab_drill.py.",
                "expected": f"callable {fn_name}()",
                "got": "missing",
                "points": 0,
                "max_points": max_pts,
            })
            continue
        try:
            got = fn()
        except NotImplementedError:
            tests.append({
                "name": fn_name,
                "passed": False,
                "status": "NOT_IMPLEMENTED",
                "message": f"{label}: raises NotImplementedError (TODO).",
                "expected": "completed dict",
                "got": "NotImplementedError",
                "points": 0,
                "max_points": max_pts,
            })
            continue
        except Exception as exc:
            all_not_impl = False
            tests.append({
                "name": fn_name,
                "passed": False,
                "status": "CRASH",
                "message": f"{label} raised {type(exc).__name__}: {exc}",
                "expected": "dict[str, str]",
                "got": type(exc).__name__,
                "points": 0,
                "max_points": max_pts,
            })
            continue

        if not isinstance(got, dict):
            all_not_impl = False
            tests.append({
                "name": fn_name,
                "passed": False,
                "status": "KO",
                "message": f"{fn_name}() must return a dict[str, str].",
                "expected": "dict",
                "got": type(got).__name__,
                "points": 0,
                "max_points": max_pts,
            })
            continue

        if is_todo_value(got):
            tests.append({
                "name": fn_name,
                "passed": False,
                "status": "NOT_IMPLEMENTED",
                "message": f"{label}: all entries are still 'TODO'.",
                "expected": "completed answers",
                "got": "TODO",
                "points": 0,
                "max_points": max_pts,
            })
            continue

        all_not_impl = False
        correct = 0
        wrong_notes = []
        todo_keys = []
        for key, (accepted, explanation) in expected_map.items():
            if key not in got:
                wrong_notes.append(f"Missing key '{key}'.")
                continue
            val = got[key]
            if is_todo_value(val):
                todo_keys.append(key)
                continue
            if normalizer(val) in accepted:
                correct += 1
            else:
                wrong_notes.append(f"[{key}] got '{val}' -> {explanation}")

        earned = round(max_pts * correct / len(expected_map))
        total_score += earned
        passed = (correct == len(expected_map))
        if passed:
            msg = f"{label}: {correct}/{len(expected_map)} correct!"
            st = "OK"
        else:
            details = []
            if todo_keys:
                details.append(f"Still TODO: {', '.join(todo_keys[:4])}{'...' if len(todo_keys) > 4 else ''}.")
            if wrong_notes:
                details.extend(wrong_notes[:3])
                if len(wrong_notes) > 3:
                    details.append(f"(+{len(wrong_notes) - 3} more)")
            msg = f"{label}: {correct}/{len(expected_map)} correct. " + " ".join(details)
            st = "KO"

        tests.append({
            "name": fn_name,
            "passed": passed,
            "status": st,
            "message": msg,
            "expected": f"{len(expected_map)}/{len(expected_map)} exact matches",
            "got": f"{correct}/{len(expected_map)}",
            "points": earned,
            "max_points": max_pts,
        })

    emit({
        "fatal": None,
        "all_not_impl": all_not_impl,
        "score": total_score,
        "tests": tests,
    })

if __name__ == "__main__":
    run(sys.argv[1])
"""

_EX01_RUNNER = _COMMON_LOADER + r"""
def run(filepath):
    mod = load_student_module(filepath)
    tests = []
    total_score = 0
    all_not_impl = True

    # ---- Test 1 & 2: classify_imrad (10 + 15 = 25 pts) ----
    classify_fn = getattr(mod, "classify_imrad", None)
    imrad_group_1 = [
        ("Over the past decade, artificial light at night has become a major pollutant affecting nocturnal animals.", "Background"),
        ("In recent years, injectable peptides have turned into a viral craze despite unproven claims.", "Background"),
        ("The aim of this study is to investigate how LED streetlights affect urban moth populations.", "Objective"),
        ("This paper seeks to examine the issue at stake in orbital mirror projects.", "Objective"),
    ]
    imrad_group_2 = [
        ("Double-blind human trials were carried out across three European hospitals.", "Methodology"),
        ("We collected and analyzed satellite brightness data using nocturnal radiometers.", "Methodology"),
        ("Results show that global light pollution rose by 2.2% per year between 2012 and 2016.", "Results"),
        ("The data revealed that sky brightness dropped by 35% in war-torn regions.", "Results"),
        ("Therefore, these findings highlight the importance of stricter regulations on outdoor lighting.", "Conclusion"),
        ("To sum up, the thalidomide crisis remains a cautionary tale for modern drug approval.", "Conclusion"),
    ]

    for test_name, cases, max_pts in [
        ("imrad_background_objective", imrad_group_1, 10),
        ("imrad_method_results_conclusion", imrad_group_2, 15),
    ]:
        if classify_fn is None or not callable(classify_fn):
            all_not_impl = False
            tests.append({
                "name": test_name, "passed": False, "status": "KO",
                "message": "Missing function classify_imrad(sentence).",
                "expected": "callable", "got": "missing",
                "points": 0, "max_points": max_pts,
            })
            continue
        not_impl_hit = False
        crashed = None
        correct = 0
        wrong = []
        for sent, exp in cases:
            try:
                got = classify_fn(sent)
            except NotImplementedError:
                not_impl_hit = True
                break
            except Exception as exc:
                crashed = f"{type(exc).__name__}: {exc}"
                break
            if is_todo_value(got):
                not_impl_hit = True
                break
            if isinstance(got, str) and got.strip().lower() == exp.lower():
                correct += 1
            else:
                wrong.append(f"Expected '{exp}', got '{got}' for: \"{sent[:55]}...\"")

        if not_impl_hit:
            tests.append({
                "name": test_name, "passed": False, "status": "NOT_IMPLEMENTED",
                "message": "classify_imrad() is not implemented yet (TODO).",
                "expected": "IMRaD label", "got": "TODO/NotImplementedError",
                "points": 0, "max_points": max_pts,
            })
        elif crashed:
            all_not_impl = False
            tests.append({
                "name": test_name, "passed": False, "status": "CRASH",
                "message": f"classify_imrad() crashed: {crashed}",
                "expected": "IMRaD label", "got": crashed,
                "points": 0, "max_points": max_pts,
            })
        else:
            all_not_impl = False
            earned = round(max_pts * correct / len(cases))
            total_score += earned
            passed = (correct == len(cases))
            msg = (
                f"IMRaD classification: {correct}/{len(cases)} correct!"
                if passed
                else f"IMRaD classification: {correct}/{len(cases)} correct. Tip: match academic cue phrases (aim/investigate -> Objective, were carried out/analyzed -> Methodology, rose by/% -> Results, therefore/to sum up -> Conclusion). "
                + " | ".join(wrong[:2])
            )
            tests.append({
                "name": test_name, "passed": passed, "status": "OK" if passed else "KO",
                "message": msg, "expected": f"{len(cases)}/{len(cases)}", "got": f"{correct}/{len(cases)}",
                "points": earned, "max_points": max_pts,
            })

    # ---- Test 3: analyze_trend (15 pts) ----
    analyze_fn = getattr(mod, "analyze_trend", None)
    trend_cases = [
        ([100.0, 102.2, 104.5, 106.8, 109.1], {"direction": "increase", "intensity": "gradual"}),
        ([10.0, 22.0, 40.0, 65.0], {"direction": "increase", "intensity": "sharp"}),
        ([100.0, 96.0, 93.0, 90.0], {"direction": "decrease", "intensity": "gradual"}),
        ([80.0, 65.0, 50.0, 40.0], {"direction": "decrease", "intensity": "sharp"}),
        ([50.0, 55.0, 48.0, 52.0], {"direction": "fluctuate", "intensity": "moderate"}),
        ([40.0, 75.0, 35.0, 68.0], {"direction": "fluctuate", "intensity": "sharp"}),
        ([12.0, 12.1, 11.95, 12.05], {"direction": "plateau", "intensity": "steady"}),
    ]
    if analyze_fn is None or not callable(analyze_fn):
        all_not_impl = False
        tests.append({
            "name": "analyze_trend_cases", "passed": False, "status": "KO",
            "message": "Missing function analyze_trend(values).",
            "expected": "callable", "got": "missing", "points": 0, "max_points": 15,
        })
    else:
        not_impl_hit = False
        crashed = None
        correct = 0
        wrong = []
        total_checks = len(trend_cases) + 1  # +1 for ValueError check
        for series, exp in trend_cases:
            try:
                got = analyze_fn(list(series))
            except NotImplementedError:
                not_impl_hit = True
                break
            except Exception as exc:
                crashed = f"{type(exc).__name__}: {exc}"
                break
            if is_todo_value(got):
                not_impl_hit = True
                break
            if isinstance(got, dict) and got.get("direction") == exp["direction"] and got.get("intensity") == exp["intensity"]:
                correct += 1
            else:
                wrong.append(f"series {series}: expected {exp}, got {got}")

        if not not_impl_hit and not crashed:
            try:
                analyze_fn([42.0])
                wrong.append("Expected ValueError for series with < 2 points.")
            except ValueError:
                correct += 1
            except NotImplementedError:
                not_impl_hit = True
            except Exception as exc:
                wrong.append(f"Expected ValueError for < 2 points, got {type(exc).__name__}.")

        if not_impl_hit:
            tests.append({
                "name": "analyze_trend_cases", "passed": False, "status": "NOT_IMPLEMENTED",
                "message": "analyze_trend() is not implemented yet (TODO).",
                "expected": "dict with direction & intensity", "got": "TODO/NotImplementedError",
                "points": 0, "max_points": 15,
            })
        elif crashed:
            all_not_impl = False
            tests.append({
                "name": "analyze_trend_cases", "passed": False, "status": "CRASH",
                "message": f"analyze_trend() crashed: {crashed}",
                "expected": "dict", "got": crashed, "points": 0, "max_points": 15,
            })
        else:
            all_not_impl = False
            earned = round(15 * correct / total_checks)
            total_score += earned
            passed = (correct == total_checks)
            msg = (
                f"Trend analysis: {correct}/{total_checks} checks passed!"
                if passed
                else f"Trend analysis: {correct}/{total_checks} passed. Check the 2% plateau threshold and 20% sharp threshold in subject.md. "
                + " | ".join(wrong[:2])
            )
            tests.append({
                "name": "analyze_trend_cases", "passed": passed, "status": "OK" if passed else "KO",
                "message": msg, "expected": f"{total_checks}/{total_checks}", "got": f"{correct}/{total_checks}",
                "points": earned, "max_points": 15,
            })

    # ---- Test 4: describe_trend (10 pts) ----
    describe_fn = getattr(mod, "describe_trend", None)
    desc_cases = [
        ("light pollution", [100.0, 102.2, 104.5, 109.1], 2012, 2016, ["light pollution", "2012", "2016", "gradual", "increase"]),
        ("LED adoption", [10.0, 25.0, 45.0, 65.0], 2010, 2020, ["led adoption", "2010", "2020", "sharp", "increase"]),
        ("sky brightness in Syria", [80.0, 60.0, 40.0], 2012, 2016, ["sky brightness in syria", "2012", "2016", "sharp", "decrease"]),
        ("solar output", [40.0, 75.0, 35.0, 68.0], 2015, 2020, ["solar output", "2015", "2020", "fluctuat"]),
        ("error rate", [12.0, 12.1, 11.95, 12.05], 2018, 2022, ["error rate", "2018", "2022"]),
    ]
    if describe_fn is None or not callable(describe_fn):
        all_not_impl = False
        tests.append({
            "name": "describe_trend_sentences", "passed": False, "status": "KO",
            "message": "Missing function describe_trend(metric, values, start_year, end_year).",
            "expected": "callable", "got": "missing", "points": 0, "max_points": 10,
        })
    else:
        not_impl_hit = False
        crashed = None
        correct = 0
        wrong = []
        for metric, series, y0, y1, must_contain in desc_cases:
            try:
                got = describe_fn(metric, list(series), y0, y1)
            except NotImplementedError:
                not_impl_hit = True
                break
            except Exception as exc:
                crashed = f"{type(exc).__name__}: {exc}"
                break
            if is_todo_value(got):
                not_impl_hit = True
                break
            if not isinstance(got, str):
                wrong.append(f"{metric}: expected str, got {type(got).__name__}")
                continue
            s = got.strip()
            low = s.lower()
            missing = [tok for tok in must_contain if tok not in low]
            if metric == "error rate" and ("plateau" not in low and "steady" not in low):
                missing.append("plateau/steady")
            if not s or not s[0].isupper() or not s.endswith("."):
                missing.append("Capital start + trailing '.'")
            if not missing:
                correct += 1
            else:
                wrong.append(f"{metric}: missing {missing} in \"{s}\"")

        if not_impl_hit:
            tests.append({
                "name": "describe_trend_sentences", "passed": False, "status": "NOT_IMPLEMENTED",
                "message": "describe_trend() is not implemented yet (TODO).",
                "expected": "grammatical English sentence", "got": "TODO/NotImplementedError",
                "points": 0, "max_points": 10,
            })
        elif crashed:
            all_not_impl = False
            tests.append({
                "name": "describe_trend_sentences", "passed": False, "status": "CRASH",
                "message": f"describe_trend() crashed: {crashed}",
                "expected": "str", "got": crashed, "points": 0, "max_points": 10,
            })
        else:
            all_not_impl = False
            earned = round(10 * correct / len(desc_cases))
            total_score += earned
            passed = (correct == len(desc_cases))
            msg = (
                f"Trend descriptions: {correct}/{len(desc_cases)} sentences well-formed!"
                if passed
                else f"Trend descriptions: {correct}/{len(desc_cases)} passed. Ensure full English sentences (capital letter + period) mentioning metric, years, intensity, and direction. "
                + " | ".join(wrong[:2])
            )
            tests.append({
                "name": "describe_trend_sentences", "passed": passed, "status": "OK" if passed else "KO",
                "message": msg, "expected": f"{len(desc_cases)}/{len(desc_cases)}", "got": f"{correct}/{len(desc_cases)}",
                "points": earned, "max_points": 10,
            })

    emit({
        "fatal": None,
        "all_not_impl": all_not_impl,
        "score": total_score,
        "tests": tests,
    })

if __name__ == "__main__":
    run(sys.argv[1])
"""

_EX02_RUNNER = _COMMON_LOADER + r"""
REQUIRED_KEYS = ("title", "source", "hook", "problem", "method", "key_finding", "takeaway", "signposting")
SIGNPOST_CUES = (
    "did you know",
    "have you ever heard",
    "the aim of",
    "the issue at stake",
    "first,",
    "which brings us to",
    "turn our attention to",
    "move on to",
    "it should be emphasized",
    "draw your attention to",
    "to sum up",
    "the bottom line",
    "any questions",
)
CONNECTORS = ("however", "moreover", "therefore", "whereas", "in order to", "so as to", "so that")
CONTRACTIONS = ("don't", "can't", "won't", "isn't", "aren't", "it's", "that's", "i'm", "we'll", "gonna", "wanna", "kinda")
FRENCHISMS = ("informations", "evidences", "equipments", "make a research", "to resume", "cependant", "donc", "par exemple")

def ref_validate(pitch):
    errors = []
    if not isinstance(pitch, dict):
        return {"valid": False, "word_count": 0, "errors": ["Pitch must be a dict."]}
    for k in REQUIRED_KEYS:
        if k not in pitch:
            errors.append(f"Missing key '{k}'.")
        elif k == "signposting":
            if not isinstance(pitch[k], list) or len(pitch[k]) < 3 or any(not isinstance(x, str) or not x.strip() for x in pitch[k]):
                errors.append("'signposting' must be a list of at least 3 non-empty strings.")
        else:
            if not isinstance(pitch[k], str) or not pitch[k].strip():
                errors.append(f"'{k}' must be a non-empty string.")

    parts = []
    for k in ("hook", "problem", "method", "key_finding", "takeaway"):
        if isinstance(pitch.get(k), str):
            parts.append(pitch[k])
    if isinstance(pitch.get("signposting"), list):
        parts.extend(x for x in pitch["signposting"] if isinstance(x, str))

    full_text = " ".join(parts)
    words = re.findall(r"[A-Za-z0-9'-]+", full_text)
    wc = len(words)
    if wc < 80 or wc > 450:
        errors.append(f"Word count must be between 80 and 450 words (got {wc}).")

    low = full_text.lower()
    found_cues = [c for c in SIGNPOST_CUES if c in low]
    if len(found_cues) < 2:
        errors.append("Include at least 2 signposting phrases from fiche.html (pp. 31-33).")

    if not any(re.search(r"\b" + re.escape(c) + r"\b", low) for c in CONNECTORS):
        errors.append("Include at least 1 academic connector (however, moreover, therefore, whereas, in order to, so as to, so that).")

    bad_contr = [c for c in CONTRACTIONS if re.search(r"\b" + re.escape(c) + r"\b", low)]
    if bad_contr:
        errors.append(f"Avoid informal contractions in formal scripts: {', '.join(bad_contr)}.")

    bad_fr = [f for f in FRENCHISMS if re.search(r"\b" + re.escape(f) + r"\b", low)]
    if bad_fr:
        errors.append(f"Avoid Frenchisms / false friends: {', '.join(bad_fr)}.")

    meta_low = f"{pitch.get('title', '')} {pitch.get('source', '')}".lower()
    if ("p.28" in meta_low or "page 28" in meta_low) and "space" in meta_low:
        errors.append("Forbidden topic: 'space' videos from brochure p.28 are not allowed (0/20 in fiche.html)!")

    return {"valid": len(errors) == 0, "word_count": wc, "errors": errors}

def run(filepath):
    mod = load_student_module(filepath)
    tests = []
    total_score = 0
    all_not_impl = True

    build_fn = getattr(mod, "build_oral_pitch", None)
    val_fn = getattr(mod, "validate_pitch", None)

    student_pitch = None
    # ---- Test 1: build_oral_pitch() (10 pts) ----
    if build_fn is None or not callable(build_fn):
        all_not_impl = False
        tests.append({
            "name": "own_pitch_structure_and_quality", "passed": False, "status": "KO",
            "message": "Missing function build_oral_pitch().",
            "expected": "callable", "got": "missing", "points": 0, "max_points": 10,
        })
    else:
        try:
            student_pitch = build_fn()
        except NotImplementedError:
            tests.append({
                "name": "own_pitch_structure_and_quality", "passed": False, "status": "NOT_IMPLEMENTED",
                "message": "build_oral_pitch() is not implemented yet (TODO).",
                "expected": "pitch dict", "got": "NotImplementedError", "points": 0, "max_points": 10,
            })
        except Exception as exc:
            all_not_impl = False
            tests.append({
                "name": "own_pitch_structure_and_quality", "passed": False, "status": "CRASH",
                "message": f"build_oral_pitch() crashed: {type(exc).__name__}: {exc}",
                "expected": "pitch dict", "got": type(exc).__name__, "points": 0, "max_points": 10,
            })
        else:
            if is_todo_value(student_pitch):
                tests.append({
                    "name": "own_pitch_structure_and_quality", "passed": False, "status": "NOT_IMPLEMENTED",
                    "message": "build_oral_pitch() still contains only 'TODO' markers.",
                    "expected": "completed pitch dict", "got": "TODO", "points": 0, "max_points": 10,
                })
                student_pitch = None
            else:
                all_not_impl = False
                ref = ref_validate(student_pitch)
                if ref["valid"]:
                    total_score += 10
                    tests.append({
                        "name": "own_pitch_structure_and_quality", "passed": True, "status": "OK",
                        "message": f"Great oral pitch! ({ref['word_count']} words, valid signposting, connectors, and formal English).",
                        "expected": "valid pitch", "got": f"valid ({ref['word_count']} words)",
                        "points": 10, "max_points": 10,
                    })
                else:
                    earned = max(0, 10 - 2 * len(ref["errors"]))
                    total_score += earned
                    tests.append({
                        "name": "own_pitch_structure_and_quality", "passed": False, "status": "KO",
                        "message": "Your oral pitch needs polish: " + " | ".join(ref["errors"][:3]),
                        "expected": "0 errors", "got": f"{len(ref['errors'])} error(s)",
                        "points": earned, "max_points": 10,
                    })

    # ---- Test 2: validate_pitch on valid pitch (5 pts) ----
    sample_valid = {
        "title": "Why LED Streetlights Are Decimating Moth Numbers",
        "source": "Nature Video",
        "hook": "Thank you for coming today. Did you know that global light pollution has increased by more than two percent every year since 2012?",
        "problem": "The aim of my presentation is to explain why energy-saving LED streetlights paradoxically worsen nocturnal ecosystem disruption. The issue at stake here is biodiversity loss.",
        "method": "Researchers carried out controlled field experiments across dark rural meadows in order to compare traditional sodium lamps with modern white LEDs.",
        "key_finding": "LED lamps are cheaper to operate; however, their blue-rich spectrum severely disrupts moth reproduction and impairs nocturnal pollination.",
        "takeaway": "To sum up, the bottom line is that cities should adopt shielded warm-spectrum lighting. Thank you all for listening. Do you have any questions?",
        "signposting": [
            "First, I am going to present the rise of artificial light pollution.",
            "Which brings us to the next point: how LEDs interfere with circadian rhythms.",
            "Now we will move on to practical solutions that mitigate the impact.",
        ],
    }

    if val_fn is None or not callable(val_fn):
        all_not_impl = False
        tests.append({
            "name": "validator_accepts_valid_pitch", "passed": False, "status": "KO",
            "message": "Missing function validate_pitch(pitch).",
            "expected": "callable", "got": "missing", "points": 0, "max_points": 5,
        })
        tests.append({
            "name": "validator_rejects_bad_pitches", "passed": False, "status": "KO",
            "message": "Missing function validate_pitch(pitch).",
            "expected": "callable", "got": "missing", "points": 0, "max_points": 10,
        })
    else:
        try:
            res_valid = val_fn(sample_valid)
        except NotImplementedError:
            tests.append({
                "name": "validator_accepts_valid_pitch", "passed": False, "status": "NOT_IMPLEMENTED",
                "message": "validate_pitch() is not implemented yet (TODO).",
                "expected": "dict", "got": "NotImplementedError", "points": 0, "max_points": 5,
            })
            tests.append({
                "name": "validator_rejects_bad_pitches", "passed": False, "status": "NOT_IMPLEMENTED",
                "message": "validate_pitch() is not implemented yet (TODO).",
                "expected": "dict", "got": "NotImplementedError", "points": 0, "max_points": 10,
            })
        except Exception as exc:
            all_not_impl = False
            tests.append({
                "name": "validator_accepts_valid_pitch", "passed": False, "status": "CRASH",
                "message": f"validate_pitch() crashed: {type(exc).__name__}: {exc}",
                "expected": "dict", "got": type(exc).__name__, "points": 0, "max_points": 5,
            })
            tests.append({
                "name": "validator_rejects_bad_pitches", "passed": False, "status": "CRASH",
                "message": f"validate_pitch() crashed: {type(exc).__name__}: {exc}",
                "expected": "dict", "got": type(exc).__name__, "points": 0, "max_points": 10,
            })
        else:
            all_not_impl = False
            ok_shape = (
                isinstance(res_valid, dict)
                and res_valid.get("valid") is True
                and isinstance(res_valid.get("word_count"), int)
                and 100 <= res_valid["word_count"] <= 200
                and isinstance(res_valid.get("errors"), list)
                and len(res_valid["errors"]) == 0
            )
            if ok_shape:
                total_score += 5
                tests.append({
                    "name": "validator_accepts_valid_pitch", "passed": True, "status": "OK",
                    "message": "validate_pitch() correctly accepted a compliant scientific oral pitch.",
                    "expected": "valid=True, errors=[]", "got": str(res_valid), "points": 5, "max_points": 5,
                })
            else:
                tests.append({
                    "name": "validator_accepts_valid_pitch", "passed": False, "status": "KO",
                    "message": f"validate_pitch() should accept a valid pitch with valid=True, accurate word_count, and errors=[]. Got: {res_valid}",
                    "expected": "valid=True, errors=[]", "got": str(res_valid), "points": 0, "max_points": 5,
                })

            # ---- Test 3: validate_pitch rejects 5 bad pitches (10 pts) ----
            bad_cases = [
                ("too_short", {**sample_valid, "hook": "Hi.", "problem": "Light.", "method": "Test.", "key_finding": "Bad.", "takeaway": "Bye.", "signposting": ["One.", "Two.", "Three."]}),
                ("informal_contractions", {**sample_valid, "key_finding": "LED lamps don't help and it's gonna hurt moths, however we can't ignore this."}),
                ("frenchisms", {**sample_valid, "takeaway": "To resume, we need more informations and evidences to make a research. Do you have any questions?"}),
                ("missing_connectors", {**sample_valid, "method": "Researchers carried out field experiments comparing lamps.", "key_finding": "Blue light disrupts moth reproduction and impairs nocturnal pollination."}),
                ("forbidden_space_p28", {**sample_valid, "title": "Space exploration mirrors (p.28)", "source": "Brochure page 28"}),
            ]
            caught = 0
            missed = []
            for label, bad_pitch in bad_cases:
                try:
                    r = val_fn(bad_pitch)
                except Exception as exc:
                    missed.append(f"{label} crashed ({type(exc).__name__})")
                    continue
                if isinstance(r, dict) and r.get("valid") is False and isinstance(r.get("errors"), list) and len(r["errors"]) > 0:
                    caught += 1
                else:
                    missed.append(label)

            earned = round(10 * caught / len(bad_cases))
            total_score += earned
            passed = (caught == len(bad_cases))
            tests.append({
                "name": "validator_rejects_bad_pitches",
                "passed": passed,
                "status": "OK" if passed else "KO",
                "message": (
                    f"validate_pitch() caught all {caught}/{len(bad_cases)} invalid pitch traps!"
                    if passed
                    else f"validate_pitch() caught {caught}/{len(bad_cases)} invalid pitches. Missed: {', '.join(missed)}."
                ),
                "expected": f"{len(bad_cases)}/{len(bad_cases)} rejected",
                "got": f"{caught}/{len(bad_cases)} rejected",
                "points": earned,
                "max_points": 10,
            })

    emit({
        "fatal": None,
        "all_not_impl": all_not_impl,
        "score": total_score,
        "tests": tests,
    })

if __name__ == "__main__":
    run(sys.argv[1])
"""

_RUNNERS: dict[str, str] = {
    "ex00": _EX00_RUNNER,
    "ex01": _EX01_RUNNER,
    "ex02": _EX02_RUNNER,
}


def _run_isolated(runner_code: str, target_file: str) -> tuple[dict[str, Any] | None, str, str]:
    """Run grading harness in an isolated python3 subprocess with timeout."""
    try:
        proc = subprocess.run(
            [sys.executable, "-c", runner_code, target_file],
            capture_output=True,
            text=True,
            timeout=SUBPROCESS_TIMEOUT_S,
            check=False,
        )
    except subprocess.TimeoutExpired:
        return None, "TIMEOUT", f"Execution exceeded {SUBPROCESS_TIMEOUT_S}s timeout."
    except Exception as exc:
        return None, "CRASH", f"Failed to launch subprocess: {exc}"

    payload = None
    for line in proc.stdout.splitlines():
        if line.startswith(RESULT_MARKER):
            raw = line[len(RESULT_MARKER):]
            try:
                payload = json.loads(raw)
            except json.JSONDecodeError as exc:
                return None, "CRASH", f"Invalid grader JSON output: {exc}\n{proc.stderr}"
            break

    if payload is None:
        trace = (proc.stderr or proc.stdout or "").strip()
        return None, "CRASH", trace or f"Subprocess exited with code {proc.returncode} without output."

    return payload, "", proc.stderr.strip()


def grade_exercise(project_root: str, ex_id: str) -> ExerciseGradeResult:
    """Grade a single exercise of rush00_anglais in an isolated subprocess."""
    start = time.monotonic()
    spec = _EXERCISE_BY_ID.get(ex_id)
    if spec is None:
        return ExerciseGradeResult(
            ex_id=ex_id,
            title="Unknown Exercise",
            status="CRASH",
            score=0,
            max_score=0,
            is_bonus=False,
            tests=[
                TestCaseResult(
                    name="lookup",
                    passed=False,
                    status="CRASH",
                    message=f"Unknown exercise id '{ex_id}' in {MODULE_ID}.",
                )
            ],
            duration_ms=int((time.monotonic() - start) * 1000),
        )

    rel_file = spec.files[0]
    target_path = os.path.join(project_root, MODULE_DIR, rel_file)
    if not os.path.isfile(target_path):
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status="MISSING_FILE",
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            tests=[
                TestCaseResult(
                    name="file_exists",
                    passed=False,
                    status="MISSING_FILE",
                    message=f"Expected file not found: {MODULE_DIR}/{rel_file}",
                    expected=rel_file,
                    got="missing",
                )
            ],
            duration_ms=int((time.monotonic() - start) * 1000),
        )

    payload, err_status, err_trace = _run_isolated(_RUNNERS[ex_id], target_path)
    duration_ms = int((time.monotonic() - start) * 1000)

    if payload is None:
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status=err_status,
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            tests=[
                TestCaseResult(
                    name="execution",
                    passed=False,
                    status=err_status,
                    message=err_trace[:500],
                )
            ],
            trace=err_trace,
            duration_ms=duration_ms,
        )

    fatal = payload.get("fatal")
    if fatal:
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status=fatal,
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            tests=[
                TestCaseResult(
                    name="load_module",
                    passed=False,
                    status=fatal,
                    message=payload.get("message", fatal),
                )
            ],
            trace=payload.get("trace", err_trace),
            duration_ms=duration_ms,
        )

    raw_tests = payload.get("tests", [])
    test_results = [
        TestCaseResult(
            name=t["name"],
            passed=bool(t["passed"]),
            status=t["status"],
            message=t.get("message", ""),
            expected=str(t.get("expected", "")),
            got=str(t.get("got", "")),
        )
        for t in raw_tests
    ]

    if payload.get("all_not_impl"):
        return ExerciseGradeResult(
            ex_id=spec.ex_id,
            title=spec.title,
            status="NOT_IMPLEMENTED",
            score=0,
            max_score=spec.points,
            is_bonus=spec.is_bonus,
            tests=test_results,
            trace=err_trace,
            duration_ms=duration_ms,
        )

    score = min(spec.points, max(0, int(payload.get("score", 0))))
    all_passed = bool(test_results) and all(t.passed for t in test_results)
    if all_passed:
        status = "OK"
        score = spec.points
    elif any(t.status == "CRASH" for t in test_results):
        status = "CRASH"
    else:
        status = "KO"

    return ExerciseGradeResult(
        ex_id=spec.ex_id,
        title=spec.title,
        status=status,
        score=score,
        max_score=spec.points,
        is_bonus=spec.is_bonus,
        tests=test_results,
        trace=err_trace,
        duration_ms=duration_ms,
    )


def get_module_spec() -> ModuleSpec:
    """Return the ModuleSpec for Rush 00 — Anglais Scientifique."""
    return ModuleSpec(
        module_id=MODULE_ID,
        ring=6,
        name="Rush 00 — Anglais Scientifique",
        course_ref="fac_cmtm/fiches-revision/anglais",
        language="Python 3 / Drills",
        directory=MODULE_DIR,
        xp=600,
        prerequisites=[],
        description=(
            "Bonus Rush grounded in L2 Scientific English (Peptides, Light Pollution, "
            "Phrasal Verbs, Passive Voice, Academic Connectors, IMRaD Abstracts, "
            "Trend Descriptions, and Oral Presentation Pitch Validation)."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
