
import re


RISK_INCREASE_PATTERNS = [
    r"\bshare\b",
    r"\bthird[- ]party\b",
    r"\bpartners?\b",
    r"\blocation\b",
    r"\bcollect more\b",
    r"\badditional data\b",
    r"\bretain(?:ed)?\b",
    r"\blonger period\b",
    r"\b30 days to 90 days\b",
    r"\b90 days\b",
    r"\b120 days\b",
    r"\b365 days\b",
]

RISK_REDUCTION_PATTERNS = [
    r"\bdelete\b",
    r"\bremove\b",
    r"\breduce\b",
    r"\bless data\b",
    r"\bshorter period\b",
    r"\bopt out\b",
    r"\bno longer share\b",
]


def assess_change_direction(old_text: str, new_text: str) -> dict:
    if not isinstance(old_text, str) or not isinstance(new_text, str):
        raise TypeError("Both texts must be strings")

    if not old_text.strip() or not new_text.strip():
        raise ValueError("Both texts must be non-empty")

    old_normalized = old_text.lower()
    new_normalized = new_text.lower()

    increase_matches = [
        pattern for pattern in RISK_INCREASE_PATTERNS
        if re.search(pattern, new_normalized)
        and not re.search(pattern, old_normalized)
    ]

    reduction_matches = [
        pattern for pattern in RISK_REDUCTION_PATTERNS
        if re.search(pattern, new_normalized)
        and not re.search(pattern, old_normalized)
    ]

    if increase_matches and not reduction_matches:
        direction = 1.0
        explanation = "Potential privacy risk increase detected."

    elif reduction_matches and not increase_matches:
        direction = 0.0
        explanation = "Potential privacy risk reduction detected."

    else:
        direction = 0.5
        explanation = "Change is unclear or mixed and requires human review."

    return {
        "direction_score": direction,
        "risk_increase_matches": increase_matches,
        "risk_reduction_matches": reduction_matches,
        "explanation": explanation,
        "human_review_required": direction == 0.5
    }
