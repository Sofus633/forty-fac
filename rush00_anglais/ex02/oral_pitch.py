"""Rush 00 — Exercise 02 (BONUS): Oral Presentation Pitch Validator.

Ground your oral presentation outline in the L2 English Oral guide (fiche.html,
Brochure L2 pp. 28-33). See ../subject.md for all required keys and rules.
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

    Returns:
        {
            "valid": bool,
            "word_count": int,
            "errors": list[str],
        }
    """
    raise NotImplementedError("TODO")
