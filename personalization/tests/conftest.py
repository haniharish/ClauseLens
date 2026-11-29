"""
tests/conftest.py
Shared pytest fixtures for the ClauseLens personalization test suite.
"""

import pytest
import numpy as np
from app.embeddings.embedding_service import clear_clause_cache


@pytest.fixture(autouse=True)
def clear_cache():
    """Clear the clause embedding cache before each test."""
    clear_clause_cache()
    yield
    clear_clause_cache()


@pytest.fixture
def rand_embedding():
    """Return a random unit-norm embedding of dimension 384."""
    def _make(dim=384, seed=None):
        rng = np.random.default_rng(seed)
        v = rng.standard_normal(dim).astype(np.float32)
        return v / np.linalg.norm(v)
    return _make


@pytest.fixture
def india_student_profile():
    return {
        "user_id": 1,
        "age_group": "18-64",
        "intended_use": ["Student", "Personal"],
        "jurisdiction": "India",
    }


@pytest.fixture
def usa_parent_profile():
    return {
        "user_id": 2,
        "age_group": "18-64",
        "intended_use": ["Parent of Minor"],
        "jurisdiction": "United States",
    }


@pytest.fixture
def eu_freelancer_profile():
    return {
        "user_id": 3,
        "age_group": "18-64",
        "intended_use": ["Freelancer"],
        "jurisdiction": "European Union",
    }


@pytest.fixture
def sample_clause_dict():
    return {
        "clause_id": 101,
        "category": "Data Sharing with Third Parties",
        "original_text": "The company may share personal information with third-party advertising partners.",
        "embedding": [],
    }
