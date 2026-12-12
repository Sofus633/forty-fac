"""Moulinette grader plugin for Rush 00 — Anglais Scientifique & Oral L2.

Grounded directly in:
- fac_cmtm/fiches-revision/rattrapage/src/ang.html
- fac_cmtm/fiches-revision/anglais/fiche.html
- Brochure L2 pp. 8-9, 21-25, 28-33 & Grille évaluation oral.pdf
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
        title="Course Vocabulary, Phrasal Verbs, Connectors & Grammar",
        files=["ex00/vocab_drill.py"],
        points=50,
        is_bonus=False,
        hints=[
            "Review ang.html (Peptides, Light Pollution, Phrasal Verbs p. 22, Grammaire en contexte) and fiche.html (Mots de liaison).",
            "Watch out for course traps: 'bring about' = cause (NOT bring out), 'since' = starting point vs 'for' = duration, 'during' + noun vs 'while' + clause.",
            "From Brochure L2 pp. 8-9 & 21/25: use 'still' (ongoing), 'already' (earlier than expected), 'yet' (negative/question up to now); 'despite'/'in spite of' + noun/-ing vs 'although'/'even though' + subject + verb.",
        ],
    ),
    ExerciseSpec(
        ex_id="ex01",
        title="Countable/Uncountable, Double Comparatives & Units 1-2 Comprehension",
        files=["ex01/grammar_comprehension.py"],
        points=50,
        is_bonus=False,
        hints=[
            "For classify_countability(), normalize with .strip().lower() and check the Brochure L2 p. 9 sets (uncountable: information, evidence, research, equipment, advice, progress, data, science, pressure, work; countable: study, experiment, trial, device, species, drug, rate, account, peptide, mirror); raise ValueError on empty or unknown nouns.",
            "For build_double_comparative(), handle irregulars (good->better, bad->worse, much/many->more, little->less, far->farther), short adjectives (-er, -e, CVC doubling like hot->hotter, -y->-ier), and long adjectives (more <adj>), formatted as 'The <comp1>, the <comp2>'.",
            "For units_comprehension(), check ang.html sections 2-4: Peptides (short-chain amino acids, Frances Kelsey, thalidomide) and Light Pollution (2.2%, 16 countries, LEDs worsen it -> false, Rjukan 6 months, passive voice BE + past participle).",
        ],
    ),
    ExerciseSpec(
        ex_id="ex02",
        title="L2 Zoom Oral Pitch Validator & Official /20 Rubric (Bonus)",
        files=["ex02/oral_pitch.py"],
        points=25,
        is_bonus=True,
        hints=[
            "Check fiche.html & Brochure L2 pp. 28-33: include greeting/hook, aim, structured body, conclusion, Q&A invitation, and at least 3 signposting sentences — and never pick a forbidden 'space' video from p. 28!",
            "Spoken contractions (I'm, we'll, it's, let's) ARE allowed and encouraged in the oral pitch; focus on rejecting uncountable-noun plural traps (informations, evidences, equipments, researches, advices), missing connectors/signposting, and word count outside 80-450.",
            "For score_oral_rubric(), enforce exact Grille evaluation oral.pdf bounds: presentation [0, 6], pronunciation [0, 3], proficiency [0, 9], interaction [0, 2]; raise ValueError if out of bounds and return total, max=20, passed (total >= 10.0), and breakdown.",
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

    # 1. Course vocabulary & phrasal verbs p. 22 (14 pts)
    vocab_expected = {
        "impairing": (
            {"hindering"},
            "From ang.html (Light Pollution): 'impairing' = 'hindering' (gêner).",
        ),
        "adversely": (
            {"detrimentally"},
            "From ang.html (Light Pollution): 'adversely' = 'detrimentally'.",
        ),
        "to_mitigate_the_impact": (
            {"to reduce the effects", "reduce the effects"},
            "From ang.html: 'to mitigate the impact' = 'to reduce the effects'.",
        ),
        "to_interfere_with": (
            {"to disrupt", "disrupt"},
            "From ang.html: 'to interfere with' = 'to disrupt'.",
        ),
        "bring_about": (
            {"cause", "to cause"},
            "Watch the ang.html p. 22 trap: 'bring about' = 'cause' (NOT 'bring out').",
        ),
        "carry_out": (
            {"perform", "to perform"},
            "From ang.html p. 22: 'carry out' = 'perform' (e.g. carry out human trials).",
        ),
        "come_up_with": (
            {"invent", "to invent"},
            "From ang.html p. 22 & fiche.html: 'come up with' = 'invent'.",
        ),
        "wipe_out": (
            {"eradicate", "to eradicate"},
            "From ang.html p. 22: 'wipe out' = 'eradicate'.",
        ),
        "run_out": (
            {"be depleted", "to be depleted"},
            "From ang.html p. 22: 'run out' = 'be depleted'.",
        ),
        "a_cautionary_tale": (
            {"a warning story", "warning story"},
            "From ang.html (Peptides/FDA): 'a cautionary tale' = 'a warning story'.",
        ),
    }

    # 2. Academic connectors & time prepositions (14 pts)
    conn_expected = {
        "contrast_concession": (
            {"however"},
            "Use 'however' for contrast/concession (fiche.html: Mots de liaison).",
        ),
        "addition": (
            {"moreover"},
            "Use 'moreover' to add a supporting argument (fiche.html: Mots de liaison).",
        ),
        "consequence": (
            {"therefore"},
            "Use 'therefore' to express a logical consequence (fiche.html: Mots de liaison).",
        ),
        "direct_comparison": (
            {"whereas"},
            "Use 'whereas' for direct comparison between two clauses (fiche.html).",
        ),
        "purpose_infinitive": (
            {"in order to", "so as to"},
            "Before an infinitive verb, use 'in order to' or 'so as to' (fiche.html: But).",
        ),
        "time_starting_point": (
            {"since"},
            "From ang.html: 'since' + starting point (since 2012), NOT 'for'.",
        ),
        "time_duration": (
            {"for"},
            "From ang.html: 'for' + duration (for three weeks), NOT 'since'.",
        ),
        "time_noun_period": (
            {"during"},
            "From ang.html: 'during' + noun (during the war), NOT 'while'.",
        ),
        "time_clause": (
            {"while"},
            "From ang.html: 'while' + subject + verb (while the video was playing).",
        ),
    }

    # 3. Grammar drills: passive voice & present perfect vs past simple (10 pts)
    gram_expected = {
        "passive_trials": (
            {"human trials were carried out", "human trials were carried out by researchers"},
            "Passive voice = BE (past simple: 'were') + past participle ('carried out').",
        ),
        "passive_drug": (
            {"the drug was not approved", "the drug was not approved by the fda"},
            "Passive voice = BE (past simple: 'was not') + past participle ('approved').",
        ),
        "tense_since_2012": (
            {"has increased"},
            "With 'since 2012' (past linked to present), use present perfect: 'has increased'.",
        ),
        "tense_in_2010": (
            {"commissioned"},
            "With a finished past date ('in 2010'), use past simple: 'commissioned'.",
        ),
    }

    # 4. Brochure L2 pp. 8-9 & 21/25: already/still/yet & despite/although (12 pts)
    asy_expected = {
        "ongoing_situation": (
            {"still"},
            "Brochure L2 p. 8: 'still' describes an ongoing action ('He is still waiting').",
        ),
        "earlier_than_expected": (
            {"already"},
            "Brochure L2 p. 8: 'already' signals something happened sooner than expected.",
        ),
        "not_up_to_now": (
            {"yet"},
            "Brochure L2 p. 8: 'yet' is used in negatives/questions for 'up to now'.",
        ),
        "contrast_plus_gerund": (
            {"despite", "in spite of"},
            "Brochure L2 p. 21/25: before '-ing' ('being promoted'), use 'despite' or 'in spite of'.",
        ),
        "contrast_plus_noun": (
            {"despite", "in spite of"},
            "Brochure L2 p. 9: before a noun phrase ('the promises'), use 'despite' or 'in spite of'.",
        ),
        "contrast_plus_clause": (
            {"although", "even though"},
            "Brochure L2 p. 21/25: before subject + verb ('he was...'), use 'although' or 'even though'.",
        ),
    }

    groups = [
        ("match_course_vocab", "Course Vocabulary & Phrasal Verbs", vocab_expected, 14, norm),
        ("pick_connectors", "Academic Connectors & Time Prepositions", conn_expected, 14, norm),
        ("grammar_drills", "Passive Voice & Tense Drills", gram_expected, 10, norm_sentence),
        (
            "already_still_yet_and_contrast",
            "Already/Still/Yet & Despite/Although",
            asy_expected,
            12,
            norm,
        ),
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
                suffix = "..." if len(todo_keys) > 4 else ""
                details.append(f"Still TODO: {', '.join(todo_keys[:4])}{suffix}.")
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
def norm(s):
    return re.sub(r"\s+", " ", str(s).strip().lower())

def norm_sentence(s):
    s = re.sub(r"\s+", " ", str(s).strip().lower())
    return s.rstrip(".!?")

def run(filepath):
    mod = load_student_module(filepath)
    tests = []
    total_score = 0
    all_not_impl = True

    # ---- Test 1: classify_countability (15 pts) ----
    count_fn = getattr(mod, "classify_countability", None)
    count_cases = [
        ("information", "uncountable"),
        ("Evidence", "uncountable"),
        ("  research  ", "uncountable"),
        ("equipment", "uncountable"),
        ("advice", "uncountable"),
        ("progress", "uncountable"),
        ("data", "uncountable"),
        ("science", "uncountable"),
        ("pressure", "uncountable"),
        ("work", "uncountable"),
        ("study", "countable"),
        ("Experiment", "countable"),
        ("trial", "countable"),
        ("device", "countable"),
        ("species", "countable"),
        ("drug", "countable"),
        ("rate", "countable"),
        ("account", "countable"),
        ("peptide", "countable"),
        ("mirror", "countable"),
    ]
    bad_nouns = ["", "   ", "unknown_word_xyz"]

    if count_fn is None or not callable(count_fn):
        all_not_impl = False
        tests.append({
            "name": "classify_countability",
            "passed": False,
            "status": "KO",
            "message": "Missing function classify_countability(noun).",
            "expected": "callable",
            "got": "missing",
            "points": 0,
            "max_points": 15,
        })
    else:
        not_impl_hit = False
        crashed = None
        correct = 0
        wrong = []
        total_checks = len(count_cases) + len(bad_nouns)

        for noun, exp in count_cases:
            try:
                got = count_fn(noun)
            except NotImplementedError:
                not_impl_hit = True
                break
            except Exception as exc:
                crashed = f"{type(exc).__name__}: {exc}"
                break
            if is_todo_value(got):
                not_impl_hit = True
                break
            if isinstance(got, str) and got.strip().lower() == exp:
                correct += 1
            else:
                wrong.append(f"'{noun.strip()}': expected '{exp}', got '{got}'")

        if not not_impl_hit and not crashed:
            for bad in bad_nouns:
                try:
                    res = count_fn(bad)
                    wrong.append(f"Expected ValueError for '{bad}', got '{res}'")
                except ValueError:
                    correct += 1
                except NotImplementedError:
                    not_impl_hit = True
                    break
                except Exception as exc:
                    wrong.append(f"Expected ValueError for '{bad}', got {type(exc).__name__}")

        if not_impl_hit:
            tests.append({
                "name": "classify_countability",
                "passed": False,
                "status": "NOT_IMPLEMENTED",
                "message": "classify_countability() is not implemented yet (TODO).",
                "expected": "'countable' or 'uncountable'",
                "got": "TODO/NotImplementedError",
                "points": 0,
                "max_points": 15,
            })
        elif crashed:
            all_not_impl = False
            tests.append({
                "name": "classify_countability",
                "passed": False,
                "status": "CRASH",
                "message": f"classify_countability() crashed: {crashed}",
                "expected": "'countable' or 'uncountable'",
                "got": crashed,
                "points": 0,
                "max_points": 15,
            })
        else:
            all_not_impl = False
            earned = round(15 * correct / total_checks)
            total_score += earned
            passed = (correct == total_checks)
            msg = (
                f"Countable/Uncountable (Brochure L2 p. 9): {correct}/{total_checks} passed!"
                if passed
                else f"Countability: {correct}/{total_checks} passed. Remember Brochure L2 p. 9 uncountables (information, evidence, research, equipment, advice, data...) and raise ValueError on empty/unknown nouns. "
                + " | ".join(wrong[:3])
            )
            tests.append({
                "name": "classify_countability",
                "passed": passed,
                "status": "OK" if passed else "KO",
                "message": msg,
                "expected": f"{total_checks}/{total_checks}",
                "got": f"{correct}/{total_checks}",
                "points": earned,
                "max_points": 15,
            })

    # ---- Test 2: build_double_comparative (15 pts) ----
    comp_fn = getattr(mod, "build_double_comparative", None)
    comp_cases = [
        ("bright", "harmful", {"the brighter, the more harmful"}),
        ("high", "intense", {"the higher, the more intense"}),
        ("dark", "efficient", {"the darker, the more efficient"}),
        ("long", "dangerous", {"the longer, the more dangerous"}),
        ("hot", "bad", {"the hotter, the worse"}),
        ("good", "safe", {"the better, the safer"}),
        ("much", "little", {"the more, the less"}),
        ("many", "easy", {"the more, the easier"}),
        ("Cheap", "  Common ", {"the cheaper, the more common"}),
    ]
    bad_pairs = [("", "bright"), ("bright", "   ")]

    if comp_fn is None or not callable(comp_fn):
        all_not_impl = False
        tests.append({
            "name": "build_double_comparative",
            "passed": False,
            "status": "KO",
            "message": "Missing function build_double_comparative(cause_adj, effect_adj).",
            "expected": "callable",
            "got": "missing",
            "points": 0,
            "max_points": 15,
        })
    else:
        not_impl_hit = False
        crashed = None
        correct = 0
        wrong = []
        total_checks = len(comp_cases) + len(bad_pairs)

        for a1, a2, accepted in comp_cases:
            try:
                got = comp_fn(a1, a2)
            except NotImplementedError:
                not_impl_hit = True
                break
            except Exception as exc:
                crashed = f"{type(exc).__name__}: {exc}"
                break
            if is_todo_value(got):
                not_impl_hit = True
                break
            if isinstance(got, str) and got.strip().startswith("The ") and norm_sentence(got) in accepted:
                correct += 1
            else:
                exp_disp = next(iter(accepted))
                wrong.append(f"({a1.strip()}, {a2.strip()}): expected '{exp_disp.capitalize()}', got '{got}'")

        if not not_impl_hit and not crashed:
            for a1, a2 in bad_pairs:
                try:
                    res = comp_fn(a1, a2)
                    wrong.append(f"Expected ValueError for ({a1!r}, {a2!r}), got {res!r}")
                except ValueError:
                    correct += 1
                except NotImplementedError:
                    not_impl_hit = True
                    break
                except Exception as exc:
                    wrong.append(f"Expected ValueError for empty input, got {type(exc).__name__}")

        if not_impl_hit:
            tests.append({
                "name": "build_double_comparative",
                "passed": False,
                "status": "NOT_IMPLEMENTED",
                "message": "build_double_comparative() is not implemented yet (TODO).",
                "expected": "'The <comp1>, the <comp2>'",
                "got": "TODO/NotImplementedError",
                "points": 0,
                "max_points": 15,
            })
        elif crashed:
            all_not_impl = False
            tests.append({
                "name": "build_double_comparative",
                "passed": False,
                "status": "CRASH",
                "message": f"build_double_comparative() crashed: {crashed}",
                "expected": "str",
                "got": crashed,
                "points": 0,
                "max_points": 15,
            })
        else:
            all_not_impl = False
            earned = round(15 * correct / total_checks)
            total_score += earned
            passed = (correct == total_checks)
            msg = (
                f"Double comparatives (Brochure L2 pp. 21/25): {correct}/{total_checks} passed!"
                if passed
                else f"Double comparatives: {correct}/{total_checks} passed. Format 'The <comp1>, the <comp2>' with short -er, long 'more <adj>', and irregulars. "
                + " | ".join(wrong[:3])
            )
            tests.append({
                "name": "build_double_comparative",
                "passed": passed,
                "status": "OK" if passed else "KO",
                "message": msg,
                "expected": f"{total_checks}/{total_checks}",
                "got": f"{correct}/{total_checks}",
                "points": earned,
                "max_points": 15,
            })

    # ---- Test 3: units_comprehension (20 pts) ----
    comp_dict_fn = getattr(mod, "units_comprehension", None)
    units_expected = {
        "peptides_definition": (
            {"short-chain amino acids", "short chain amino acids"},
            "From ang.html §2: peptides = 'short-chain amino acids'.",
        ),
        "fda_pharmacologist": (
            {"frances kelsey", "dr frances kelsey", "dr. frances kelsey"},
            "From ang.html §2: FDA pharmacologist 'Frances Kelsey' refused thalidomide.",
        ),
        "rejected_drug": (
            {"thalidomide"},
            "From ang.html §2: Frances Kelsey refused to approve 'thalidomide'.",
        ),
        "light_pollution_annual_growth": (
            {"2.2%", "2.2 %"},
            "From ang.html §3 ('The amount of brightness'): light pollution rose by '2.2%' per year (2012-2016).",
        ),
        "countries_with_decline": (
            {"16", "sixteen"},
            "From ang.html §3: light pollution decreased in '16' countries (e.g. Yemen and Syria).",
        ),
        "led_effect": (
            {"false"},
            "From ang.html Auto-test #4: 'false' — cheaper LEDs worsen light pollution instead of reducing it.",
        ),
        "rjukan_winter_months": (
            {"6", "six"},
            "From ang.html §3: winter in Rjukan lasts '6' months without direct sunlight.",
        ),
        "passive_led_moths": (
            {
                "circadian rhythms are disrupted",
                "circadian rhythms are disrupted by led streetlights",
            },
            "Passive voice (present simple): 'Circadian rhythms are disrupted (by LED streetlights).'",
        ),
    }

    if comp_dict_fn is None or not callable(comp_dict_fn):
        all_not_impl = False
        tests.append({
            "name": "units_comprehension",
            "passed": False,
            "status": "KO",
            "message": "Missing function units_comprehension().",
            "expected": "callable",
            "got": "missing",
            "points": 0,
            "max_points": 20,
        })
    else:
        try:
            got_dict = comp_dict_fn()
        except NotImplementedError:
            tests.append({
                "name": "units_comprehension",
                "passed": False,
                "status": "NOT_IMPLEMENTED",
                "message": "units_comprehension() raises NotImplementedError (TODO).",
                "expected": "completed dict",
                "got": "NotImplementedError",
                "points": 0,
                "max_points": 20,
            })
        except Exception as exc:
            all_not_impl = False
            tests.append({
                "name": "units_comprehension",
                "passed": False,
                "status": "CRASH",
                "message": f"units_comprehension() crashed: {type(exc).__name__}: {exc}",
                "expected": "dict[str, str]",
                "got": type(exc).__name__,
                "points": 0,
                "max_points": 20,
            })
        else:
            if not isinstance(got_dict, dict):
                all_not_impl = False
                tests.append({
                    "name": "units_comprehension",
                    "passed": False,
                    "status": "KO",
                    "message": "units_comprehension() must return a dict[str, str].",
                    "expected": "dict",
                    "got": type(got_dict).__name__,
                    "points": 0,
                    "max_points": 20,
                })
            elif is_todo_value(got_dict):
                tests.append({
                    "name": "units_comprehension",
                    "passed": False,
                    "status": "NOT_IMPLEMENTED",
                    "message": "units_comprehension(): all entries are still 'TODO'.",
                    "expected": "completed answers",
                    "got": "TODO",
                    "points": 0,
                    "max_points": 20,
                })
            else:
                all_not_impl = False
                correct = 0
                wrong_notes = []
                todo_keys = []
                for key, (accepted, explanation) in units_expected.items():
                    if key not in got_dict:
                        wrong_notes.append(f"Missing key '{key}'.")
                        continue
                    val = got_dict[key]
                    if is_todo_value(val):
                        todo_keys.append(key)
                        continue
                    norm_fn = norm_sentence if key == "passive_led_moths" else norm
                    if norm_fn(val) in accepted:
                        correct += 1
                    else:
                        wrong_notes.append(f"[{key}] got '{val}' -> {explanation}")

                earned = round(20 * correct / len(units_expected))
                total_score += earned
                passed = (correct == len(units_expected))
                if passed:
                    msg = f"Units 1-2 comprehension: {correct}/{len(units_expected)} correct!"
                    st = "OK"
                else:
                    details = []
                    if todo_keys:
                        details.append(f"Still TODO: {', '.join(todo_keys[:4])}.")
                    if wrong_notes:
                        details.extend(wrong_notes[:3])
                    msg = (
                        f"Units 1-2 comprehension: {correct}/{len(units_expected)} correct. "
                        + " ".join(details)
                    )
                    st = "KO"

                tests.append({
                    "name": "units_comprehension",
                    "passed": passed,
                    "status": st,
                    "message": msg,
                    "expected": f"{len(units_expected)}/{len(units_expected)}",
                    "got": f"{correct}/{len(units_expected)}",
                    "points": earned,
                    "max_points": 20,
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
REQUIRED_KEYS = (
    "title",
    "source",
    "hook",
    "problem",
    "method",
    "key_finding",
    "takeaway",
    "signposting",
)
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
UNCOUNTABLE_TRAPS = ("informations", "evidences", "equipments", "researches", "advices")

def ref_validate(pitch):
    errors = []
    if not isinstance(pitch, dict):
        return {"valid": False, "word_count": 0, "errors": ["Pitch must be a dict."]}
    for k in REQUIRED_KEYS:
        if k not in pitch:
            errors.append(f"Missing key '{k}'.")
        elif k == "signposting":
            if (
                not isinstance(pitch[k], list)
                or len(pitch[k]) < 3
                or any(not isinstance(x, str) or not x.strip() for x in pitch[k])
            ):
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
        errors.append(
            "Include at least 1 academic connector (however, moreover, therefore, whereas, in order to, so as to, so that)."
        )

    bad_uncount = [
        u for u in UNCOUNTABLE_TRAPS if re.search(r"\b" + re.escape(u) + r"\b", low)
    ]
    if bad_uncount:
        errors.append(
            f"Avoid uncountable-noun plural traps (Brochure L2 p. 9): {', '.join(bad_uncount)}."
        )

    meta_low = f"{pitch.get('title', '')} {pitch.get('source', '')}".lower()
    if ("p.28" in meta_low or "page 28" in meta_low) and "space" in meta_low:
        errors.append(
            "Forbidden topic: 'space' videos from brochure p. 28 are not allowed (0/20 in fiche.html)!"
        )

    return {"valid": len(errors) == 0, "word_count": wc, "errors": errors}

def run(filepath):
    mod = load_student_module(filepath)
    tests = []
    total_score = 0
    all_not_impl = True

    build_fn = getattr(mod, "build_oral_pitch", None)
    val_fn = getattr(mod, "validate_pitch", None)
    rubric_fn = getattr(mod, "score_oral_rubric", None)

    # ---- Test 1: build_oral_pitch() (8 pts) ----
    if build_fn is None or not callable(build_fn):
        all_not_impl = False
        tests.append({
            "name": "own_pitch_structure_and_quality",
            "passed": False,
            "status": "KO",
            "message": "Missing function build_oral_pitch().",
            "expected": "callable",
            "got": "missing",
            "points": 0,
            "max_points": 8,
        })
    else:
        try:
            student_pitch = build_fn()
        except NotImplementedError:
            tests.append({
                "name": "own_pitch_structure_and_quality",
                "passed": False,
                "status": "NOT_IMPLEMENTED",
                "message": "build_oral_pitch() is not implemented yet (TODO).",
                "expected": "pitch dict",
                "got": "NotImplementedError",
                "points": 0,
                "max_points": 8,
            })
        except Exception as exc:
            all_not_impl = False
            tests.append({
                "name": "own_pitch_structure_and_quality",
                "passed": False,
                "status": "CRASH",
                "message": f"build_oral_pitch() crashed: {type(exc).__name__}: {exc}",
                "expected": "pitch dict",
                "got": type(exc).__name__,
                "points": 0,
                "max_points": 8,
            })
        else:
            if is_todo_value(student_pitch):
                tests.append({
                    "name": "own_pitch_structure_and_quality",
                    "passed": False,
                    "status": "NOT_IMPLEMENTED",
                    "message": "build_oral_pitch() still contains only 'TODO' markers.",
                    "expected": "completed pitch dict",
                    "got": "TODO",
                    "points": 0,
                    "max_points": 8,
                })
            else:
                all_not_impl = False
                ref = ref_validate(student_pitch)
                if ref["valid"]:
                    total_score += 8
                    tests.append({
                        "name": "own_pitch_structure_and_quality",
                        "passed": True,
                        "status": "OK",
                        "message": f"Great oral pitch! ({ref['word_count']} words, valid signposting & connectors).",
                        "expected": "valid pitch",
                        "got": f"valid ({ref['word_count']} words)",
                        "points": 8,
                        "max_points": 8,
                    })
                else:
                    earned = max(0, 8 - 2 * len(ref["errors"]))
                    total_score += earned
                    tests.append({
                        "name": "own_pitch_structure_and_quality",
                        "passed": False,
                        "status": "KO",
                        "message": "Your oral pitch needs polish: " + " | ".join(ref["errors"][:3]),
                        "expected": "0 errors",
                        "got": f"{len(ref['errors'])} error(s)",
                        "points": earned,
                        "max_points": 8,
                    })

    # ---- Test 2 & 3: validate_pitch() (4 + 6 = 10 pts) ----
    # Note: deliberately includes spoken contractions (I'm, it's, let's, we'll)
    # from fiche.html §5 & Brochure L2 pp. 32-33!
    sample_valid = {
        "title": "Why LED Streetlights Are Decimating Moth Numbers",
        "source": "Nature Video",
        "hook": "Thank you for coming today. I'm going to talk about light pollution. Did you know that global sky brightness has increased by 2.2% every year since 2012?",
        "problem": "The aim of my presentation is to explain why cheaper LED streetlights paradoxically worsen nocturnal ecosystem disruption. The issue at stake here is biodiversity loss.",
        "method": "Researchers carried out controlled field experiments across dark rural meadows in order to compare traditional sodium lamps with modern white LEDs.",
        "key_finding": "It's true that LED lamps are cheaper to operate; however, their blue-rich spectrum severely disrupts moth reproduction and impairs nocturnal pollination.",
        "takeaway": "To sum up, the bottom line is that cities should adopt shielded warm-spectrum lighting. Thank you all for listening. Do you have any questions?",
        "signposting": [
            "First, I'm going to present the rise of artificial light pollution.",
            "Which brings us to the next point: let's turn our attention to circadian rhythms.",
            "Now we'll move on to practical solutions that mitigate the impact.",
        ],
    }

    if val_fn is None or not callable(val_fn):
        all_not_impl = False
        tests.append({
            "name": "validator_accepts_valid_pitch",
            "passed": False,
            "status": "KO",
            "message": "Missing function validate_pitch(pitch).",
            "expected": "callable",
            "got": "missing",
            "points": 0,
            "max_points": 4,
        })
        tests.append({
            "name": "validator_rejects_bad_pitches",
            "passed": False,
            "status": "KO",
            "message": "Missing function validate_pitch(pitch).",
            "expected": "callable",
            "got": "missing",
            "points": 0,
            "max_points": 6,
        })
    else:
        try:
            res_valid = val_fn(sample_valid)
        except NotImplementedError:
            tests.append({
                "name": "validator_accepts_valid_pitch",
                "passed": False,
                "status": "NOT_IMPLEMENTED",
                "message": "validate_pitch() is not implemented yet (TODO).",
                "expected": "dict",
                "got": "NotImplementedError",
                "points": 0,
                "max_points": 4,
            })
            tests.append({
                "name": "validator_rejects_bad_pitches",
                "passed": False,
                "status": "NOT_IMPLEMENTED",
                "message": "validate_pitch() is not implemented yet (TODO).",
                "expected": "dict",
                "got": "NotImplementedError",
                "points": 0,
                "max_points": 6,
            })
        except Exception as exc:
            all_not_impl = False
            tests.append({
                "name": "validator_accepts_valid_pitch",
                "passed": False,
                "status": "CRASH",
                "message": f"validate_pitch() crashed: {type(exc).__name__}: {exc}",
                "expected": "dict",
                "got": type(exc).__name__,
                "points": 0,
                "max_points": 4,
            })
            tests.append({
                "name": "validator_rejects_bad_pitches",
                "passed": False,
                "status": "CRASH",
                "message": f"validate_pitch() crashed: {type(exc).__name__}: {exc}",
                "expected": "dict",
                "got": type(exc).__name__,
                "points": 0,
                "max_points": 6,
            })
        else:
            all_not_impl = False
            ok_shape = (
                isinstance(res_valid, dict)
                and res_valid.get("valid") is True
                and isinstance(res_valid.get("word_count"), int)
                and 100 <= res_valid["word_count"] <= 220
                and isinstance(res_valid.get("errors"), list)
                and len(res_valid["errors"]) == 0
            )
            if ok_shape:
                total_score += 4
                tests.append({
                    "name": "validator_accepts_valid_pitch",
                    "passed": True,
                    "status": "OK",
                    "message": "validate_pitch() accepted a compliant oral pitch (including spoken contractions like I'm/we'll/let's).",
                    "expected": "valid=True, errors=[]",
                    "got": str(res_valid),
                    "points": 4,
                    "max_points": 4,
                })
            else:
                tests.append({
                    "name": "validator_accepts_valid_pitch",
                    "passed": False,
                    "status": "KO",
                    "message": (
                        "validate_pitch() must accept a valid oral pitch (remember: spoken contractions "
                        "like I'm, we'll, it's, let's ARE allowed in fiche.html!). "
                        f"Got: {res_valid}"
                    ),
                    "expected": "valid=True, errors=[]",
                    "got": str(res_valid),
                    "points": 0,
                    "max_points": 4,
                })

            bad_cases = [
                (
                    "too_short",
                    {
                        **sample_valid,
                        "hook": "Hi.",
                        "problem": "Light.",
                        "method": "Test.",
                        "key_finding": "Bad.",
                        "takeaway": "Bye.",
                        "signposting": ["One.", "Two.", "Three."],
                    },
                ),
                (
                    "uncountable_traps",
                    {
                        **sample_valid,
                        "takeaway": "To sum up, we need more informations, evidences, and researches before buying equipments. Do you have any questions?",
                    },
                ),
                (
                    "missing_connectors",
                    {
                        **sample_valid,
                        "method": "Researchers carried out field experiments comparing lamps across dark meadows.",
                        "key_finding": "Blue light disrupts moth reproduction and impairs nocturnal pollination.",
                    },
                ),
                (
                    "missing_signposting",
                    {
                        **sample_valid,
                        "hook": "Hello everyone, today I talk about light pollution in cities around the world.",
                        "problem": "This presentation explains why cheaper LED streetlights worsen nocturnal ecosystem disruption.",
                        "takeaway": "Cities should adopt shielded warm-spectrum lighting at night to protect wildlife.",
                        "signposting": [
                            "Part one covers artificial light pollution.",
                            "Part two covers circadian rhythms.",
                            "Part three covers practical solutions.",
                        ],
                    },
                ),
                (
                    "forbidden_space_p28",
                    {
                        **sample_valid,
                        "title": "Space exploration mirrors (p.28)",
                        "source": "Brochure page 28",
                    },
                ),
            ]
            caught = 0
            missed = []
            for label, bad_pitch in bad_cases:
                try:
                    r = val_fn(bad_pitch)
                except Exception as exc:
                    missed.append(f"{label} crashed ({type(exc).__name__})")
                    continue
                if (
                    isinstance(r, dict)
                    and r.get("valid") is False
                    and isinstance(r.get("errors"), list)
                    and len(r["errors"]) > 0
                ):
                    caught += 1
                else:
                    missed.append(label)

            earned = round(6 * caught / len(bad_cases))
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
                "max_points": 6,
            })

    # ---- Test 4: score_oral_rubric() (7 pts) ----
    if rubric_fn is None or not callable(rubric_fn):
        all_not_impl = False
        tests.append({
            "name": "score_oral_rubric",
            "passed": False,
            "status": "KO",
            "message": "Missing function score_oral_rubric(presentation, pronunciation, proficiency, interaction).",
            "expected": "callable",
            "got": "missing",
            "points": 0,
            "max_points": 7,
        })
    else:
        valid_rubric_cases = [
            ((5.0, 2.5, 7.5, 1.5), 16.5, True),
            ((3.0, 1.5, 4.5, 1.0), 10.0, True),
            ((2.5, 1.0, 4.0, 1.0), 8.5, False),
            ((6, 3, 9, 2), 20.0, True),
            ((0, 0, 0, 0), 0.0, False),
        ]
        invalid_rubric_cases = [
            (-0.5, 2.0, 5.0, 1.0),
            (6.5, 2.0, 5.0, 1.0),
            (4.0, 3.5, 5.0, 1.0),
            (4.0, 2.0, 9.5, 1.0),
            (4.0, 2.0, 5.0, 2.5),
            (4.0, -1.0, 5.0, 1.0),
        ]
        not_impl_hit = False
        crashed = None
        correct = 0
        wrong = []
        total_checks = len(valid_rubric_cases) + len(invalid_rubric_cases)

        for args, exp_total, exp_passed in valid_rubric_cases:
            try:
                got = rubric_fn(*args)
            except NotImplementedError:
                not_impl_hit = True
                break
            except Exception as exc:
                crashed = f"{type(exc).__name__}: {exc}"
                break
            if is_todo_value(got):
                not_impl_hit = True
                break
            bd = got.get("breakdown") if isinstance(got, dict) else None
            ok = (
                isinstance(got, dict)
                and got.get("max") == 20
                and got.get("passed") is exp_passed
                and isinstance(got.get("total"), (int, float))
                and abs(float(got["total"]) - exp_total) < 1e-6
                and isinstance(bd, dict)
                and abs(float(bd.get("presentation", -1)) - float(args[0])) < 1e-6
                and abs(float(bd.get("pronunciation", -1)) - float(args[1])) < 1e-6
                and abs(float(bd.get("proficiency", -1)) - float(args[2])) < 1e-6
                and abs(float(bd.get("interaction", -1)) - float(args[3])) < 1e-6
            )
            if ok:
                correct += 1
            else:
                wrong.append(f"args {args}: expected total={exp_total}, passed={exp_passed}; got {got}")

        if not not_impl_hit and not crashed:
            for args in invalid_rubric_cases:
                try:
                    res = rubric_fn(*args)
                    wrong.append(f"Expected ValueError for out-of-bounds {args}, got {res}")
                except ValueError:
                    correct += 1
                except NotImplementedError:
                    not_impl_hit = True
                    break
                except Exception as exc:
                    wrong.append(f"Expected ValueError for {args}, got {type(exc).__name__}")

        if not_impl_hit:
            tests.append({
                "name": "score_oral_rubric",
                "passed": False,
                "status": "NOT_IMPLEMENTED",
                "message": "score_oral_rubric() is not implemented yet (TODO).",
                "expected": "rubric dict",
                "got": "TODO/NotImplementedError",
                "points": 0,
                "max_points": 7,
            })
        elif crashed:
            all_not_impl = False
            tests.append({
                "name": "score_oral_rubric",
                "passed": False,
                "status": "CRASH",
                "message": f"score_oral_rubric() crashed: {crashed}",
                "expected": "rubric dict",
                "got": crashed,
                "points": 0,
                "max_points": 7,
            })
        else:
            all_not_impl = False
            earned = round(7 * correct / total_checks)
            total_score += earned
            passed = (correct == total_checks)
            msg = (
                f"Official /20 oral rubric (Grille evaluation oral.pdf): {correct}/{total_checks} passed!"
                if passed
                else f"Oral rubric: {correct}/{total_checks} passed. Bounds: presentation [0,6], pronunciation [0,3], proficiency [0,9], interaction [0,2]. "
                + " | ".join(wrong[:2])
            )
            tests.append({
                "name": "score_oral_rubric",
                "passed": passed,
                "status": "OK" if passed else "KO",
                "message": msg,
                "expected": f"{total_checks}/{total_checks}",
                "got": f"{correct}/{total_checks}",
                "points": earned,
                "max_points": 7,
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
            "Bonus Rush grounded in L2 Scientific English (Peptides & FDA, Light Pollution, "
            "Phrasal Verbs p. 22, Passive Voice, Connectors, Already/Still/Yet & Despite/Although, "
            "Countable/Uncountable Nouns, Double Comparatives, and L2 Zoom Oral Pitch & /20 Rubric)."
        ),
        exercises=EXERCISES,
        grade_exercise=grade_exercise,
    )
