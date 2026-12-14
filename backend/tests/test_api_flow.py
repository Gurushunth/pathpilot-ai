from fastapi.testclient import TestClient

from app.main import app


def test_admission_grounding_and_end_to_end_journey():
    with TestClient(app) as client:
        # 1. Grounded admission question
        r_ok = client.post(
            "/api/admission/chat",
            json={"question": "What are the B.Tech CSE annual fees and seats?"},
        )
        assert r_ok.status_code == 200
        assert r_ok.json()["grounded"] is True

        # Out-of-scope question -> "I don't know"
        r_unk = client.post(
            "/api/admission/chat",
            json={"question": "Who won the 1998 FIFA World Cup final in Paris?"},
        )
        assert r_unk.status_code == 200
        assert "don't know" in r_unk.json()["answer"].lower()
        assert r_unk.json()["grounded"] is False

        # 2. Login as student
        login = client.post(
            "/api/auth/login",
            json={"email": "aarav@pathpilot.edu", "password": "student123"},
        )
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        # 3. Career recommendations
        recs = client.get("/api/careers/recommend", headers=headers)
        assert recs.status_code == 200
        assert len(recs.json()) >= 5

        # 4. Generate learning path
        lp = client.post(
            "/api/learning/generate",
            headers=headers,
            json={"career_title": "AI / Machine Learning Engineer", "weeks_count": 4},
        )
        assert lp.status_code == 201
        lp_data = lp.json()
        assert len(lp_data["weeks"]) == 4

        # Toggle Week 1 complete and verify persistence
        tog = client.patch(
            f"/api/learning/{lp_data['id']}/progress",
            headers=headers,
            json={"week_number": 1, "completed": True},
        )
        assert tog.status_code == 200
        assert tog.json()["progress_pct"] == 25.0
        assert tog.json()["weeks"][0]["completed"] is True

        cur = client.get("/api/learning/current", headers=headers)
        assert cur.status_code == 200
        assert cur.json()["weeks"][0]["completed"] is True

        # 5. Start and answer mock interview
        iv = client.post(
            "/api/interview/start",
            headers=headers,
            json={"target_role": "AI / Machine Learning Engineer", "difficulty": "Medium", "total_questions": 3},
        )
        assert iv.status_code == 201
        sid = iv.json()["id"]

        ans = client.post(
            f"/api/interview/{sid}/answer",
            headers=headers,
            json={"answer": "First, I split data before scaling using scikit-learn Pipelines to prevent data leakage and measure F1 score."},
        )
        assert ans.status_code == 200
        assert len(ans.json()["questions"]) == 2
