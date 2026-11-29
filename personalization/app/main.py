"""
app/main.py

FastAPI application entry point for the ClauseLens Personalization Service.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import router
from app.config import get_settings
from app.utils.logger import logger

settings = get_settings()

app = FastAPI(
    title="ClauseLens – Personalization & Risk Analysis",
    description=(
        "Member 5 Module: Provides profile-conditioned relevance scoring, "
        "personalised clause ranking, and natural-language explanations "
        "for Terms & Conditions and Privacy Policies.\n\n"
        "**Research Formula:**\n"
        "R(c,u) = S(c) × [λ × max(0, cos(e_c,e_u)) + (1-λ) × L(c,j_u,b_u)]\n\n"
        "**Disclaimer:** This service provides informational risk signals. "
        "It does not constitute legal advice or a legal-compliance determination."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Allow calls from Django backend (Member 2)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(router)


@app.on_event("startup")
async def startup_event():
    logger.info(
        f"ClauseLens Personalization Service starting on "
        f"{settings.api_host}:{settings.api_port}"
    )
    logger.info(f"Embedding model: {settings.embedding_model}")
    logger.info(f"Default λ: {settings.default_lambda}")


@app.on_event("shutdown")
async def shutdown_event():
    logger.info("ClauseLens Personalization Service shutting down.")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "app.main:app",
        host=settings.api_host,
        port=settings.api_port,
        reload=(settings.environment == "development"),
        log_level=settings.log_level.lower(),
    )
