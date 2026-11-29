"""
app/ranking/clause_ranker.py

Sorts clauses by their personalised relevance scores.

After all R(c,u) values have been computed by the relevance scorer,
this module:
  - Sorts in descending order of relevance_score.
  - Supports top-k selection.
  - Supports category-based filtering.
  - Preserves all original clause metadata.
  - Returns a stable, reproducible ranking (ties broken by clause_id).
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional

from app.scoring.relevance_scorer import RelevanceResult
from app.utils.logger import logger


@dataclass
class RankedClause:
    """
    A clause with its assigned rank and full scoring metadata.
    """
    rank: int
    clause_id: int
    category: str
    severity: float
    semantic_similarity: float       # raw cos(e_c, e_u)
    legal_weight: Optional[float]
    relevance_score: float
    risk_level: str
    formula_condition: str
    original_text: str
    summary: str = ""                # Optional: populated from Member 4 summary


def rank_clauses(
    results: List[RelevanceResult],
    clause_texts: dict[int, str],
    clause_summaries: dict[int, str] = None,
    top_k: Optional[int] = None,
    category_filter: Optional[List[str]] = None,
) -> List[RankedClause]:
    """
    Rank a list of RelevanceResult objects by relevance score.

    Args:
        results:          List of RelevanceResult objects from the scorer.
        clause_texts:     Mapping of clause_id → original text.
        clause_summaries: Optional mapping of clause_id → summary text.
        top_k:            If provided, return only the top k ranked clauses.
        category_filter:  If provided, only include clauses from these categories.

    Returns:
        List of RankedClause objects, sorted by rank (1 = most relevant).
    """
    if clause_summaries is None:
        clause_summaries = {}

    # Apply optional category filter
    if category_filter:
        filtered = [r for r in results if r.category in category_filter]
        logger.debug(
            f"Category filter applied: {len(results)} → {len(filtered)} clauses."
        )
    else:
        filtered = results

    # Sort descending by relevance_score, then ascending by clause_id for stability
    sorted_results = sorted(
        filtered,
        key=lambda r: (-r.relevance_score, r.clause_id),
    )

    # Apply top-k
    if top_k is not None and top_k > 0:
        sorted_results = sorted_results[:top_k]

    ranked: List[RankedClause] = []
    for rank_idx, result in enumerate(sorted_results, start=1):
        ranked.append(
            RankedClause(
                rank=rank_idx,
                clause_id=result.clause_id,
                category=result.category,
                severity=result.severity,
                semantic_similarity=result.cosine_similarity,
                legal_weight=result.legal_weight,
                relevance_score=result.relevance_score,
                risk_level=result.risk_level,
                formula_condition=result.formula_condition,
                original_text=clause_texts.get(result.clause_id, ""),
                summary=clause_summaries.get(result.clause_id, ""),
            )
        )

    logger.info(f"Ranked {len(ranked)} clauses.")
    return ranked
