from fastapi.testclient import TestClient

from app.main import app


def _login_student(client: TestClient) -> dict[str, str]:
    resp = client.post(
        "/api/auth/login",
        json={"email": "aarav@pathpilot.edu", "password": "student123"},
    )
    assert resp.status_code == 200
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}


def test_prediction_high_performer_and_at_risk():
    with TestClient(app) as client:
        headers = _login_student(client)

        # High performer
        res_good = client.post(
            "/api/prediction/predict",
            headers=headers,
            json={
                "attendance_pct": 94.0,
                "internal_marks": 90.0,
                "assignment_scores": 92.0,
                "study_hours": 20.0,
                "previous_gpa": 9.1,
                "participation_score": 9.0,
                "save_to_profile": False,
            },
        )
        assert res_good.status_code == 200
        good = res_good.json()
        assert good["at_risk"] is False
        assert good["predicted_result"] in ("Distinction", "Pass")
        assert good["predicted_grade"] in ("A+", "A", "B")
        assert len(good["top_factors"]) >= 3
        assert len(good["suggestions"]) == 3

        # At-risk student
        res_risk = client.post(
            "/api/prediction/predict",
            headers=headers,
            json={
                "attendance_pct": 52.0,
                "internal_marks": 42.0,
                "assignment_scores": 46.0,
                "study_hours": 4.0,
                "previous_gpa": 5.1,
                "participation_score": 3.0,
                "save_to_profile": False,
            },
        )
        assert res_risk.status_code == 200
        risk = res_risk.json()
        assert risk["at_risk"] is True
        assert risk["predicted_result"] == "At-Risk"
        assert risk["at_risk_probability"] > 45.0
        assert len(risk["suggestions"]) == 3


def test_prediction_metrics_endpoint():
    with TestClient(app) as client:
        resp = client.get("/api/prediction/metrics")
        assert resp.status_code == 200
        data = resp.json()
        assert data["dataset_rows"] >= 1000
        assert 0.7 <= data["accuracy"] <= 1.0
        assert 0.7 <= data["f1_weighted"] <= 1.0
