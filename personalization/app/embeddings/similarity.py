"""
app/embeddings/similarity.py

Cosine-similarity computation between clause and user-profile embeddings.

Formula (from research paper):
    cos(e_c, e_u) = (e_c · e_u) / (||e_c|| × ||e_u||)

IMPORTANT:
    - Negative cosine-similarity values are clipped to 0.0 when used in the
      relevance formula (max(0, cos(e_c, e_u))).
    - Both embeddings must share the same dimensionality.
    - Zero vectors are handled gracefully (returns 0.0).
"""

from __future__ import annotations

import numpy as np

from app.utils.logger import logger


def cosine_similarity(e_c: np.ndarray, e_u: np.ndarray) -> float:
    """
    Compute raw cosine similarity between two embedding vectors.

    Args:
        e_c: Clause embedding (1-D numpy array).
        e_u: User-profile embedding (1-D numpy array).

    Returns:
        Cosine similarity in [-1, 1].  Returns 0.0 for zero vectors.

    Raises:
        ValueError: If the arrays have different dimensions.
    """
    if e_c.ndim != 1 or e_u.ndim != 1:
        raise ValueError("Both embeddings must be 1-D arrays.")
    if e_c.shape[0] != e_u.shape[0]:
        raise ValueError(
            f"Embedding dimension mismatch: e_c={e_c.shape[0]}, e_u={e_u.shape[0]}."
        )

    norm_c = np.linalg.norm(e_c)
    norm_u = np.linalg.norm(e_u)

    if norm_c == 0.0 or norm_u == 0.0:
        logger.warning("Zero-vector encountered in cosine similarity; returning 0.0.")
        return 0.0

    sim = float(np.dot(e_c, e_u) / (norm_c * norm_u))
    # Clamp to [-1, 1] to avoid floating-point artefacts
    return max(-1.0, min(1.0, sim))


def cosine_similarity_clipped(e_c: np.ndarray, e_u: np.ndarray) -> float:
    """
    Compute cosine similarity and clip to [0, 1] as required by the
    research formula: max(0, cos(e_c, e_u)).

    Args:
        e_c: Clause embedding.
        e_u: User-profile embedding.

    Returns:
        Clipped cosine similarity in [0, 1].
    """
    return max(0.0, cosine_similarity(e_c, e_u))


def batch_cosine_similarity(
    clause_embeddings: list[np.ndarray],
    profile_embedding: np.ndarray,
) -> list[float]:
    """
    Compute cosine similarity between a profile embedding and each of a
    list of clause embeddings.

    Args:
        clause_embeddings: List of 1-D numpy arrays.
        profile_embedding: Single 1-D numpy array.

    Returns:
        List of raw cosine similarity scores (not clipped).
    """
    return [cosine_similarity(e_c, profile_embedding) for e_c in clause_embeddings]
