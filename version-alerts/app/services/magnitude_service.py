
import re


HIGH_IMPACT_PATTERNS = [
    r"\bthird[- ]party\b",
    r"\bpartners?\b",
    r"\bsell\b",
    r"\bshare\b",
    r"\bsensitive data\b",
    r"\bbiometric\b",
    r"\blocation\b"
]

MODERATE_IMPACT_PATTERNS = [
    r"\b90 days\b",
    r"\b120 days\b",
    r"\b180 days\b",
    r"\b365 days\b",
    r"\badditional data\b",
    r"\bcollect more\b"
]


def calculate_magnitude(old_text: str, new_text: str) -> dict:
    if not isinstance(old_text, str) or not isinstance(new_text, str):
        raise TypeError("Both texts must be strings")

    if not old_text.strip() or not new_text.strip():
        raise ValueError("Both texts must be non-empty")

    old_text = old_text.lower()
    new_text = new_text.lower()

    high_matches = [
        p for p in HIGH_IMPACT_PATTERNS
        if re.search(p, new_text) and not re.search(p, old_text)
    ]

    moderate_matches = [
        p for p in MODERATE_IMPACT_PATTERNS
        if re.search(p, new_text) and not re.search(p, old_text)
    ]

    if high_matches:
        magnitude = 1.0
        level = "very_high"
    elif moderate_matches:
        magnitude = 0.75
        level = "high"
    else:
        magnitude = 0.25
        level = "low"

    return {
        "magnitude_score": magnitude,
        "impact_level": level,
        "high_impact_matches": high_matches,
        "moderate_impact_matches": moderate_matches
    }
