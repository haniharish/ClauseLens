"""
app/profile/profile_encoder.py

Converts a ProcessedProfile into a Sentence-Transformer embedding.
Embeddings are cached by profile_text so identical descriptions are
not re-encoded.
"""

from __future__ import annotations

import hashlib
from functools import lru_cache
from typing import TYPE_CHECKING

import numpy as np

from app.config import get_settings
from app.utils.logger import logger

if TYPE_CHECKING:
    from app.profile.profile_processor import ProcessedProfile

settings = get_settings()

# Module-level lazy singleton for the embedding model
_model = None


def _get_model():
    """Return the shared SentenceTransformer model (lazy load)."""
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        logger.info(f"Loading embedding model: {settings.embedding_model}")
        _model = SentenceTransformer(settings.embedding_model)
        logger.info("Embedding model loaded successfully.")
    return _model


@lru_cache(maxsize=256)
def _encode_text_cached(text: str) -> tuple:
    """
    Encode a text string to an embedding, cached by text content.

    Returns a tuple (for hashability) which is converted back to ndarray
    by the caller.
    """
    model = _get_model()
    vec = model.encode(text, normalize_embeddings=True)
    return tuple(float(v) for v in vec)


def encode_profile(profile: "ProcessedProfile") -> np.ndarray:
    """
    Generate a normalised embedding for a user profile.

    Args:
        profile: ProcessedProfile with a profile_text attribute.

    Returns:
        1-D numpy array of shape (embedding_dim,) with unit norm.
    """
    logger.debug(f"Encoding profile for user_id={profile.user_id}")
    vec_tuple = _encode_text_cached(profile.profile_text)
    vec = np.array(vec_tuple, dtype=np.float32)
    logger.debug(f"Profile embedding shape: {vec.shape}")
    return vec


def encode_text(text: str) -> np.ndarray:
    """
    Encode an arbitrary text string.

    Useful for encoding individual clauses when Member 4 embeddings
    are not available (e.g., during unit testing).
    """
    vec_tuple = _encode_text_cached(text)
    return np.array(vec_tuple, dtype=np.float32)


def clear_cache() -> None:
    """Clear the LRU cache (useful in tests)."""
    _encode_text_cached.cache_clear()
