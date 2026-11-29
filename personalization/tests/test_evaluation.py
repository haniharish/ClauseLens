"""
tests/test_evaluation.py – Tests for evaluation metrics and baseline comparisons.
"""

import pytest
import math
from app.evaluation.metrics import (
    dcg_at_k,
    ideal_dcg_at_k,
    ndcg_at_k,
    precision_at_k,
    recall_at_k,
    evaluate_ranking,
)
from app.evaluation.baseline import (
    BaselineInput,
    severity_only_ranking,
    similarity_only_ranking,
)


class TestDCG:
    def test_perfect_ranking_dcg(self):
        # Graded labels [2, 1, 0] in perfect order
        labels = [2, 1, 0]
        dcg = dcg_at_k(labels, 3)
        # DCG = (2^2-1)/log2(2) + (2^1-1)/log2(3) + 0
        # = 3/1 + 1/1.585 = 3.0 + 0.631 = 3.631
        assert dcg > 3.0
        assert dcg < 4.0

    def test_dcg_k1(self):
        dcg = dcg_at_k([2], 1)
        # (2^2-1)/log2(2) = 3/1 = 3.0
        assert pytest.approx(dcg, abs=1e-4) == 3.0

    def test_dcg_all_zero(self):
        assert dcg_at_k([0, 0, 0], 3) == 0.0


class TestNDCG:
    def test_perfect_ndcg_is_one(self):
        labels = [2, 1, 0]
        ndcg = ndcg_at_k(labels, labels, 3)
        assert pytest.approx(ndcg, abs=1e-5) == 1.0

    def test_all_zero_relevance_ndcg_zero(self):
        assert ndcg_at_k([0, 0], [0, 0], 2) == 0.0

    def test_suboptimal_ranking_less_than_one(self):
        ideal = [2, 2, 1, 0]
        suboptimal = [0, 2, 1, 2]  # worst first
        ndcg = ndcg_at_k(suboptimal, ideal, 4)
        assert 0.0 < ndcg < 1.0

    def test_ndcg_bounded(self):
        for ranking in [[2, 1, 0], [1, 2, 0], [0, 0, 2]]:
            ndcg = ndcg_at_k(ranking, [2, 1, 0], 3)
            assert 0.0 <= ndcg <= 1.0001  # allow tiny float error


class TestPrecisionRecall:
    def test_precision_all_relevant(self):
        p = precision_at_k([2, 1, 1], 3, threshold=1)
        assert p == 1.0

    def test_precision_none_relevant(self):
        p = precision_at_k([0, 0, 0], 3)
        assert p == 0.0

    def test_precision_half(self):
        p = precision_at_k([1, 0, 1, 0], 4)
        assert pytest.approx(p, abs=1e-5) == 0.5

    def test_recall_all_retrieved(self):
        r = recall_at_k([2, 1], [2, 1], 2)
        assert r == 1.0

    def test_recall_none_retrieved(self):
        r = recall_at_k([0, 0], [1, 1], 2)
        assert r == 0.0

    def test_recall_half(self):
        r = recall_at_k([1, 0, 0, 0], [1, 1, 0, 0], 4)
        assert pytest.approx(r, abs=1e-5) == 0.5

    def test_evaluate_ranking_returns_all_metrics(self):
        result = evaluate_ranking([2, 1, 0], [2, 1, 0], 3)
        assert "nDCG@3" in result
        assert "Precision@3" in result
        assert "Recall@3" in result


class TestBaselines:
    def _make_inputs(self):
        return [
            BaselineInput(clause_id=1, category="Arbitration and Jurisdiction", cosine_similarity=0.3),
            BaselineInput(clause_id=2, category="Data Collection", cosine_similarity=0.8),
            BaselineInput(clause_id=3, category="Other", cosine_similarity=0.5),
        ]

    def test_severity_only_sorts_by_severity(self):
        ranked = severity_only_ranking(self._make_inputs())
        severities = [r.severity for r in ranked]
        assert severities == sorted(severities, reverse=True)

    def test_similarity_only_sorts_by_similarity(self):
        ranked = similarity_only_ranking(self._make_inputs())
        sims = [max(0, r.cosine_similarity) for r in ranked]
        assert sims == sorted(sims, reverse=True)

    def test_baselines_preserve_all_clauses(self):
        inputs = self._make_inputs()
        sev = severity_only_ranking(inputs)
        sim = similarity_only_ranking(inputs)
        assert len(sev) == len(inputs)
        assert len(sim) == len(inputs)
