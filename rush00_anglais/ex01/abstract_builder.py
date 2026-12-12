"""Rush 00 — Exercise 01: Scientific Abstract & Data Description Analyzer.

Implement the three functions below according to ../subject.md.
"""


def classify_imrad(sentence: str) -> str:
    """Classify a scientific abstract sentence into one of the 5 IMRaD sections:
    "Background", "Objective", "Methodology", "Results", or "Conclusion".
    """
    raise NotImplementedError("TODO")


def analyze_trend(values: list[float]) -> dict[str, str]:
    """Analyze a numeric series (len >= 2) and return:
        {"direction": <increase|decrease|fluctuate|plateau>,
         "intensity": <gradual|sharp|moderate|steady>}

    Raises ValueError if len(values) < 2.
    """
    raise NotImplementedError("TODO")


def describe_trend(metric: str, values: list[float], start_year: int, end_year: int) -> str:
    """Format a grammatical scientific English sentence describing the trend
    of `metric` across `values` between `start_year` and `end_year`.
    """
    raise NotImplementedError("TODO")
