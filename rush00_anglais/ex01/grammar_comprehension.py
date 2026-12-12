"""Rush 00 — Exercise 01: Countable/Uncountable, Double Comparatives & Units 1-2.

Implement the three functions below according to ../subject.md
(Brochure L2 pp. 8-9 & 21/25, ang.html sections 1-4).
"""


def classify_countability(noun: str) -> str:
    """Classify a Brochure L2 p. 9 scientific noun as "countable" or "uncountable".

    Case-insensitive. Raises ValueError on empty or unknown nouns.

    In-scope nouns:
        Uncountable: information, evidence, research, equipment, advice,
                     progress, data, science, pressure, work
        Countable:   study, experiment, trial, device, species,
                     drug, rate, account, peptide, mirror
    """
    raise NotImplementedError("TODO")


def build_double_comparative(cause_adj: str, effect_adj: str) -> str:
    """Build a Brochure L2 double comparative: "The <comp1>, the <comp2>".

    Handles short adjectives (-er, e.g. bright -> brighter, hot -> hotter,
    easy -> easier, safe -> safer), long adjectives (more <adj>, e.g.
    intense -> more intense, harmful -> more harmful), and irregulars
    (good -> better, bad -> worse, much/many -> more, little -> less,
    far -> farther).

    Raises ValueError if either adjective is empty.
    """
    raise NotImplementedError("TODO")


def units_comprehension() -> dict[str, str]:
    """Answer structured comprehension and passive-voice items from Units 1-2
    (Peptides & FDA regulation; Light Pollution, Rjukan & Reflect Orbital).
    See ../subject.md for each key's exact question and expected format.
    """
    return {
        "peptides_definition": "TODO",
        "fda_pharmacologist": "TODO",
        "rejected_drug": "TODO",
        "light_pollution_annual_growth": "TODO",
        "countries_with_decline": "TODO",
        "led_effect": "TODO",
        "rjukan_winter_months": "TODO",
        "passive_led_moths": "TODO",
    }
