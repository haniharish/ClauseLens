"""
tests/test_explanations.py – Tests for personalized explanation generation.
"""

import pytest
from app.explanations.personalized_explainer import generate_explanation, generate_bulk_explanations
from app.ranking.clause_ranker import RankedClause
from app.profile.profile_processor import process_profile


def _make_profile(user_id, age_group, intended_use, jurisdiction):
    return process_profile({
        "user_id": user_id,
        "age_group": age_group,
        "intended_use": intended_use,
        "jurisdiction": jurisdiction,
    })


def _make_ranked_clause(clause_id, category, relevance_score=0.70):
    return RankedClause(
        rank=1,
        clause_id=clause_id,
        category=category,
        severity=0.80,
        semantic_similarity=0.75,
        legal_weight=0.80,
        relevance_score=relevance_score,
        risk_level="High",
        formula_condition="with_legal_weight",
        original_text="Sample clause text.",
    )


class TestPersonalizedExplainer:

    def test_explanation_contains_jurisdiction(self):
        profile = _make_profile(1, "18-64", ["Student"], "India")
        clause = _make_ranked_clause(101, "Data Collection")
        exp = generate_explanation(clause, profile)
        assert "India" in exp

    def test_explanation_contains_risk_level(self):
        profile = _make_profile(1, "18-64", ["Student"], "India")
        clause = _make_ranked_clause(101, "Data Sharing with Third Parties", 0.70)
        exp = generate_explanation(clause, profile)
        assert "HIGH" in exp or "High" in exp or "MEDIUM" in exp

    def test_parent_explanation_mentions_child(self):
        profile = _make_profile(2, "18-64", ["Parent of Minor"], "United States")
        clause = _make_ranked_clause(102, "Children and Age")
        exp = generate_explanation(clause, profile)
        assert "parent" in exp.lower() or "minor" in exp.lower() or "child" in exp.lower()

    def test_disclaimer_present(self):
        profile = _make_profile(1, "18-64", ["Personal"], "India")
        clause = _make_ranked_clause(101, "Data Collection")
        exp = generate_explanation(clause, profile)
        assert "not a legal" in exp.lower() or "informational" in exp.lower()

    def test_unknown_category_uses_default(self):
        profile = _make_profile(1, "18-64", ["Personal"], "India")
        clause = _make_ranked_clause(101, "Unknown Clause Type")
        exp = generate_explanation(clause, profile)
        assert len(exp) > 10

    def test_bulk_explanations_returns_dict(self):
        profile = _make_profile(1, "18-64", ["Student", "Personal"], "India")
        clauses = [
            _make_ranked_clause(101, "Data Collection"),
            _make_ranked_clause(102, "Data Sharing with Third Parties"),
        ]
        result = generate_bulk_explanations(clauses, profile)
        assert isinstance(result, dict)
        assert 101 in result
        assert 102 in result

    def test_explanation_is_string(self):
        profile = _make_profile(1, "18-64", ["Freelancer"], "European Union")
        clause = _make_ranked_clause(101, "Content License")
        exp = generate_explanation(clause, profile)
        assert isinstance(exp, str)
        assert len(exp) > 20
