"""
app/scoring/severity_handler.py

Retrieves severity priors S(c) for clause categories and validates inputs.

IMPORTANT:
  Severity is a prior reflecting how inherently risky a clause category is,
  independent of the user. It is a component of the relevance formula but is
  NOT the same as the personalised relevance score R(c,u).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.scoring.scoring_config import SEVERITY_PRIORS, DEFAULT_SEVERITY
from app.utils.logger import logger


@dataclass
class SeverityResult:
    """Structured result from severity lookup."""
    category: str
    severity: float
    is_known_category: bool


def get_severity(category: str, override: Optional[float] = None) -> SeverityResult:
    """
    Retrieve the severity prior for a clause category.

    Args:
        category: Clause category name (e.g. "Data Collection").
        override: If provided, use this value instead of the lookup table.
                  Must be in [0, 1].

    Returns:
        SeverityResult with the resolved severity value.

    Raises:
        ValueError: If override is out of [0, 1].
    """
    if override is not None:
        if not (0.0 <= override <= 1.0):
            raise ValueError(f"Severity override must be in [0,1], got {override}.")
        return SeverityResult(
            category=category,
            severity=round(float(override), 6),
            is_known_category=category in SEVERITY_PRIORS,
        )

    is_known = category in SEVERITY_PRIORS
    severity = SEVERITY_PRIORS.get(category, DEFAULT_SEVERITY)

    if not is_known:
        logger.warning(
            f"Unknown clause category '{category}'. "
            f"Using default severity {DEFAULT_SEVERITY}."
        )

    return SeverityResult(
        category=category,
        severity=round(float(severity), 6),
        is_known_category=is_known,
    )


def validate_severity_value(value: float) -> float:
    """Validate a severity value is in [0, 1]."""
    if not (0.0 <= value <= 1.0):
        raise ValueError(f"Severity must be in [0,1], got {value}.")
    return value
