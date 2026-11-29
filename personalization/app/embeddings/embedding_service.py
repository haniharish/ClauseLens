"""
app/embeddings/embedding_service.py

Manages clause and profile embeddings.
Supports:
  - Precomputed embeddings from Member 4 (preferred).
  - On-the-fly generation using SentenceTransformer when no embedding is provided.
  - Embedding-dimension validation.
  - In-memory caching by clause_id.
"""

from __future__ import annotations

import hashlib
from typing import Dict, List, Optional, Union

import numpy as np

from app.config import get_settings
from app.utils.logger import logger
from app.utils.validators import validate_embedding

settings = get_settings()

# Clause embedding cache: {clause_id -> np.ndarray}
_clause_cache: Dict[int, np.ndarray] = {}

# Module-level lazy singleton
_model = None


def _get_model():
    global _model
    if _model is None:
        from sentence_transformers import SentenceTransformer

        logger.info(f"EmbeddingService: loading model {settings.embedding_model}")
        _model = SentenceTransformer(settings.embedding_model)
    return _model


# ---------------------------------------------------------------------------
# Public helpers
# ---------------------------------------------------------------------------

def get_clause_embedding(
    clause_id: int,
    text: str,
    precomputed: Optional[List[float]] = None,
) -> np.ndarray:
    """
    Return the embedding for a clause.

    Priority order:
        1. Use cached embedding if already computed for this clause_id.
        2. Use precomputed embedding from Member 4 (must match expected dim).
        3. Generate embedding from clause text using the shared model.

    Args:
        clause_id:   Unique clause identifier (used as cache key).
        text:        Raw clause text (fallback for on-the-fly encoding).
        precomputed: Optional pre-generated embedding list from Member 4.

    Returns:
        Normalised 1-D numpy array.
    """
    if clause_id in _clause_cache:
        logger.debug(f"Cache hit for clause_id={clause_id}")
        return _clause_cache[clause_id]

    if precomputed and len(precomputed) > 0:
        try:
            vec = validate_embedding(precomputed, settings.embedding_dim)
            # Normalise to unit length
            norm = np.linalg.norm(vec)
            if norm > 0:
                vec = vec / norm
            _clause_cache[clause_id] = vec
            logger.debug(
                f"Using precomputed embedding for clause_id={clause_id}, dim={len(vec)}"
            )
            return vec
        except ValueError as exc:
            logger.warning(
                f"Precomputed embedding for clause_id={clause_id} invalid: {exc}. "
                "Falling back to on-the-fly encoding."
            )

    # On-the-fly encoding
    logger.debug(f"On-the-fly encoding for clause_id={clause_id}")
    model = _get_model()
    vec = model.encode(text, normalize_embeddings=True).astype(np.float32)
    _clause_cache[clause_id] = vec
    return vec


def get_text_embedding(text: str) -> np.ndarray:
    """Encode an arbitrary text string (used for profile embedding, etc.)."""
    model = _get_model()
    return model.encode(text, normalize_embeddings=True).astype(np.float32)


def clear_clause_cache() -> None:
    """Clear the clause embedding cache (useful between test runs)."""
    global _clause_cache
    _clause_cache = {}
    logger.debug("Clause embedding cache cleared.")


def cache_size() -> int:
    """Return the number of cached clause embeddings."""
    return len(_clause_cache)


def validate_embedding_compatibility(
    embeddings: List[List[float]],
    expected_dim: int = None,
) -> bool:
    """
    Check that all embeddings in a batch share the same dimension.

    Args:
        embeddings:   List of embedding vectors.
        expected_dim: Expected dimension (defaults to settings value).

    Returns:
        True if all embeddings are compatible.

    Raises:
        ValueError: If any embedding has the wrong dimension.
    """
    if expected_dim is None:
        expected_dim = settings.embedding_dim

    for i, emb in enumerate(embeddings):
        arr = np.array(emb, dtype=np.float32)
        if len(arr) != expected_dim:
            raise ValueError(
                f"Embedding at index {i} has dimension {len(arr)}, "
                f"expected {expected_dim}."
            )
    return True
