
from fastapi import APIRouter

router = APIRouter(
    prefix="/api/version-alerts",
    tags=["Version Alerts"]
)


@router.get("/health/")
async def health_check():
    return {
        "status": "healthy",
        "service": "version-alerts"
    }
