"""
app/api/schemas.py

Pydantic request and response models for the FastAPI service.
All inputs are validated before processing.
"""

from __future__ import annotations

from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator, model_validator


# ---------------------------------------------------------------------------
# User Profile
# ---------------------------------------------------------------------------

class UserProfile(BaseModel):
    """Validated user profile."""
    user_id: int = Field(..., description="Opaque user identifier.")
    age_group: str = Field(
        ...,
        description="Age group: under_13 | 13-17 | 18-64 | 65+",
        examples=["18-64"],
    )
    intended_use: List[str] = Field(
        ...,
        min_length=1,
        description="One or more of: Personal, Student, Freelancer, Business, Parent of Minor",
        examples=[["Student", "Personal"]],
    )
    jurisdiction: str = Field(
        ...,
        description="Jurisdiction: India | European Union | United States | Other",
        examples=["India"],
    )

    @field_validator("age_group")
    @classmethod
    def validate_age_group(cls, v: str) -> str:
        valid = {"under_13", "13-17", "18-64", "65+"}
        if v not in valid:
            raise ValueError(f"age_group must be one of {sorted(valid)}, got '{v}'.")
        return v

    @field_validator("intended_use")
    @classmethod
    def validate_intended_use(cls, v: List[str]) -> List[str]:
        valid = {"Personal", "Student", "Freelancer", "Business", "Parent of Minor"}
        invalid = [u for u in v if u not in valid]
        if invalid:
            raise ValueError(f"Invalid intended_use: {invalid}. Must be from {sorted(valid)}.")
        return v

    @field_validator("jurisdiction")
    @classmethod
    def validate_jurisdiction(cls, v: str) -> str:
        valid = {"India", "European Union", "United States", "Other"}
        if v not in valid:
            raise ValueError(f"jurisdiction must be one of {sorted(valid)}, got '{v}'.")
        return v


# ---------------------------------------------------------------------------
# Clause Input
# ---------------------------------------------------------------------------

class ClauseIn(BaseModel):
    """A single clause as supplied by the Django backend / Member 4."""
    clause_id: int = Field(..., description="Unique clause identifier.")
    category: str = Field(..., description="Clause category name.")
    original_text: str = Field(..., description="Full original clause text.")
    embedding: List[float] = Field(
        default_factory=list,
        description="Pre-computed embedding from Member 4 (all-MiniLM-L6-v2). "
                    "Leave empty to trigger on-the-fly encoding.",
    )
    severity: Optional[float] = Field(
        default=None,
        ge=0.0,
        le=1.0,
        description="Optional severity override. Uses research-paper table if omitted.",
    )
    summary: str = Field(default="", description="Optional clause summary from Member 4.")


# ---------------------------------------------------------------------------
# Request bodies
# ---------------------------------------------------------------------------

class ProfileRequest(BaseModel):
    """POST /api/personalization/profile/ – validate a user profile."""
    user_profile: UserProfile


class AnalyzeRequest(BaseModel):
    """POST /api/personalization/analyze/ – full analysis for one user × document."""
    user_profile: UserProfile
    document_id: int
    lambda_: float = Field(
        default=0.5,
        alias="lambda",
        ge=0.0,
        le=1.0,
        description="Mixing weight λ between semantic similarity and legal weight.",
    )
    top_k: Optional[int] = Field(
        default=None,
        ge=1,
        description="Return only top-k ranked clauses. Defaults to service setting.",
    )
    clauses: List[ClauseIn]

    model_config = {"populate_by_name": True}


class SingleScoreRequest(BaseModel):
    """POST /api/personalization/score/ – score a single clause for a user."""
    user_profile: UserProfile
    clause: ClauseIn
    lambda_: float = Field(default=0.5, alias="lambda", ge=0.0, le=1.0)

    model_config = {"populate_by_name": True}


class RankRequest(BaseModel):
    """POST /api/personalization/rank/ – rank clauses for a user."""
    user_profile: UserProfile
    document_id: int
    clauses: List[ClauseIn]
    lambda_: float = Field(default=0.5, alias="lambda", ge=0.0, le=1.0)
    top_k: Optional[int] = Field(default=None, ge=1)
    category_filter: Optional[List[str]] = None

    model_config = {"populate_by_name": True}


class ExplainRequest(BaseModel):
    """POST /api/personalization/explain/ – explain selected clauses."""
    user_profile: UserProfile
    document_id: int
    clauses: List[ClauseIn]
    lambda_: float = Field(default=0.5, alias="lambda", ge=0.0, le=1.0)
    clause_ids: Optional[List[int]] = Field(
        default=None,
        description="Specific clause IDs to explain. None = explain all.",
    )

    model_config = {"populate_by_name": True}


class CompareRequest(BaseModel):
    """POST /api/personalization/compare/ – compare ranking for multiple profiles."""
    profiles: List[UserProfile] = Field(..., min_length=2)
    document_id: int
    clauses: List[ClauseIn]
    lambda_: float = Field(default=0.5, alias="lambda", ge=0.0, le=1.0)
    top_k: Optional[int] = Field(default=None, ge=1)

    model_config = {"populate_by_name": True}


# ---------------------------------------------------------------------------
# Response bodies
# ---------------------------------------------------------------------------

class RankedClauseOut(BaseModel):
    rank: int
    clause_id: int
    category: str
    severity: float
    semantic_similarity: float
    legal_weight: Optional[float]
    relevance_score: float
    risk_level: str
    formula_condition: str
    original_text: str
    summary: str
    why_it_matters: str


class AnalyzeResponse(BaseModel):
    success: bool
    user_id: int
    document_id: int
    ranking: List[RankedClauseOut]
    total_clauses: int
    scoring_method: str
    error: Optional[str] = None


class ProfileResponse(BaseModel):
    success: bool
    user_id: int
    profile_text: str
    message: str


class SingleScoreResponse(BaseModel):
    success: bool
    user_id: int
    clause_id: int
    category: str
    severity: float
    semantic_similarity: float
    legal_weight: Optional[float]
    relevance_score: float
    risk_level: str
    formula_condition: str
    why_it_matters: str


class CompareResponse(BaseModel):
    success: bool
    document_id: int
    profiles_compared: int
    comparison: List[Dict[str, Any]]


class HealthResponse(BaseModel):
    status: str
    service: str
    version: str
    embedding_model: str
