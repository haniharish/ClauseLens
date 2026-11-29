"""
app/api/routes.py

FastAPI route definitions for the personalization service.
"""

from __future__ import annotations

from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException, status

from app.api.schemas import (
    AnalyzeRequest,
    AnalyzeResponse,
    CompareRequest,
    CompareResponse,
    ExplainRequest,
    HealthResponse,
    ProfileRequest,
    ProfileResponse,
    RankRequest,
    AnalyzeResponse,
    SingleScoreRequest,
    SingleScoreResponse,
)
from app.config import get_settings
from app.embeddings.embedding_service import get_clause_embedding
from app.embeddings.similarity import cosine_similarity
from app.explanations.personalized_explainer import generate_explanation
from app.legal_mapping.legal_weights import compute_legal_weight
from app.profile.profile_encoder import encode_profile
from app.profile.profile_processor import process_profile
from app.ranking.clause_ranker import rank_clauses
from app.scoring.relevance_scorer import compute_relevance
from app.scoring.severity_handler import get_severity
from app.services.personalization_service import (
    ClauseInput,
    PersonalizationResult,
    compare_profiles,
    run_personalization,
)
from app.utils.logger import logger

router = APIRouter(prefix="/api/personalization", tags=["Personalization"])
settings = get_settings()


def _clause_in_to_input(c) -> ClauseInput:
    """Convert schema ClauseIn → service ClauseInput."""
    return ClauseInput(
        clause_id=c.clause_id,
        category=c.category,
        original_text=c.original_text,
        embedding=c.embedding,
        severity_override=c.severity,
        summary=c.summary,
    )


# ---------------------------------------------------------------------------
# GET /api/personalization/health/
# ---------------------------------------------------------------------------

@router.get("/health/", response_model=HealthResponse, summary="Health check")
async def health_check():
    """Check if the personalization service is running."""
    return HealthResponse(
        status="ok",
        service="ClauseLens Personalization Module",
        version="1.0.0",
        embedding_model=settings.embedding_model,
    )


# ---------------------------------------------------------------------------
# POST /api/personalization/profile/
# ---------------------------------------------------------------------------

@router.post(
    "/profile/",
    response_model=ProfileResponse,
    summary="Validate and inspect a user profile",
)
async def validate_profile(request: ProfileRequest):
    """
    Accept a user profile, validate all fields, and return the generated
    profile text that will be used for embedding.
    """
    try:
        raw = request.user_profile.model_dump()
        profile = process_profile(raw)
        return ProfileResponse(
            success=True,
            user_id=profile.user_id,
            profile_text=profile.profile_text,
            message="Profile validated successfully.",
        )
    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


# ---------------------------------------------------------------------------
# POST /api/personalization/analyze/
# ---------------------------------------------------------------------------

@router.post(
    "/analyze/",
    response_model=AnalyzeResponse,
    summary="Full personalized clause analysis",
)
async def analyze(request: AnalyzeRequest):
    """
    Run the complete personalization pipeline for one user × document pair.

    Returns a ranked list of clauses with relevance scores, risk levels,
    and natural-language explanations.

    The scoring uses the research formula:
        R(c,u) = S(c) × [λ × max(0, cos(e_c,e_u)) + (1-λ) × L(c,j_u,b_u)]
    """
    raw_profile = request.user_profile.model_dump()
    clauses = [_clause_in_to_input(c) for c in request.clauses]

    result = run_personalization(
        raw_profile=raw_profile,
        document_id=request.document_id,
        clauses=clauses,
        lambda_=request.lambda_,
        top_k=request.top_k,
    )

    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=result.error,
        )

    return AnalyzeResponse(
        success=result.success,
        user_id=result.user_id,
        document_id=result.document_id,
        ranking=result.ranking,
        total_clauses=result.total_clauses,
        scoring_method=result.scoring_method,
    )


# ---------------------------------------------------------------------------
# POST /api/personalization/score/
# ---------------------------------------------------------------------------

