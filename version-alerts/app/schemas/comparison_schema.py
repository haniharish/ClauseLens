
from pydantic import BaseModel, Field


class ComparisonRequest(BaseModel):
    old_text: str = Field(min_length=1)
    new_text: str = Field(min_length=1)
    similarity_threshold: float = Field(default=0.65, ge=0, le=1)


class ChangeImpactRequest(BaseModel):
    old_text: str = Field(min_length=1)
    new_text: str = Field(min_length=1)
