"""
app/scoring/relevance_scorer.py

Implements the EXACT profile-conditioned relevance score from the research paper.

─────────────────────────────────────────────────────────────────────────────
RESEARCH FORMULA  (Equation 1)
─────────────────────────────────────────────────────────────────────────────

    R(c, u) = S(c) × [λ × max(0, cos(e_c, e_u)) + (1-λ) × L(c, j_u, b_u)]

Where:
    R(c, u)          = Personalised relevance score of clause c for user u.
    S(c)             = Severity prior of the clause category (∈ [0, 1]).
    λ (lambda)       = Mixing weight balancing semantic and legal relevance (∈ [0, 1]).
    cos(e_c, e_u)    = Cosine similarity between clause and user-profile embeddings.
    max(0, ...)      = Clip negative cosine similarity to 0.
    L(c, j_u, b_u)  = Legal weight based on clause category, jurisdiction,
                       and user age-band (∈ [0, 1]).

─────────────────────────────────────────────────────────────────────────────
TWO CONDITIONS
─────────────────────────────────────────────────────────────────────────────

Condition 1 – Legal mapping applies:
    R = S × [λ × max(0, cosine_sim) + (1-λ) × L]

Condition 2 – No applicable legal mapping:
    R = S × max(0, cosine_sim)

─────────────────────────────────────────────────────────────────────────────
PARAMETER CONSTRAINTS
─────────────────────────────────────────────────────────────────────────────
  • S ∈ [0, 1]
  • L ∈ [0, 1]  (or None → Condition 2)
  • λ ∈ [0, 1]
  • Output R ∈ [0, 1]  when all inputs are valid

─────────────────────────────────────────────────────────────────────────────
NOTE ON λ
─────────────────────────────────────────────────────────────────────────────
  λ = 0.5 is the initial illustrative configuration from the research paper.
  It is NOT an experimentally optimised value.  It can be tuned using
  persona-annotated development data (e.g., by maximising nDCG@k).
─────────────────────────────────────────────────────────────────────────────
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

from app.scoring.scoring_config import DEFAULT_LAMBDA, get_risk_level
from app.utils.logger import logger
from app.utils.validators import validate_lambda, validate_severity


@dataclass
class RelevanceResult:
    """
    Full scoring breakdown for a single clause × user-profile pair.

    All intermediate values are preserved for explainability and audit.
    """

    clause_id: int
    category: str
    severity: float              # S(c)
    cosine_similarity: float     # raw cos(e_c, e_u) ∈ [-1, 1]
    cosine_clipped: float        # max(0, cosine_similarity)
    legal_weight: Optional[float]  # L(c, j_u, b_u) or None
    lambda_: float               # λ
    relevance_score: float       # R(c, u) ∈ [0, 1]
    formula_condition: str       # "with_legal_weight" | "no_legal_weight"
    risk_level: str = field(init=False)

    def __post_init__(self) -> None:
        self.risk_level = get_risk_level(self.relevance_score)


def compute_relevance(
    clause_id: int,
    category: str,
    severity: float,
    cosine_sim: float,
    legal_weight: Optional[float],
    lambda_: float = DEFAULT_LAMBDA,
) -> RelevanceResult:
    """
    Apply the research formula to compute R(c, u).

    Args:
        clause_id:    Unique clause identifier.
        category:     Clause category name.
        severity:     S(c) ∈ [0, 1].
        cosine_sim:   raw cosine similarity between clause and profile embeddings.
        legal_weight: L(c, j_u, b_u) ∈ [0, 1], or None if no mapping applies.
        lambda_:      Mixing weight λ ∈ [0, 1].

    Returns:
        RelevanceResult with the full scoring breakdown.

    Raises:
        ValueError: On invalid input values.
    """
    # ----- Validate inputs ---------------------------------------------------
    severity = validate_severity(severity)
    lambda_ = validate_lambda(lambda_)
    if legal_weight is not None:
        if not (0.0 <= legal_weight <= 1.0):
            raise ValueError(
                f"Legal weight must be in [0,1], got {legal_weight}."
            )

    cosine_clipped = max(0.0, cosine_sim)

    # ----- Apply formula -----------------------------------------------------
    if legal_weight is not None:
        # Condition 1: legal mapping available
        # R = S × [λ × max(0, cos) + (1-λ) × L]
        inner = lambda_ * cosine_clipped + (1.0 - lambda_) * legal_weight
        score = severity * inner
        condition = "with_legal_weight"
        logger.debug(
            f"clause_id={clause_id} | Cond1 | "
            f"S={severity:.3f} λ={lambda_:.2f} cos_clip={cosine_clipped:.4f} "
            f"L={legal_weight:.4f} → R={score:.4f}"
        )
    else:
        # Condition 2: no applicable legal mapping
        # R = S × max(0, cos)
        score = severity * cosine_clipped
        condition = "no_legal_weight"
        logger.debug(
            f"clause_id={clause_id} | Cond2 | "
            f"S={severity:.3f} cos_clip={cosine_clipped:.4f} → R={score:.4f}"
        )

    # Safety clamp (should always be in [0,1] with valid inputs)
    score = max(0.0, min(1.0, score))

    return RelevanceResult(
        clause_id=clause_id,
        category=category,
        severity=severity,
        cosine_similarity=cosine_sim,
        cosine_clipped=cosine_clipped,
        legal_weight=legal_weight,
        lambda_=lambda_,
        relevance_score=round(score, 6),
        formula_condition=condition,
    )
