"""
tests/test_similarity.py – Tests for embedding generation and cosine similarity.
"""

import pytest
import numpy as np
from app.embeddings.similarity import cosine_similarity, cosine_similarity_clipped, batch_cosine_similarity


class TestCosineSimilarity:

    def _rand_unit(self, dim=384):
        v = np.random.randn(dim).astype(np.float32)
        return v / np.linalg.norm(v)

    def test_identical_vectors_give_1(self):
        v = self._rand_unit()
        assert pytest.approx(cosine_similarity(v, v), abs=1e-5) == 1.0

    def test_opposite_vectors_give_neg1(self):
        v = self._rand_unit()
        assert pytest.approx(cosine_similarity(v, -v), abs=1e-5) == -1.0

    def test_orthogonal_vectors_give_0(self):
        v1 = np.zeros(384, dtype=np.float32)
        v2 = np.zeros(384, dtype=np.float32)
        v1[0] = 1.0
        v2[1] = 1.0
        assert pytest.approx(cosine_similarity(v1, v2), abs=1e-5) == 0.0

    def test_zero_vector_returns_0(self):
        v = self._rand_unit()
        z = np.zeros(384, dtype=np.float32)
        assert cosine_similarity(v, z) == 0.0

    def test_clipped_negative_gives_0(self):
        v = self._rand_unit()
        sim = cosine_similarity_clipped(v, -v)
        assert sim == 0.0

    def test_clipped_positive_unchanged(self):
        v = self._rand_unit()
        raw = cosine_similarity(v, v)
        clipped = cosine_similarity_clipped(v, v)
        assert clipped == max(0.0, raw)

    def test_dimension_mismatch_raises(self):
        v1 = self._rand_unit(384)
        v2 = self._rand_unit(768)
        with pytest.raises(ValueError, match="dimension"):
            cosine_similarity(v1, v2)

    def test_2d_array_raises(self):
        v = np.random.randn(2, 384).astype(np.float32)
        u = np.random.randn(384).astype(np.float32)
        with pytest.raises(ValueError):
            cosine_similarity(v, u)

    def test_batch_similarity_length(self):
        profile = self._rand_unit()
        clauses = [self._rand_unit() for _ in range(5)]
        sims = batch_cosine_similarity(clauses, profile)
        assert len(sims) == 5

    def test_similarity_in_range(self):
        for _ in range(20):
            v1 = self._rand_unit()
            v2 = self._rand_unit()
            sim = cosine_similarity(v1, v2)
            assert -1.0 <= sim <= 1.0
