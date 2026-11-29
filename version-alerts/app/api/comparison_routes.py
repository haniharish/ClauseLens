from app.schemas.comparison_schema import ChangeImpactRequest
from app.services.change_direction_service import assess_change_direction
from app.services.magnitude_service import calculate_magnitude

from fastapi import APIRouter, HTTPException
from app.schemas.comparison_schema import ComparisonRequest
from app.services.comparison_service import compare_policy_versions

router = APIRouter(
    prefix="/api/version-alerts",
    tags=["Policy Comparison"]
)


@router.post("/compare/")
async def compare_versions(request: ComparisonRequest):
    try:
        result = compare_policy_versions(
            request.old_text,
            request.new_text,
            request.similarity_threshold
        )

        return {
            "status": "success",
            "comparison": result
        }

    except (ValueError, TypeError) as error:
        raise HTTPException(status_code=400, detail=str(error))

@router.post("/change-impact/")
async def analyze_change_impact(request: ChangeImpactRequest):
    try:
        direction = assess_change_direction(
            request.old_text,
            request.new_text
        )

        magnitude = calculate_magnitude(
            request.old_text,
            request.new_text
        )

        return {
            "status": "success",
            "direction": direction,
            "magnitude": magnitude
        }

    except (ValueError, TypeError) as error:
        raise HTTPException(status_code=400, detail=str(error))