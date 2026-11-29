"""
app/utils/logger.py
Centralized logger for ClauseLens Personalization Module.
"""

import sys
from loguru import logger
from app.config import get_settings

settings = get_settings()


def setup_logger() -> None:
    """Configure application-wide logger."""
    logger.remove()
    logger.add(
        sys.stderr,
        level=settings.log_level,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
            "<level>{level: <8}</level> | "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
        colorize=True,
    )
    logger.add(
        "personalization.log",
        level="DEBUG",
        rotation="10 MB",
        retention="7 days",
        compression="zip",
    )


setup_logger()

__all__ = ["logger"]
