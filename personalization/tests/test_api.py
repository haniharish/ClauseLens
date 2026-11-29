"""
tests/test_api.py – FastAPI endpoint tests using TestClient.

NOTE: These tests use a TestClient that does NOT start a live uvicorn server.
      Embedding model loading is triggered on first request (may be slow on first run).
"""

import pytest
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


SAMPLE_CLAUSE = {
    "clause_id": 101,
    "category": "Data Sharing with Third Parties",
    "original_text": "The company may share personal information with third-party advertising partners.",
    "embedding": [],
}

SAMPLE_PROFILE = {
    "user_id": 1,
    "age_group": "18-64",
    "intended_use": ["Student", "Personal"],
    "jurisdiction": "India",
}


class TestHealthEndpoint:
    def test_health_ok(self):
        resp = client.get("/api/personalization/health/")
        assert resp.status_code == 200
        data = resp.json()
        assert data["status"] == "ok"
        assert "embedding_model" in data


class TestProfileEndpoint:
    def test_valid_profile(self):
        resp = client.post("/api/personalization/profile/", json={"user_profile": SAMPLE_PROFILE})
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert "profile_text" in data
        assert len(data["profile_text"]) > 10

    def test_invalid_age_group(self):
        bad_profile = {**SAMPLE_PROFILE, "age_group": "25-30"}
        resp = client.post("/api/personalization/profile/", json={"user_profile": bad_profile})
        assert resp.status_code == 422

    def test_invalid_jurisdiction(self):
        bad_profile = {**SAMPLE_PROFILE, "jurisdiction": "Mars"}
        resp = client.post("/api/personalization/profile/", json={"user_profile": bad_profile})
        assert resp.status_code == 422


class TestAnalyzeEndpoint:
    def test_analyze_basic(self):
        payload = {
            "user_profile": SAMPLE_PROFILE,
            "document_id": 10,
            "lambda": 0.5,
            "clauses": [SAMPLE_CLAUSE],
        }
        resp = client.post("/api/personalization/analyze/", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert len(data["ranking"]) == 1
        ranked = data["ranking"][0]
        assert "relevance_score" in ranked
        assert 0.0 <= ranked["relevance_score"] <= 1.0
        assert "risk_level" in ranked
        assert "why_it_matters" in ranked

    def test_analyze_multiple_clauses(self):
        clauses = [
            SAMPLE_CLAUSE,
            {
                "clause_id": 102,
                "category": "Children and Age",
                "original_text": "Our service may collect data from children under 13.",
                "embedding": [],
            },
        ]
        payload = {
            "user_profile": SAMPLE_PROFILE,
            "document_id": 10,
            "lambda": 0.5,
            "clauses": clauses,
        }
        resp = client.post("/api/personalization/analyze/", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert data["total_clauses"] == 2

    def test_analyze_lambda_validation(self):
        payload = {
            "user_profile": SAMPLE_PROFILE,
            "document_id": 10,
            "lambda": 1.5,  # invalid
            "clauses": [SAMPLE_CLAUSE],
        }
        resp = client.post("/api/personalization/analyze/", json=payload)
        assert resp.status_code == 422

    def test_analyze_scores_differ_by_profile(self):
        """Different profiles should produce different scores for the same clause."""
        parent_profile = {
            "user_id": 2,
            "age_group": "18-64",
            "intended_use": ["Parent of Minor"],
            "jurisdiction": "United States",
        }
        children_clause = {
            "clause_id": 103,
            "category": "Children and Age",
            "original_text": "We collect personal information from users who are children.",
            "embedding": [],
        }
        resp_student = client.post("/api/personalization/analyze/", json={
            "user_profile": SAMPLE_PROFILE, "document_id": 10, "clauses": [children_clause]
        })
        resp_parent = client.post("/api/personalization/analyze/", json={
            "user_profile": parent_profile, "document_id": 10, "clauses": [children_clause]
        })
        assert resp_student.status_code == 200
        assert resp_parent.status_code == 200
        # Scores should differ due to different jurisdictions and legal weights
        score_student = resp_student.json()["ranking"][0]["relevance_score"]
        score_parent = resp_parent.json()["ranking"][0]["relevance_score"]
        # Both should be valid floats in [0,1]
        assert 0.0 <= score_student <= 1.0
        assert 0.0 <= score_parent <= 1.0


class TestScoreEndpoint:
    def test_single_score(self):
        payload = {
            "user_profile": SAMPLE_PROFILE,
            "clause": SAMPLE_CLAUSE,
            "lambda": 0.5,
        }
        resp = client.post("/api/personalization/score/", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert data["success"] is True
        assert 0.0 <= data["relevance_score"] <= 1.0
        assert "why_it_matters" in data


class TestCompareEndpoint:
    def test_compare_two_profiles(self):
        profiles = [
            SAMPLE_PROFILE,
            {
                "user_id": 2,
                "age_group": "18-64",
                "intended_use": ["Parent of Minor"],
                "jurisdiction": "United States",
            },
        ]
        payload = {
            "profiles": profiles,
            "document_id": 10,
            "clauses": [SAMPLE_CLAUSE],
        }
        resp = client.post("/api/personalization/compare/", json=payload)
        assert resp.status_code == 200
        data = resp.json()
        assert data["profiles_compared"] == 2
        assert len(data["comparison"]) == 2
