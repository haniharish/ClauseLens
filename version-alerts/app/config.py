
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    APP_NAME: str = "ClauseLens Version Alerts"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    API_PREFIX: str = "/api/version-alerts"
    REQUEST_TIMEOUT: int = 15
    MAX_CONTENT_SIZE: int = 2_000_000
    NLP_SERVICE_URL: str = "http://127.0.0.1:8001"
    PERSONALIZATION_SERVICE_URL: str = "http://127.0.0.1:8002"
    BACKEND_SERVICE_URL: str = "http://127.0.0.1:8000"
    REDIS_URL: str = "redis://localhost:6379/0"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


settings = Settings()
