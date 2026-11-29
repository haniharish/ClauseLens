"""
app/legal_mapping/legal_weights.py

Combines jurisdiction and age mappings into a single legal weight
L(c, j_u, b_u) used in the research relevance formula.

Formula context:
    R(c,u) = S(c) × [λ × max(0, cos(e_c,e_u)) + (1-λ) × L(c,j_u,b_u)]

L(c, j_u, b_u) is calculated as:
    base  = get_jurisdiction_weight(j_u, category)   # or None
    mult  = get_age_multiplier(b_u, category)
    L     = min(1.0, base × mult)                     # clamped to [0,1]

If base is None → no applicable mapping → L is None → formula
uses the no-mapping condition: R = S × max(0, cos(e_c,e_u)).
"""

from __future__ import annotations

from typing import Optional

from app.legal_mapping.jurisdiction_mapping import get_jurisdiction_weight
from app.legal_mapping.age_mapping import get_age_multiplier
from app.utils.logger import logger


def compute_legal_weight(
    clause_category: str,
    jurisdiction: str,
    age_group: str,
) -> Optional[float]:
    """
    Compute the combined legal weight L(c, j_u, b_u).

    Args:
        clause_category: Clause category name (e.g. "Data Sharing with Third Parties").
        jurisdiction:    User's jurisdiction (e.g. "India").
        age_group:       User's age-band (e.g. "18-64").

    Returns:
        Float in [0, 1] when a mapping exists, or None when no mapping applies.
        A None return means the formula's no-mapping condition should be used.

    DISCLAIMER: These weights are illustrative and are not legal judgments.
    """
    base = get_jurisdiction_weight(jurisdiction, clause_category)

    if base is None:
        logger.debug(
            f"No jurisdiction mapping for ({jurisdiction}, {clause_category}). "
            "Legal weight = None → no-mapping formula condition."
        )
        return None

    mult = get_age_multiplier(age_group, clause_category)
    legal_weight = min(1.0, base * mult)
    logger.debug(
        f"L({clause_category}, {jurisdiction}, {age_group}) "
        f"= min(1.0, {base} × {mult}) = {legal_weight:.4f}"
    )
    return legal_weight
