"""
tests/test_profile.py – Tests for profile processing and encoding.
"""

import pytest
from app.profile.profile_processor import process_profile, build_profile_text, ProcessedProfile
from app.utils.validators import (
    validate_age_group, validate_intended_use, validate_jurisdiction
)


class TestProfileProcessor:

    def test_valid_profile_india_student(self):
        raw = {"user_id": 1, "age_group": "18-64", "intended_use": ["Student", "Personal"], "jurisdiction": "India"}
        profile = process_profile(raw)
        assert profile.user_id == 1
        assert profile.age_group == "18-64"
        assert "Student" in profile.intended_use
        assert profile.jurisdiction == "India"
        assert len(profile.profile_text) > 10

    def test_profile_text_contains_jurisdiction(self):
        raw = {"user_id": 2, "age_group": "18-64", "intended_use": ["Freelancer"], "jurisdiction": "European Union"}
        profile = process_profile(raw)
        assert "European Union" in profile.profile_text

    def test_profile_text_contains_use_description(self):
        text = build_profile_text("18-64", ["Student"], "India")
        assert "educational" in text.lower() or "academic" in text.lower()

    def test_invalid_age_group(self):
        with pytest.raises(ValueError):
            validate_age_group("25-30")

    def test_invalid_jurisdiction(self):
        with pytest.raises(ValueError):
            validate_jurisdiction("Mars")

    def test_invalid_intended_use(self):
        with pytest.raises(ValueError):
            validate_intended_use(["Hacker"])

    def test_empty_intended_use(self):
        with pytest.raises(ValueError):
            validate_intended_use([])

    def test_all_valid_age_groups(self):
        for ag in ["under_13", "13-17", "18-64", "65+"]:
            assert validate_age_group(ag) == ag

    def test_all_valid_jurisdictions(self):
        for j in ["India", "European Union", "United States", "Other"]:
            assert validate_jurisdiction(j) == j

    def test_all_valid_intended_uses(self):
        uses = ["Personal", "Student", "Freelancer", "Business", "Parent of Minor"]
        result = validate_intended_use(uses)
        assert result == uses

    def test_parent_of_minor_profile(self):
        raw = {"user_id": 3, "age_group": "18-64", "intended_use": ["Parent of Minor"], "jurisdiction": "United States"}
        profile = process_profile(raw)
        assert "Parent of Minor" in profile.intended_use

    def test_multiple_intended_uses(self):
        text = build_profile_text("18-64", ["Student", "Freelancer", "Personal"], "India")
        # Should list all three uses
        assert "and" in text

    def test_under_13_profile_text(self):
        text = build_profile_text("under_13", ["Personal"], "India")
        assert "child" in text.lower() or "under 13" in text.lower()

    def test_senior_profile_text(self):
        text = build_profile_text("65+", ["Personal"], "India")
        assert "senior" in text.lower() or "65" in text.lower()
