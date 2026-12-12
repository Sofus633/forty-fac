"""Rush 00 — Exercise 02 (BONUS): L2 Zoom Oral Pitch Validator & /20 Rubric.

Ground your oral presentation outline in the L2 English Oral guide (fiche.html,
Brochure L2 pp. 28-33, Grille evaluation oral.pdf).
See ../subject.md for all required keys, validation rules, and rubric bounds.
"""


def build_oral_pitch() -> dict[str, object]:
    """Return your structured scientific oral presentation outline.

    Required keys:
        - "title": str
        - "source": str
        - "hook": str
        - "problem": str
        - "method": str
        - "key_finding": str
        - "takeaway": str
        - "signposting": list[str] (at least 3 signposting sentences)
    """
    return {
        "title": "TODO",
        "source": "TODO",
        "hook": "TODO",
        "problem": "TODO",
        "method": "TODO",
        "key_finding": "TODO",
        "takeaway": "TODO",
        "signposting": ["TODO"],
    }


def validate_pitch(pitch: dict[str, object]) -> dict[str, object]:
    """Validate an oral presentation pitch dictionary.

    Natural spoken contractions (I'm, we'll, it's, let's...) are ALLOWED,
    as explicitly used in fiche.html and Brochure L2 pp. 32-33.

    Returns:
        {
            "valid": bool,
            "word_count": int,
            "errors": list[str],
        }
    """
    raise NotImplementedError("TODO")


def score_oral_rubric(
    presentation: float,
    pronunciation: float,
    proficiency: float,
    interaction: float,
) -> dict[str, object]:
    """Compute the official L2 Zoom oral score from Grille evaluation oral.pdf.

    Bounds:
        - presentation:  [0, 6]
        - pronunciation: [0, 3]
        - proficiency:   [0, 9]
        - interaction:   [0, 2]

    Raises ValueError if any score is out of bounds.

    Returns:
        {
            "total": float,
            "max": 20,
            "passed": bool,
            "breakdown": {
                "presentation": float,
                "pronunciation": float,
                "proficiency": float,
                "interaction": float,
            },
        }
    """
    raise NotImplementedError("TODO")
