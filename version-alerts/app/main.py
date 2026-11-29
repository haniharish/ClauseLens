
from fastapi import FastAPI
from app.config import settings
from app.api.routes import router
from app.api.comparison_routes import router as comparison_router

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Policy Version Tracking, Change Detection and Personalized Alerts",
    debug=settings.DEBUG
)

app.include_router(router)
app.include_router(comparison_router)


@app.get("/")
async def root():
    return {
        "message": "ClauseLens Version Alerts API",
        "status": "running",
        "docs": "/docs"
    }
