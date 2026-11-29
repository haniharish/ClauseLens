"""
app/legal_mapping/age_mapping.py

Age-band-based legal weight adjustments.

Certain clause categories carry heightened relevance depending on the
user's age group – for example, "Children and Age" clauses are
critically relevant to users under 13 or parents of minors, and to
operators under COPPA (USA) or DPDPA (India).

DISCLAIMER: These are illustrative research weights.
They do not constitute legal advice.
"""

from __future__ import annotations

from typing import Dict, Optional, Tuple

# Age-band × Clause-Category multiplier table.
# Multiplied onto the base jurisdiction weight to produce L(c, j_u, b_u).
# A value of 1.0 means no age-specific adjustment.
# Values > 1.0 (capped at 1.0 downstream) increase relevance.

AGE_MULTIPLIERS: Dict[Tuple[str, str], float] = {

    # Children's clauses are critically important for under-13 users
    ("under_13", "Children and Age"):                  1.5,
    ("under_13", "Data Collection"):                   1.3,
    ("under_13", "Data Sharing with Third Parties"):   1.3,
    ("under_13", "Data Retention"):                    1.2,
    ("under_13", "Account Termination"):               1.1,
    ("under_13", "Liability Limitation"):               1.0,

    # Teenagers
    ("13-17", "Children and Age"):                     1.3,
    ("13-17", "Data Collection"):                      1.1,
    ("13-17", "Data Sharing with Third Parties"):      1.1,
    ("13-17", "Account Termination"):                  1.0,

    # Adults – baseline (no uplift)
    ("18-64", "Children and Age"):                     1.0,
    ("18-64", "Data Collection"):                      1.0,

    # Seniors – financial and auto-renewal clauses are more salient
    ("65+", "Auto-renewal and Fees"):                  1.3,
    ("65+", "Arbitration and Jurisdiction"):            1.2,
    ("65+", "Liability Limitation"):                    1.2,
    ("65+", "Account Termination"):                    1.1,
}


def get_age_multiplier(age_group: str, clause_category: str) -> float:
    """
    Return the age-band multiplier for a clause category.

    Args:
        age_group:       Validated age-group bucket.
        clause_category: Clause category name.

    Returns:
        Multiplier (default 1.0 if no specific mapping exists).
    """
    return AGE_MULTIPLIERS.get((age_group, clause_category), 1.0)
