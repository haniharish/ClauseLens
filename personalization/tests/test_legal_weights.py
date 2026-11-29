"""
tests/test_legal_weights.py – Tests for jurisdiction and age-based legal weights.
"""

import pytest
from app.legal_mapping.jurisdiction_mapping import get_jurisdiction_weight, list_mapped_categories
from app.legal_mapping.age_mapping import get_age_multiplier
from app.legal_mapping.legal_weights import compute_legal_weight


class TestJurisdictionMapping:

    def test_india_data_collection_weight_exists(self):
        w = get_jurisdiction_weight("India", "Data Collection")
        assert w is not None
        assert 0.0 <= w <= 1.0

    def test_eu_gdpr_data_sharing_high(self):
        w = get_jurisdiction_weight("European Union", "Data Sharing with Third Parties")
        assert w is not None
        assert w >= 0.80  # GDPR treats data sharing very seriously

    def test_usa_coppa_children_highest(self):
        w = get_jurisdiction_weight("United States", "Children and Age")
        assert w is not None
        assert w >= 0.90  # COPPA has strong children's data requirements

    def test_unknown_jurisdiction_returns_none(self):
        w = get_jurisdiction_weight("Mars", "Data Collection")
        assert w is None

    def test_unknown_category_returns_none(self):
        w = get_jurisdiction_weight("India", "Moon Clause")
        assert w is None

    def test_other_jurisdiction_returns_none(self):
        # "Other" has no defined mappings
        w = get_jurisdiction_weight("Other", "Data Collection")
        assert w is None

    def test_list_mapped_categories_india(self):
        cats = list_mapped_categories("India")
        assert "Data Collection" in cats
        assert "Data Sharing with Third Parties" in cats


class TestAgeMapping:

    def test_under_13_children_clause_multiplier_elevated(self):
        m = get_age_multiplier("under_13", "Children and Age")
        assert m > 1.0

    def test_adult_children_clause_multiplier_one(self):
        m = get_age_multiplier("18-64", "Children and Age")
        assert m == 1.0

    def test_senior_auto_renewal_multiplier_elevated(self):
        m = get_age_multiplier("65+", "Auto-renewal and Fees")
        assert m > 1.0

    def test_unknown_category_default_one(self):
        m = get_age_multiplier("18-64", "NonExistent Category")
        assert m == 1.0


class TestLegalWeightCombined:

    def test_legal_weight_in_range_india(self):
        lw = compute_legal_weight("Data Collection", "India", "18-64")
        assert lw is not None
        assert 0.0 <= lw <= 1.0

    def test_legal_weight_none_for_other_jurisdiction(self):
        lw = compute_legal_weight("Data Collection", "Other", "18-64")
        assert lw is None

    def test_under_13_children_india_weight_elevated(self):
        base = compute_legal_weight("Children and Age", "India", "18-64")
        elevated = compute_legal_weight("Children and Age", "India", "under_13")
        assert elevated is not None
        assert base is not None
        assert elevated >= base

    def test_weight_capped_at_one(self):
        # Even with high multipliers, weight must not exceed 1.0
        lw = compute_legal_weight("Children and Age", "United States", "under_13")
        assert lw is not None
        assert lw <= 1.0

    def test_eu_data_collection_weight(self):
        lw = compute_legal_weight("Data Collection", "European Union", "18-64")
        assert lw is not None
        assert lw >= 0.90  # GDPR places strong emphasis on data collection
