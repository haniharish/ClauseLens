"""
app/utils/validators.py
Input validators for user profiles and scoring parameters.
"""

from typing import List
import numpy as np

VALID_AGE_GROUPS = {"under_13", "13-17", "18-64", "65+"}
VALID_INTENDED_USES = {"Personal", "Student", "Freelancer", "Business", "Parent of Minor"}
VALID_JURISDICTIONS = {"India", "European Union", "United States", "Other"}


def validate_age_group(age_group: str) -> str:
    """Validate and normalise an age group string."""
    normalised = age_group.strip()
    if normalised not in VALID_AGE_GROUPS:
        raise ValueError(
            f"Invalid age_group '{normalised}'. "
            f"Must be one of: {sorted(VALID_AGE_GROUPS)}"
        )
    return normalised


def validate_intended_use(intended_use: List[str]) -> List[str]:
    """Validate a list of intended-use categories."""
    if not intended_use:
        raise ValueError("intended_use must contain at least one entry.")
    invalid = [u for u in intended_use if u not in VALID_INTENDED_USES]
    if invalid:
        raise ValueError(
            f"Invalid intended_use values: {invalid}. "
            f"Must be from: {sorted(VALID_INTENDED_USES)}"
        )
    return intended_use


def validate_jurisdiction(jurisdiction: str) -> str:
    """Validate a jurisdiction string."""
    normalised = jurisdiction.strip()
    if normalised not in VALID_JURISDICTIONS:
        raise ValueError(
            f"Invalid jurisdiction '{normalised}'. "
            f"Must be one of: {sorted(VALID_JURISDICTIONS)}"
        )
    return normalised


def validate_lambda(lam: float) -> float:
    """Validate the lambda mixing weight (must be in [0, 1])."""
    if not (0.0 <= lam <= 1.0):
        raise ValueError(f"Lambda must be between 0 and 1, got {lam}.")
    return lam


def validate_severity(severity: float) -> float:
    """Validate a severity prior (must be in [0, 1])."""
    if not (0.0 <= severity <= 1.0):
        raise ValueError(f"Severity must be between 0 and 1, got {severity}.")
    return severity


def validate_embedding(embedding: List[float], expected_dim: int = 384) -> np.ndarray:
    """
    Validate a clause or profile embedding.

    Args:
        embedding: Raw embedding as a list of floats.
        expected_dim: Expected dimensionality (384 for all-MiniLM-L6-v2).

    Returns:
        numpy array of the embedding.

    Raises:
        ValueError: If the embedding is empty, wrong dimension, or all-zero.
    """
    arr = np.array(embedding, dtype=np.float32)
    if arr.ndim != 1:
        raise ValueError("Embedding must be a 1-D array.")
    if len(arr) == 0:
        raise ValueError("Embedding must not be empty.")
    if len(arr) != expected_dim:
        raise ValueError(
            f"Embedding dimension mismatch: expected {expected_dim}, got {len(arr)}."
        )
    if np.linalg.norm(arr) == 0.0:
        raise ValueError("Embedding is a zero vector; cosine similarity is undefined.")
    return arr
