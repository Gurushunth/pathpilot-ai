import io

import docx
from fastapi.testclient import TestClient

from app.main import app


def _login_student(client: TestClient) -> dict[str, str]:
    resp = client.post(
        "/api/auth/login",
        json={"email": "aarav@pathpilot.edu", "password": "student123"},
    )
    assert resp.status_code == 200
    return {"Authorization": f"Bearer {resp.json()['access_token']}"}


def _make_sample_docx_bytes() -> bytes:
    doc = docx.Document()
    doc.add_heading("Aarav Sharma", level=1)
    doc.add_paragraph("Email: aarav@pathpilot.edu | Phone: +91-9876543210")
    doc.add_heading("Education", level=2)
    doc.add_paragraph("B.Tech Computer Science, SVCITM, CGPA 8.4/10")
    doc.add_heading("Skills", level=2)
    doc.add_paragraph("Python, SQL, Scikit-Learn, Pandas, FastAPI, Docker, Git, React")
    doc.add_heading("Projects", level=2)
    doc.add_paragraph("- Built a Machine Learning classifier achieving 92% accuracy on 1500+ records.")
    doc.add_paragraph("- Deployed FastAPI REST API serving 500+ requests/min with Docker.")
    doc.add_heading("Experience", level=2)
    doc.add_paragraph("- AI Engineering Intern: automated ETL pipelines and reduced runtime by 35%.")
    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()


def test_resume_scoring_docx_and_profile_update():
    with TestClient(app) as client:
        headers = _login_student(client)
        payload = _make_sample_docx_bytes()

        resp = client.post(
            "/api/resume/analyze",
            headers=headers,
            files={
                "file": (
                    "sample_resume.docx",
                    payload,
                    "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
                )
            },
            data={
                "target_role": "AI / Machine Learning Engineer",
                "save_to_profile": "false",
            },
        )
        assert resp.status_code == 200
        body = resp.json()
        assert 0 <= body["ats_score"] <= 100
        assert body["ats_score"] >= 50
        assert "Python" in body["extracted_skills"]
        assert "keywords" in body["breakdown"]
        assert "formatting" in body["breakdown"]
        assert "sections" in body["breakdown"]
        assert "quantified_achievements" in body["breakdown"]
        assert len(body["missing_skills"]) >= 1


def test_resume_rejects_empty_or_invalid_file():
    with TestClient(app) as client:
        headers = _login_student(client)

        resp_empty = client.post(
            "/api/resume/analyze",
            headers=headers,
            files={"file": ("empty.pdf", b"", "application/pdf")},
            data={"target_role": "Data Scientist"},
        )
        assert resp_empty.status_code == 400

        resp_bad = client.post(
            "/api/resume/analyze",
            headers=headers,
            files={"file": ("corrupt.pdf", b"not a real pdf", "application/pdf")},
            data={"target_role": "Data Scientist"},
        )
        assert resp_bad.status_code == 400
