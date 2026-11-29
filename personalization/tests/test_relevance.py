"""
tests/test_relevance.py – Tests for the research relevance formula.

IMPORTANT: All expected values below are manually calculated from the formula.
  R(c,u) = S(c) × [λ × max(0, cos) + (1-λ) × L]  when L exists
  R(c,u) = S(c) × max(0, cos)                       when L is None

The formula must produce a score in [0, 1] when all inputs are valid.
"""

import pytest
from app.scoring.relevance_scorer import compute_relevance, RelevanceResult


class TestRelevanceFormula:

    def test_condition1_manual_calculation(self):
        """
        Manual check:
          S=0.80, λ=0.5, cos=0.75, L=0.85
          inner = 0.5 * 0.75 + 0.5 * 0.85 = 0.375 + 0.425 = 0.800
          R = 0.80 * 0.800 = 0.640
        """
        result = compute_relevance(
            clause_id=1,
            category="Data Sharing with Third Parties",
            severity=0.80,
            cosine_sim=0.75,
            legal_weight=0.85,
            lambda_=0.5,
        )
        assert pytest.approx(result.relevance_score, abs=1e-4) == 0.6400
        assert result.formula_condition == "with_legal_weight"

    def test_condition2_no_legal_weight(self):
        """
        Manual check:
          S=0.80, cos=0.75, L=None
          R = 0.80 * 0.75 = 0.600
        """
        result = compute_relevance(
            clause_id=2,
            category="Data Collection",
            severity=0.80,
            cosine_sim=0.75,
            legal_weight=None,
            lambda_=0.5,
        )
        assert pytest.approx(result.relevance_score, abs=1e-4) == 0.6000
        assert result.formula_condition == "no_legal_weight"

    def test_negative_cosine_clipped_to_zero_condition1(self):
        """
        Negative cosine should be clipped to 0.
          S=0.80, λ=0.5, cos=-0.5 → clipped=0.0, L=0.80
          inner = 0.5*0.0 + 0.5*0.80 = 0.400
          R = 0.80 * 0.400 = 0.320
        """
        result = compute_relevance(
            clause_id=3,
            category="Data Collection",
            severity=0.80,
            cosine_sim=-0.5,
            legal_weight=0.80,
            lambda_=0.5,
        )
        assert result.cosine_clipped == 0.0
        assert pytest.approx(result.relevance_score, abs=1e-4) == 0.3200
        assert result.formula_condition == "with_legal_weight"

    def test_negative_cosine_clipped_to_zero_condition2(self):
        """
          S=0.80, cos=-0.5 → clipped=0.0, L=None
          R = 0.80 * 0.0 = 0.000
        """
        result = compute_relevance(
            clause_id=4,
            category="Data Collection",
            severity=0.80,
            cosine_sim=-0.5,
            legal_weight=None,
            lambda_=0.5,
        )
        assert result.cosine_clipped == 0.0
        assert result.relevance_score == 0.0

    def test_lambda_zero_uses_legal_weight_only(self):
        """
          λ=0: R = S × [0*cos + 1*L] = S × L
          S=0.80, L=0.60 → R = 0.48
        """
        result = compute_relevance(
            clause_id=5,
            category="Data Retention",
            severity=0.80,
            cosine_sim=0.99,
            legal_weight=0.60,
            lambda_=0.0,
        )
        assert pytest.approx(result.relevance_score, abs=1e-4) == 0.4800

    def test_lambda_one_uses_similarity_only(self):
        """
          λ=1: R = S × [1*cos + 0*L] = S × max(0,cos)
          S=0.80, cos=0.70 → R = 0.56
        """
        result = compute_relevance(
            clause_id=6,
            category="Data Retention",
            severity=0.80,
            cosine_sim=0.70,
            legal_weight=0.60,
            lambda_=1.0,
        )
        assert pytest.approx(result.relevance_score, abs=1e-4) == 0.5600

    def test_score_bounded_by_severity(self):
        """Score can never exceed severity prior."""
        result = compute_relevance(
            clause_id=7,
            category="Data Collection",
            severity=0.50,
            cosine_sim=1.0,
            legal_weight=1.0,
            lambda_=0.5,
        )
        assert result.relevance_score <= 0.50

    def test_score_always_in_range(self):
        """Score must always be in [0, 1]."""
        for cos in [-1.0, -0.5, 0.0, 0.5, 1.0]:
            result = compute_relevance(
                clause_id=8,
                category="Other",
                severity=0.10,
                cosine_sim=cos,
                legal_weight=0.50,
                lambda_=0.5,
            )
            assert 0.0 <= result.relevance_score <= 1.0

    def test_invalid_severity_raises(self):
        with pytest.raises(ValueError):
            compute_relevance(1, "Other", severity=1.5, cosine_sim=0.5,
                              legal_weight=None, lambda_=0.5)

    def test_invalid_lambda_raises(self):
        with pytest.raises(ValueError):
            compute_relevance(1, "Other", severity=0.5, cosine_sim=0.5,
                              legal_weight=None, lambda_=1.5)

    def test_invalid_legal_weight_raises(self):
        with pytest.raises(ValueError):
            compute_relevance(1, "Other", severity=0.5, cosine_sim=0.5,
                              legal_weight=1.5, lambda_=0.5)

    def test_risk_level_critical_threshold(self):
        """High relevance score should map to Critical or High risk level."""
        result = compute_relevance(
            clause_id=9,
            category="Arbitration and Jurisdiction",
            severity=0.90,
            cosine_sim=0.95,
            legal_weight=0.90,
            lambda_=0.5,
        )
        assert result.risk_level in ("Critical", "High")

    def test_risk_level_low_for_low_score(self):
        result = compute_relevance(
            clause_id=10,
            category="Other",
            severity=0.10,
            cosine_sim=0.10,
            legal_weight=None,
            lambda_=0.5,
        )
        assert result.risk_level == "Low"