@router.post(
    "/score/",
    response_model=SingleScoreResponse,
    summary="Score a single clause for a user",
)
async def score_clause(request: SingleScoreRequest):
    """
    Calculate the personalised relevance score for a single clause.
    Useful for real-time scoring of individual clause changes (alert integration).
    """
    try:
        raw_profile = request.user_profile.model_dump()
        profile = process_profile(raw_profile)
        profile_emb = encode_profile(profile)

        c = request.clause
        clause_emb = get_clause_embedding(
            clause_id=c.clause_id,
            text=c.original_text,
            precomputed=c.embedding or None,
        )
        sim = cosine_similarity(clause_emb, profile_emb)
        sev_result = get_severity(c.category, c.severity)
        legal_w = compute_legal_weight(c.category, profile.jurisdiction, profile.age_group)

        result = compute_relevance(
            clause_id=c.clause_id,
            category=c.category,
            severity=sev_result.severity,
            cosine_sim=sim,
            legal_weight=legal_w,
            lambda_=request.lambda_,
        )

        from app.ranking.clause_ranker import RankedClause
        from app.explanations.personalized_explainer import generate_explanation as gen_exp

        ranked_clause = RankedClause(
            rank=1,
            clause_id=result.clause_id,
            category=result.category,
            severity=result.severity,
            semantic_similarity=result.cosine_similarity,
            legal_weight=result.legal_weight,
            relevance_score=result.relevance_score,
            risk_level=result.risk_level,
            formula_condition=result.formula_condition,
            original_text=c.original_text,
            summary=c.summary,
        )
        explanation = gen_exp(ranked_clause, profile)

        return SingleScoreResponse(
            success=True,
            user_id=profile.user_id,
            clause_id=result.clause_id,
            category=result.category,
            severity=result.severity,
            semantic_similarity=round(result.cosine_similarity, 6),
            legal_weight=result.legal_weight,
            relevance_score=result.relevance_score,
            risk_level=result.risk_level,
            formula_condition=result.formula_condition,
            why_it_matters=explanation,
        )

    except (ValueError, KeyError) as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc))


# ---------------------------------------------------------------------------
# POST /api/personalization/rank/
# ---------------------------------------------------------------------------

@router.post(
    "/rank/",
    response_model=AnalyzeResponse,
    summary="Return ranked clauses for a user",
)
async def rank(request: RankRequest):
    """
    Calculate and return the ranked clause list for a user profile.
    Supports optional top-k and category filtering.
    """
    raw_profile = request.user_profile.model_dump()
    clauses = [_clause_in_to_input(c) for c in request.clauses]

    result = run_personalization(
        raw_profile=raw_profile,
        document_id=request.document_id,
        clauses=clauses,
        lambda_=request.lambda_,
        top_k=request.top_k,
        category_filter=request.category_filter,
    )

    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=result.error,
        )

    return AnalyzeResponse(
        success=result.success,
        user_id=result.user_id,
        document_id=result.document_id,
        ranking=result.ranking,
        total_clauses=result.total_clauses,
        scoring_method=result.scoring_method,
    )


# ---------------------------------------------------------------------------
# POST /api/personalization/explain/
# ---------------------------------------------------------------------------

@router.post(
    "/explain/",
    summary="Generate explanations for selected clauses",
)
async def explain(request: ExplainRequest):
    """
    Generate natural-language explanations for why selected clauses matter
    to the given user profile.
    """
    raw_profile = request.user_profile.model_dump()
    clauses = [_clause_in_to_input(c) for c in request.clauses]

    result = run_personalization(
        raw_profile=raw_profile,
        document_id=request.document_id,
        clauses=clauses,
        lambda_=request.lambda_,
        top_k=None,
    )

    if not result.success:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail=result.error,
        )

    # Filter to requested clause IDs if provided
    ranking = result.ranking
    if request.clause_ids:
        ranking = [r for r in ranking if r["clause_id"] in request.clause_ids]

    explanations_out = {
        str(r["clause_id"]): r["why_it_matters"] for r in ranking
    }

    return {
        "success": True,
        "user_id": result.user_id,
        "document_id": result.document_id,
        "explanations": explanations_out,
    }


# ---------------------------------------------------------------------------
# POST /api/personalization/compare/
# ---------------------------------------------------------------------------

@router.post(
    "/compare/",
    response_model=CompareResponse,
    summary="Compare rankings for multiple user profiles",
)
async def compare(request: CompareRequest):
    """
    Run the personalization pipeline for two or more user profiles against
    the same document and return a side-by-side comparison.
    """
    profiles = [p.model_dump() for p in request.profiles]
    clauses = [_clause_in_to_input(c) for c in request.clauses]

    comparison = compare_profiles(
        profiles=profiles,
        document_id=request.document_id,
        clauses=clauses,
        lambda_=request.lambda_,
        top_k=request.top_k,
    )

    return CompareResponse(
        success=True,
        document_id=request.document_id,
        profiles_compared=len(profiles),
        comparison=comparison,
    )
