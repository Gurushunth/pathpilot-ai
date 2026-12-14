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


def test_skill_quiz_jd_match_and_placement_drives():
    with TestClient(app) as client:
        login = client.post(
            "/api/auth/login",
            json={"email": "aarav@pathpilot.edu", "password": "student123"},
        )
        assert login.status_code == 200
        headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

        # Skill quiz verification
        quiz = client.get("/api/students/skill-quiz/Python", headers=headers)
        assert quiz.status_code == 200
        assert len(quiz.json()) == 3
        ver = client.post(
            "/api/students/skill-quiz/verify",
            headers=headers,
            json={"skill": "Python", "answers": [1, 1, 0]},
        )
        assert ver.status_code == 200
        assert ver.json()["passed"] is True
        assert "Python" in ver.json()["verified_skills"]

        # Sample resume + JD matcher
        jd_res = client.post(
            "/api/resume/analyze-sample",
            headers=headers,
            data={
                "target_role": "AI / Machine Learning Engineer",
                "job_description": "We require Python, SQL, PyTorch, Docker, and Kubernetes.",
                "save_to_profile": "false",
            },
        )
        assert jd_res.status_code == 200
        assert jd_res.json()["jd_match_pct"] is not None
        assert "Kubernetes" in jd_res.json()["jd_missing_skills"]

        # Admin placement drive
        admin_login = client.post(
            "/api/auth/login",
            json={"email": "admin@pathpilot.edu", "password": "admin123"},
        )
        assert admin_login.status_code == 200
        admin_headers = {"Authorization": f"Bearer {admin_login.json()['access_token']}"}
        drv = client.post(
            "/api/management/drives",
            headers=admin_headers,
            json={
                "company": "Atlassian",
                "role": "Platform Engineer",
                "min_cgpa": 7.0,
                "min_readiness": 20.0,
                "required_skills": ["Python", "SQL"],
                "package_lpa": "18 LPA",
            },
        )
        assert drv.status_code == 201
        assert drv.json()["eligible_count"] >= 1
