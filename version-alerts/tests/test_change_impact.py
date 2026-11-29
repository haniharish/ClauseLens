
from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_change_direction_detects_risk_increase():
    from app.services.change_direction_service import assess_change_direction

    result = assess_change_direction(
        "We retain data for 30 days.",
        "We retain data for 90 days and share data with partners."
    )

    assert result["direction_score"] == 1.0
    assert result["human_review_required"] is False


def test_magnitude_detects_high_impact():
    from app.services.magnitude_service import calculate_magnitude

    result = calculate_magnitude(
        "We retain data for 30 days.",
        "We retain data for 90 days and share data with partners."
    )

    assert result["magnitude_score"] == 1.0
    assert result["impact_level"] == "very_high"


def test_change_impact_api():
    response = client.post(
        "/api/version-alerts/change-impact/",
        json={
            "old_text": "We retain data for 30 days.",
            "new_text": "We retain data for 90 days and share data with partners."
        }
    )

    assert response.status_code == 200
    assert response.json()["direction"]["direction_score"] == 1.0
    assert response.json()["magnitude"]["magnitude_score"] == 1.0


def test_comparison_api():
    response = client.post(
        "/api/version-alerts/compare/",
        json={
            "old_text": "We collect personal data.",
            "new_text": "We collect personal data and share data with partners.",
            "similarity_threshold": 0.65
        }
    )

    assert response.status_code == 200
    assert len(response.json()["comparison"]["added"]) >= 1
