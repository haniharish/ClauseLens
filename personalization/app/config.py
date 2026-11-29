"""
ClauseLens – Personalization Module
Configuration and settings management.
"""

from pydantic_settings import BaseSettings
from functools import lru_cache


class Settings(BaseSettings):
    """Application settings loaded from environment variables or .env file."""

    environment: str = "development"
    api_host: str = "0.0.0.0"
    api_port: int = 8002
    embedding_model: str = "sentence-transformers/all-MiniLM-L6-v2"
    default_lambda: float = 0.5
    top_k: int = 5
    legal_mapping_version: str = "1.0"
    log_level: str = "INFO"

    # Expected embedding dimension for all-MiniLM-L6-v2
    embedding_dim: int = 384

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache()
def get_settings() -> Settings:
    return Settings()
