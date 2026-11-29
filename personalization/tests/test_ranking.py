"""
tests/test_ranking.py – Tests for clause ranking.
"""

import pytest
import numpy as np
from app.scoring.relevance_scorer import compute_relevance, RelevanceResult
from app.ranking.clause_ranker import rank_clauses


def _make_result(clause_id, category, severity, cosine_sim, legal_weight, lambda_=0.5):
    return compute_relevance(
        clause_id=clause_id,
        category=category,
        severity=severity,
        cosine_sim=cosine_sim,
        legal_weight=legal_weight,
        lambda_=lambda_,
    )


SAMPLE_RESULTS = [
    _make_result(101, "Data Sharing with Third Parties", 0.80, 0.75, 0.85),
    _make_result(102, "Data Collection", 0.50, 0.65, 0.90),
    _make_result(103, "Arbitration and Jurisdiction", 0.90, 0.20, 0.70),
    _make_result(104, "Other", 0.10, 0.05, None),
]

CLAUSE_TEXTS = {
    101: "The company may share personal information...",
    102: "We collect your name and email...",
    103: "Disputes resolved by arbitration...",
    104: "Contact our support team...",
}


class TestClauseRanker:

    def test_descending_order(self):
        ranked = rank_clauses(SAMPLE_RESULTS, CLAUSE_TEXTS)
        scores = [r.relevance_score for r in ranked]
        assert scores == sorted(scores, reverse=True)

    def test_rank_numbers_sequential(self):
        ranked = rank_clauses(SAMPLE_RESULTS, CLAUSE_TEXTS)
        ranks = [r.rank for r in ranked]
        assert ranks == list(range(1, len(ranked) + 1))

    def test_top_k_limits_results(self):
        ranked = rank_clauses(SAMPLE_RESULTS, CLAUSE_TEXTS, top_k=2)
        assert len(ranked) == 2

    def test_top_k_has_highest_scores(self):
        ranked_all = rank_clauses(SAMPLE_RESULTS, CLAUSE_TEXTS)
        ranked_k2 = rank_clauses(SAMPLE_RESULTS, CLAUSE_TEXTS, top_k=2)
        # top-2 must have scores >= rank-3
        assert ranked_k2[1].relevance_score >= ranked_all[2].relevance_score

    def test_category_filter(self):
        ranked = rank_clauses(
            SAMPLE_RESULTS, CLAUSE_TEXTS,
            category_filter=["Data Collection", "Data Sharing with Third Parties"],
        )
        for r in ranked:
            assert r.category in ["Data Collection", "Data Sharing with Third Parties"]

    def test_original_text_preserved(self):
        ranked = rank_clauses(SAMPLE_RESULTS, CLAUSE_TEXTS)
        for r in ranked:
            assert r.original_text == CLAUSE_TEXTS[r.clause_id]

    def test_clause_ids_preserved(self):
        ranked = rank_clauses(SAMPLE_RESULTS, CLAUSE_TEXTS)
        ranked_ids = {r.clause_id for r in ranked}
        expected_ids = {101, 102, 103, 104}
        assert ranked_ids == expected_ids

    def test_empty_input(self):
        ranked = rank_clauses([], {})
        assert ranked == []

    def test_single_clause(self):
        ranked = rank_clauses(SAMPLE_RESULTS[:1], CLAUSE_TEXTS)
        assert len(ranked) == 1
        assert ranked[0].rank == 1
