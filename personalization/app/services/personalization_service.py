"""
app/services/personalization_service.py

The complete ClauseLens personalization pipeline (Steps 1-11).

PIPELINE STEPS
--------------
1.  Receive user profile.
2.  Receive extracted clauses from Django backend.
3.  Receive precomputed embeddings from Member 4.
4.  Generate user-profile embedding.
5.  Compute cosine similarity for each clause.
6.  Retrieve severity priors.
7.  Determine applicable legal weight.
8.  Compute relevance score using the research formula.
9.  Rank all clauses.
10. Generate personalised explanations.
11. Return structured results to the backend.

Performance notes:
  - Clause embeddings are cached by clause_id across calls.
  - Profile embedding is recomputed per request (profiles are not cached
    to avoid privacy leakage between user contexts).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from app.config import get_settings
from app.embeddings.embedding_service import get_clause_embedding
from app.embeddings.similarity import cosine_similarity
from app.explanations.personalized_explainer import generate_bulk_explanations
from app.legal_mapping.legal_weights import compute_legal_weight
from app.profile.profile_encoder import encode_profile
from app.profile.profile_processor import ProcessedProfile, process_profile
from app.ranking.clause_ranker import RankedClause, rank_clauses
from app.scoring.relevance_scorer import RelevanceResult, compute_relevance
from app.scoring.severity_handler import get_severity
from app.utils.logger import logger

settings = get_settings()


@dataclass
class ClauseInput:
    """Minimal representation of an incoming clause."""
    clause_id: int
    category: str
    original_text: str
    embedding: List[float] = field(default_factory=list)
    severity_override: Optional[float] = None
    summary: str = ""


@dataclass
class PersonalizationResult:
    """Full result returned to the Django backend."""
    success: bool
    user_id: int
    document_id: int
    ranking: List[dict]
    explanations: Dict[int, str]
    total_clauses: int
    scoring_method: str = "Profile-Conditioned Relevance Score (Equation 1)"
    error: Optional[str] = None


# ---------------------------------------------------------------------------
# Main service function
# ---------------------------------------------------------------------------

def run_personalization(
    raw_profile: dict,
    document_id: int,
    clauses: List[ClauseInput],
    lambda_: float = None,
    top_k: Optional[int] = None,
    category_filter: Optional[List[str]] = None,
) -> PersonalizationResult:
    """
    Execute the full personalization pipeline for one user × document pair.

    Args:
        raw_profile:     Raw dict with user_id, age_group, intended_use, jurisdiction.
        document_id:     Identifier of the document being analysed.
        clauses:         List of ClauseInput objects.
        lambda_:         Override for the mixing weight λ (uses DEFAULT_LAMBDA if None).
        top_k:           Limit ranking to top k results (None = all).
        category_filter: Optional list of categories to include.

    Returns:
        PersonalizationResult with ranking and explanations.
    """
    if lambda_ is None:
        lambda_ = settings.default_lambda
    if top_k is None:
        top_k = settings.top_k

    # ----- STEP 1: Process profile ------------------------------------------
    try:
        profile: ProcessedProfile = process_profile(raw_profile)
    except (ValueError, KeyError) as exc:
        logger.error(f"Profile processing failed: {exc}")
        return PersonalizationResult(
            success=False,
            user_id=raw_profile.get("user_id", -1),
            document_id=document_id,
            ranking=[],
            explanations={},
            total_clauses=0,
            error=str(exc),
        )

    logger.info(
        f"Pipeline start | user_id={profile.user_id} | "
        f"document_id={document_id} | clauses={len(clauses)}"
    )

    # ----- STEP 4: Generate profile embedding --------------------------------
    profile_embedding = encode_profile(profile)

    # ----- STEPS 5-8: Compute scores per clause -----------------------------
    relevance_results: List[RelevanceResult] = []
    clause_texts: dict[int, str] = {}
    clause_summaries: dict[int, str] = {}

    for clause in clauses:
        clause_texts[clause.clause_id] = clause.original_text
        clause_summaries[clause.clause_id] = clause.summary

        # STEP 3 / STEP 5: Get clause embedding (precomputed or on-the-fly)
        clause_emb = get_clause_embedding(
            clause_id=clause.clause_id,
            text=clause.original_text,
            precomputed=clause.embedding if clause.embedding else None,
        )

        # STEP 5: Semantic similarity
        sim = cosine_similarity(clause_emb, profile_embedding)

        # STEP 6: Severity prior
        sev_result = get_severity(clause.category, clause.severity_override)

        # STEP 7: Legal weight
        legal_w = compute_legal_weight(
            clause_category=clause.category,
            jurisdiction=profile.jurisdiction,
            age_group=profile.age_group,
        )

        # STEP 8: Relevance score (Equation 1)
        result = compute_relevance(
            clause_id=clause.clause_id,
            category=clause.category,
            severity=sev_result.severity,
            cosine_sim=sim,
            legal_weight=legal_w,
            lambda_=lambda_,
        )
        relevance_results.append(result)

    # ----- STEP 9: Rank clauses ---------------------------------------------
    ranked: List[RankedClause] = rank_clauses(
        results=relevance_results,
        clause_texts=clause_texts,
        clause_summaries=clause_summaries,
        top_k=top_k,
        category_filter=category_filter,
    )

    # ----- STEP 10: Generate explanations ------------------------------------
    explanations = generate_bulk_explanations(ranked, profile)

    # ----- STEP 11: Serialize ranking ----------------------------------------
    ranking_dicts = []
    for rc in ranked:
        ranking_dicts.append({
            "rank": rc.rank,
            "clause_id": rc.clause_id,
            "category": rc.category,
            "severity": rc.severity,
            "semantic_similarity": round(rc.semantic_similarity, 6),
            "legal_weight": rc.legal_weight,
            "relevance_score": rc.relevance_score,
            "risk_level": rc.risk_level,
            "formula_condition": rc.formula_condition,
            "original_text": rc.original_text,
            "summary": rc.summary,
            "why_it_matters": explanations.get(rc.clause_id, ""),
        })

    logger.info(
        f"Pipeline complete | user_id={profile.user_id} | "
        f"top_k={top_k} | ranked={len(ranked)}"
    )

    return PersonalizationResult(
        success=True,
        user_id=profile.user_id,
        document_id=document_id,
        ranking=ranking_dicts,
        explanations=explanations,
        total_clauses=len(clauses),
    )


def compare_profiles(
    profiles: List[dict],
    document_id: int,
    clauses: List[ClauseInput],
    lambda_: float = None,
    top_k: Optional[int] = None,
) -> List[dict]:
    """
    Run the personalization pipeline for multiple user profiles against
    the same document and return a comparison.

    Args:
        profiles:    List of raw profile dicts.
        document_id: Document identifier.
        clauses:     Shared clause list.
        lambda_:     Mixing weight override.
        top_k:       Result limit per profile.

    Returns:
        List of dicts, one per profile, each containing the ranking.
    """
    comparison = []
    for raw_profile in profiles:
        result = run_personalization(
            raw_profile=raw_profile,
            document_id=document_id,
            clauses=clauses,
            lambda_=lambda_,
            top_k=top_k,
        )
        comparison.append({
            "user_id": result.user_id,
            "success": result.success,
            "ranking": result.ranking,
            "total_clauses": result.total_clauses,
        })
    return comparison
